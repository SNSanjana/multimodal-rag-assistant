from fastapi import FastAPI, UploadFile, File, Body
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
from dotenv import load_dotenv
from pathlib import Path
import io, os, uuid, tempfile
import torch
import torch.nn.functional as F

from sentence_transformers import SentenceTransformer, CrossEncoder
from groq import Groq
from pinecone import Pinecone

# Image
from PIL import Image
from transformers import CLIPProcessor, CLIPModel

# Image captioning
from transformers import BlipProcessor, BlipForConditionalGeneration

# Audio
import whisper

# -------- LOAD ENV --------
load_dotenv(dotenv_path=Path("C:/Users/S N SANJANA/OneDrive/Desktop/multimodal-rag/backend/.env"))

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------- LOAD MODELS --------
print("Loading models...")

text_model = SentenceTransformer("all-MiniLM-L6-v2")
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

pdf_index = pc.Index("rag-index")
audio_index = pc.Index("audio-index")
image_index = pc.Index("image-index")

clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

blip_processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
blip_model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

whisper_model = whisper.load_model("base")

print("Loading reranker...")
reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

print("✅ All models loaded!")


# -------- HOME --------
@app.get("/")
def home():
    return {"message": "Server running 🚀"}


# -------- TEXT SPLIT --------
def split_text(text, chunk_size=800, overlap=100):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


# -------- RERANK FUNCTION --------
def rerank_results(query, matches, top_k=3):
    if not matches:
        return []
    texts = [m["metadata"].get("text", "") for m in matches]
    pairs = [[query, t] for t in texts]
    scores = reranker.predict(pairs)
    scored = list(zip(matches, scores))
    scored.sort(key=lambda x: x[1], reverse=True)
    return [item[0] for item in scored[:top_k]]


# -------- CLEAR ALL INDEXES --------
@app.delete("/clear-all")
async def clear_all():
    pdf_index.delete(delete_all=True)
    audio_index.delete(delete_all=True)
    image_index.delete(delete_all=True)
    return {"message": "All indexes cleared ✅"}


# -------- CLEAR PDF ONLY --------
@app.delete("/clear-pdf")
async def clear_pdf():
    pdf_index.delete(delete_all=True)
    return {"message": "PDF index cleared ✅"}


# -------- LIST UPLOADED PDFs --------
uploaded_pdfs = []

@app.get("/list-pdfs")
async def list_pdfs():
    return {"pdfs": uploaded_pdfs}


# -------- CHECK AUDIO --------
@app.get("/check-audio")
async def check_audio():
    results = audio_index.query(
        vector=[0.0] * 384,
        top_k=5,
        include_metadata=True
    )
    return {"records": [m["metadata"] for m in results["matches"]]}


# -------- PDF UPLOAD --------
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    contents = await file.read()
    reader = PdfReader(io.BytesIO(contents))

    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""

    if not text.strip():
        return {"error": "No text extracted"}

    chunks = split_text(text)
    embeddings = text_model.encode(chunks).tolist()

    vectors = []
    for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
        vectors.append({
            "id": f"pdf-{uuid.uuid4()}-{i}",
            "values": emb,
            "metadata": {
                "text": chunk,
                "type": "pdf",
                "filename": file.filename
            }
        })

    pdf_index.upsert(vectors=vectors)

    if file.filename not in uploaded_pdfs:
        uploaded_pdfs.append(file.filename)

    return {
        "message": "PDF uploaded",
        "chunks": len(chunks),
        "filename": file.filename
    }


# -------- IMAGE UPLOAD --------
@app.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):
    contents = await file.read()
    image = Image.open(io.BytesIO(contents)).convert("RGB")

    inputs_blip = blip_processor(images=image, return_tensors="pt")
    with torch.no_grad():
        out = blip_model.generate(**inputs_blip)
    caption = blip_processor.decode(out[0], skip_special_tokens=True)

    inputs_clip = clip_processor(images=image, return_tensors="pt")
    with torch.no_grad():
        vision_outputs = clip_model.vision_model(**inputs_clip)
        features = clip_model.visual_projection(vision_outputs.pooler_output)
        features = F.normalize(features, p=2, dim=-1)

    embedding = features[0].tolist()

    image_index.upsert(vectors=[{
        "id": f"img-{uuid.uuid4()}",
        "values": embedding,
        "metadata": {
            "description": caption,
            "type": "image",
            "filename": file.filename
        }
    }])

    return {"message": "Image uploaded", "description": caption}


# -------- AUDIO UPLOAD --------
@app.post("/upload-audio")
async def upload_audio(file: UploadFile = File(...)):
    contents = await file.read()

    ext = os.path.splitext(file.filename)[-1] or ".mp3"
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        tmp.write(contents)
        path = tmp.name

    try:
        result = whisper_model.transcribe(path)
        text = result["text"]
    finally:
        os.remove(path)

    chunks = split_text(text)
    embeddings = text_model.encode(chunks).tolist()

    vectors = []
    for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
        vectors.append({
            "id": f"audio-{uuid.uuid4()}-{i}",
            "values": emb,
            "metadata": {
                "text": chunk,
                "type": "audio",
                "filename": file.filename
            }
        })

    audio_index.upsert(vectors=vectors)

    return {"message": "Audio processed", "filename": file.filename}


