```markdown
# 🎓 Student AI Assistant — Multi-Modal RAG System

> Upload your **lecture PDFs, class images, and audio recordings** — ask any question and get instant, accurate answers powered by AI.

---

## 📖 Overview

Students often struggle with:
- 📚 Reading through long lecture PDFs to find one answer
- 🎵 Going back through recorded lectures to find a specific topic
- 🖼️ Understanding diagrams and images from class materials

**This assistant solves all three problems in one place.**

Simply upload your study materials in any format — the AI reads, listens, and looks at everything — then answers your questions instantly with context from your own uploaded content.

---

## 🎯 Who is this for?

| User | Use Case |
|---|---|
| 📘 Students | Ask questions from lecture notes and study material |
| 🎧 Learners | Upload recorded lectures and ask what was discussed |
| 🖼️ Visual Learners | Upload diagrams or slides and get explanations |
| 📝 Exam Preppers | Query multiple documents at once for revision |

---

## ✨ Features

### 📄 PDF Support
- Upload any lecture PDF, notes, or textbook chapter
- AI reads and indexes the full content
- Ask specific questions — get precise answers from that document

### 🖼️ Image Support
- Upload diagrams, slides, whiteboard photos, or any class image
- AI auto-generates a caption describing the image
- Ask questions like *"What does this diagram show?"*

### 🎵 Audio Support
- Upload recorded lectures, voice notes, or class recordings
- AI transcribes the audio using OpenAI Whisper
- Ask *"What topics were covered in this lecture?"*

### 🔍 Smart Search
- Searches across PDF, image, and audio content simultaneously
- Uses **CrossEncoder reranking** to find the most relevant answer
- Picks the best chunks from your uploaded content

### 🧠 Knowledge Graph
- Visual graph showing how your question connects to retrieved content
- See which parts of your study material are most relevant

### 🤖 AI Answer Generation
- Powered by **LLaMA 3.1 8B** via Groq
- Answers are generated strictly from your uploaded content
- If the answer isn't in your material — it says so honestly

---

## 🏗️ System Architecture

```
                        STUDENT
                           │
              ┌────────────┼────────────┐
              │            │            │
         Upload PDF   Upload Image  Upload Audio
              │            │            │
              ▼            ▼            ▼
       ┌─────────────────────────────────────┐
       │           React Frontend            │
       │    (Upload + Search + Graph UI)     │
       └──────────────┬──────────────────────┘
                      │ HTTP Requests
                      ▼
       ┌─────────────────────────────────────┐
       │          FastAPI Backend            │
       │                                     │
       │  ┌──────────┐ ┌────────┐ ┌───────┐ │
       │  │   PDF    │ │ Image  │ │ Audio │ │
       │  │ Pipeline │ │Pipeline│ │Pipeline│ │
       │  └────┬─────┘ └───┬────┘ └──┬────┘ │
       │       │           │          │      │
       │  MiniLM-L6   CLIP+BLIP   Whisper    │
       │  Embeddings  Embeddings  →MiniLM    │
       └───────┼───────────┼──────────┼──────┘
               │           │          │
               ▼           ▼          ▼
       ┌─────────────────────────────────────┐
       │              Pinecone               │
       │  rag-index  image-index  audio-index│
       │  (384-dim)   (512-dim)   (384-dim)  │
       └──────────────┬──────────────────────┘
                      │
                      ▼
              CrossEncoder Reranker
                      │
                      ▼
              Groq LLM (LLaMA 3.1)
                      │
                      ▼
                ✅ Final Answer
```

---

## 🛠️ Tech Stack

### Frontend
| Technology | Purpose |
|---|---|
| React | User interface |
| react-force-graph-2d | Knowledge graph visualization |

### Backend
| Technology | Purpose |
|---|---|
| FastAPI | REST API framework |
| Python 3.11+ | Core language |
| python-dotenv | Environment variable management |

### AI / ML Models
| Model | Purpose |
|---|---|
| all-MiniLM-L6-v2 | Text embeddings (384-dim) |
| openai/clip-vit-base-patch32 | Image embeddings (512-dim) |
| Salesforce/blip-image-captioning-base | Auto image captioning |
| openai/whisper-base | Audio transcription |
| cross-encoder/ms-marco-MiniLM-L-6-v2 | Result reranking |

### Infrastructure
| Service | Purpose |
|---|---|
| Pinecone | Vector database — 3 separate indexes |
| Groq | Fast LLM inference |
| LLaMA 3.1 8B Instant | Answer generation |
| FFmpeg | Audio file processing |

---

## 📁 Project Structure

```
multimodal-rag/
│
├── backend/
│   ├── main.py               # All FastAPI routes and AI pipeline
│   ├── requirements.txt      # Python dependencies
│   ├── Dockerfile            # Backend Docker config
│   └── .env                  # API keys — NOT committed to GitHub
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx           # Main UI component
│   │   └── GraphView.js      # Knowledge graph visualization
│   ├── package.json
│   ├── Dockerfile            # Frontend Docker config
│   └── public/
│
├── docker-compose.yml        # Run entire project with one command
├── .gitignore
└── README.md
```

---

## ⚙️ Prerequisites

Make sure you have these installed before starting:

| Tool | Version | Download |
|---|---|---|
| Python | 3.11+ | https://python.org |
| Node.js | 18+ | https://nodejs.org |
| FFmpeg | Latest | https://ffmpeg.org |
| Git | Latest | https://git-scm.com |

### FFmpeg Setup (Windows)
1. Download from https://ffmpeg.org/download.html
2. Extract zip to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to System PATH
4. Open new terminal and test:
```bash
ffmpeg -version
```

---

## 🔑 API Keys Required

| Service | Purpose | Get it here |
|---|---|---|
| Pinecone | Vector database | https://app.pinecone.io |
| Groq | LLM inference | https://console.groq.com |

Both are **free** to sign up.

---

## 🗄️ Pinecone Index Setup

Create **3 indexes** in your Pinecone dashboard:

| Index Name | Dimensions | Metric | Cloud | Region |
|---|---|---|---|---|
| `rag-index` | 384 | cosine | AWS | us-east-1 |
| `image-index` | 512 | cosine | AWS | us-east-1 |
| `audio-index` | 384 | cosine | AWS | us-east-1 |

---

## 🚀 How to Run

### Option 1 — Run Locally (Recommended for Development)

#### Step 1 — Clone the Repository
```bash
git clone https://github.com/SNSanjana/multimodal-rag-assistant.git
cd multimodal-rag-assistant
```

#### Step 2 — Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# Activate virtual environment (Mac/Linux)
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

#### Step 3 — Create Environment File
Create a file called `.env` inside the `backend/` folder:
```
PINECONE_API_KEY=your_pinecone_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

#### Step 4 — Start the Backend
```bash
# Make sure venv is active (you see (venv) in terminal)
cd backend
uvicorn main:app --reload
```

✅ Backend is running at → `http://localhost:8000`
📖 API documentation at → `http://localhost:8000/docs`

You will see models loading in terminal:
```
Loading models...
Loading reranker...
✅ All models loaded!
INFO: Uvicorn running on http://127.0.0.1:8000
```

> **Note:** First run will download AI models (~1-2 GB). This takes time only once.

#### Step 5 — Start the Frontend
Open a **new terminal** (keep backend running):
```bash
cd frontend
npm install
npm start
```

✅ Frontend is running at → `http://localhost:3000`

Browser will open automatically. If not, go to `http://localhost:3000` manually.

---

### Option 2 — Run with Docker

#### Prerequisites
- Docker Desktop installed → https://www.docker.com/products/docker-desktop

#### Step 1 — Clone the Repository
```bash
git clone https://github.com/SNSanjana/multimodal-rag-assistant.git
cd multimodal-rag-assistant
```

#### Step 2 — Create Environment File
Create `backend/.env`:
```
PINECONE_API_KEY=your_pinecone_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

#### Step 3 — Run Everything
```bash
docker-compose up --build
```

✅ Backend → `http://localhost:8000`
✅ Frontend → `http://localhost:3000`

#### Stop Docker
```bash
docker-compose down
```

---

## 💡 How to Use the Application