# -------- IMAGE QUERY --------
@app.post("/query-image")
async def query_image(data: dict = Body(...)):
    q = data.get("query")

    inputs = clip_processor(text=[q], return_tensors="pt", padding=True)
    with torch.no_grad():
        text_outputs = clip_model.text_model(**inputs)
        features = clip_model.text_projection(text_outputs.pooler_output)
        features = F.normalize(features, p=2, dim=-1)

    query_embedding = features[0].tolist()

    results = image_index.query(
        vector=query_embedding,
        top_k=3,
        include_metadata=True
    )

    descriptions = [m["metadata"].get("description", "") for m in results["matches"]]

    if not descriptions:
        return {"answer": "No image found"}

    context = "\n".join(descriptions)

    prompt = f"""
Use these image descriptions to answer the question.

Image descriptions:
{context}

Question: {q}
Answer:
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    return {"answer": response.choices[0].message.content}


# -------- TEXT QUERY --------
@app.post("/query")
async def query(data: dict = Body(...)):
    q = data.get("query")
    filename = data.get("filename")
    audio_filename = data.get("audio_filename")
    query_type = data.get("type", "auto")

    if not q:
        return {"error": "Query is required"}

    # Route image queries
    if query_type == "image" or any(
        word in q.lower() for word in ["image", "photo", "picture"]
    ):
        return await query_image(data)

    query_vec = text_model.encode([q])[0].tolist()

    pdf_texts = []
    audio_texts = []

    # -------- PDF SEARCH --------
    if query_type in ["pdf", "auto", "mixed"]:
        pdf_results = pdf_index.query(
            vector=query_vec,
            top_k=10,
            include_metadata=True
        )
        pdf_filtered = [
            m for m in pdf_results["matches"]
            if not filename or m["metadata"].get("filename") == filename
        ]
        pdf_matches = rerank_results(q, pdf_filtered, top_k=3)
        pdf_texts = [m["metadata"]["text"] for m in pdf_matches]

    # -------- AUDIO SEARCH --------
    if query_type in ["audio", "auto", "mixed"]:
        audio_results = audio_index.query(
            vector=query_vec,
            top_k=10,
            include_metadata=True
        )
        af = audio_filename or filename
        audio_filtered = [
            m for m in audio_results["matches"]
            if not af or m["metadata"].get("filename") == af
        ]
        audio_matches = rerank_results(q, audio_filtered, top_k=3)
        audio_texts = [m["metadata"]["text"] for m in audio_matches]

    context = "\n\n".join(pdf_texts + audio_texts)

    if not context.strip():
        return {"answer": "No relevant content found. Please upload a document first."}

    prompt = f"""You are a helpful assistant. Use only the context below to answer.
If the answer is not in the context, say "I don't have enough information."

Context:
{context}

Question: {q}
Answer:"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    return {
        "answer": response.choices[0].message.content,
        "type_used": query_type,
        "filename_filter": filename or "none",
        "audio_filename_filter": audio_filename or "none"
    }


# -------- GRAPH VISUALIZATION API --------
@app.post("/graph")
async def get_graph(data: dict = Body(...)):
    try:
        q = data.get("query")

        nodes = []
        edges = []

        nodes.append({
            "id": "query",
            "label": q,
            "type": "query"
        })

        query_vec = text_model.encode([q])[0].tolist()

        pdf_results = pdf_index.query(vector=query_vec, top_k=3, include_metadata=True)
        audio_results = audio_index.query(vector=query_vec, top_k=3, include_metadata=True)

        for i, m in enumerate(pdf_results["matches"]):
            node_id = f"pdf-{i}"
            text = m["metadata"].get("text", "")[:100]
            nodes.append({"id": node_id, "label": text, "type": "pdf"})
            edges.append({"source": "query", "target": node_id})

        for i, m in enumerate(audio_results["matches"]):
            node_id = f"audio-{i}"
            text = m["metadata"].get("text", "")[:100]
            nodes.append({"id": node_id, "label": text, "type": "audio"})
            edges.append({"source": "query", "target": node_id})

        inputs = clip_processor(text=[q], return_tensors="pt", padding=True)
        with torch.no_grad():
            text_outputs = clip_model.text_model(**inputs)
            features = clip_model.text_projection(text_outputs.pooler_output)
            features = F.normalize(features, p=2, dim=-1)

        query_embedding = features[0].tolist()

        image_results = image_index.query(
            vector=query_embedding,
            top_k=3,
            include_metadata=True
        )

        for i, m in enumerate(image_results["matches"]):
            node_id = f"img-{i}"
            desc = m["metadata"].get("description", "image")
            nodes.append({"id": node_id, "label": desc[:100], "type": "image"})
            edges.append({"source": "query", "target": node_id})

        return {"nodes": nodes, "edges": edges}

    except Exception as e:
        return {"error": str(e)}