### Step 1 — Upload Your Study Material

| Button | Accepted Formats | What it does |
|---|---|---|
| 📄 Upload PDF | `.pdf` | Indexes all text for search |
| 🖼️ Upload Image | `.jpg`, `.png`, `.jpeg` | Generates caption + indexes |
| 🎵 Upload Audio | `.mp3`, `.wav`, `.ogg` | Transcribes + indexes |

### Step 2 — Choose Search Mode

| Mode | What it searches |
|---|---|
| 🤖 Auto-detect | AI picks best source automatically |
| 📄 PDF Only | Only searches your uploaded PDF |
| 🎵 Audio Only | Only searches your uploaded audio |
| 🖼️ Images Only | Only searches your uploaded images |
| 📚 Mixed | Searches PDF + Audio together |

### Step 3 — Ask Your Question
Type any question related to your uploaded material and click **Ask Question**.

### Step 4 — View Knowledge Graph
Click **Show Graph** to see a visual map of how your question connects to retrieved content.

---

## 🧪 Example Student Queries

```
📄 From PDF lecture notes:
   "What is gradient descent?"
   "Explain the difference between supervised and unsupervised learning"
   "Summarize chapter 3"
   "What are the key points in this document?"

🎵 From recorded lecture:
   "What topics did the professor cover today?"
   "What did the teacher say about neural networks?"
   "Was any assignment mentioned in the lecture?"

🖼️ From class diagram or image:
   "What does this diagram show?"
   "Explain the flowchart in the image"
   "What process is illustrated here?"

📚 Mixed — searching everything:
   "Give me a complete summary of today's class"
   "What are the key points from all my materials?"
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check — confirms server is running |
| POST | `/upload` | Upload and index a PDF file |
| POST | `/upload-image` | Upload and index an image |
| POST | `/upload-audio` | Upload and transcribe audio file |
| POST | `/query` | Query across PDF and audio content |
| POST | `/query-image` | Query across image content |
| POST | `/graph` | Get knowledge graph nodes and edges |
| DELETE | `/clear-all` | Clear all Pinecone indexes |
| DELETE | `/clear-pdf` | Clear PDF index only |
| GET | `/check-audio` | Debug — check audio index contents |

### Example Query Request
```json
POST /query
{
  "query": "What is machine learning?",
  "filename": "lecture1.pdf",
  "type": "pdf"
}
```

### Example Query Response
```json
{
  "answer": "Machine learning is a subset of AI that enables systems to learn from data...",
  "type_used": "pdf",
  "filename_filter": "lecture1.pdf"
}
```

---

## 🐛 Common Issues & Fixes

| Problem | Cause | Fix |
|---|---|---|
| `uvicorn not recognized` | venv not active | Run `venv\Scripts\activate` first |
| `GROQ_API_KEY not set` | .env not found | Check `.env` is inside `backend/` folder |
| Audio not transcribing | FFmpeg missing | Install FFmpeg and add to PATH |
| Wrong answers from old PDF | Old data in Pinecone | Hit `DELETE /clear-all` in Swagger UI |
| Image upload failing | Wrong index dimensions | Check `image-index` has 512 dims in Pinecone |
| Models downloading slowly | First run only | Wait — downloads only happen once |
| Frontend not connecting | Backend not running | Start backend first on port 8000 |

---

## 🔒 Security Notes

- Never commit your `.env` file — it is listed in `.gitignore`
- API keys are loaded at runtime via `python-dotenv`
- All uploaded content is stored as vector embeddings — not raw files
- Each query is filtered by filename so you only get answers from your own uploads

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch:
```bash
git checkout -b feature/your-feature-name
```
3. Make your changes and commit:
```bash
git commit -m "feat: describe what you added"
```
4. Push to your branch:
```bash
git push origin feature/your-feature-name
```
5. Open a Pull Request on GitHub

---



## 👩‍💻 Author

**S N Sanjana**
3rd Year B.Tech — Artificial Intelligence & Machine Learning
Ramaiah Institute of Technology (MSRIT), Bangalore

---

*Built with ❤️ to make studying smarter — not harder.*
```

---


