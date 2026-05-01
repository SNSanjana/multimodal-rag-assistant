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
| openai/whisper-base | Audio → text transcription |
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
│   └── .env                  # API keys — NOT committed to GitHub
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx           # Main UI component
│   │   └── GraphView.js      # Knowledge graph visualization
│   ├── package.json
│   └── public/
│
├── .gitignore
└── README.md
```

---

## ⚙️ Installation & Setup

### Prerequisites
Make sure you have these installed:
- ✅ Python 3.11+
- ✅ Node.js 18+
- ✅ FFmpeg (required for audio)
- ✅ Git

### 1. Clone the Repository
```bash
git clone https://github.com/SNSanjana/multimodal-rag-assistant.git
cd multimodal-rag-assistant
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Variables
Create a file called `.env` inside the `backend/` folder:
```
PINECONE_API_KEY=your_pinecone_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

Get your free API keys from:
- 🔑 Pinecone → https://app.pinecone.io → API Keys
- 🔑 Groq → https://console.groq.com → API Keys

### 4. Pinecone Index Setup
Create **3 indexes** in your Pinecone dashboard with these exact settings:

| Index Name | Dimensions | Metric | Cloud | Region |
|---|---|---|---|---|
| `rag-index` | 384 | cosine | AWS | us-east-1 |
| `image-index` | 512 | cosine | AWS | us-east-1 |
| `audio-index` | 384 | cosine | AWS | us-east-1 |

### 5. FFmpeg Setup (Windows)
1. Download from https://ffmpeg.org/download.html
2. Extract and add the `bin` folder to your System PATH
3. Test: open terminal and run `ffmpeg -version`

### 6. Run the Backend
```bash
cd backend
venv\Scripts\activate
uvicorn main:app --reload
```
- Backend: `http://localhost:8000`
- API Docs: `http://localhost:8000/docs`

### 7. Run the Frontend
Open a new terminal:
```bash
cd frontend
npm install
npm start
```
- Frontend: `http://localhost:3000`

---

## 💡 How to Use

### Step 1 — Upload Your Study Material

| Button | What to upload |
|---|---|
| 📄 Upload PDF | Lecture notes, textbook chapters, study guides |
| 🖼️ Upload Image | Diagrams, slides, whiteboard photos |
| 🎵 Upload Audio | Recorded lectures, voice notes, class recordings |

### Step 2 — Choose Search Mode

| Mode | Best for |
|---|---|
| 🤖 Auto-detect | Not sure — let AI decide |
| 📄 PDF Only | Questions from your uploaded PDF |
| 🎵 Audio Only | Questions from your uploaded recording |
| 🖼️ Images Only | Questions about uploaded images |
| 📚 Mixed | Search PDF and Audio together |

### Step 3 — Ask Your Question

Type any question related to your uploaded material and click **Ask Question**.

### Step 4 — View Knowledge Graph

Click **Show Graph** to see a visual map of how your question relates to the retrieved content.

---

## 🧪 Example Student Queries

```
📄 From PDF lecture notes:
   "What is gradient descent?"
   "Explain the difference between supervised and unsupervised learning"
   "Summarize chapter 3"

🎵 From recorded lecture:
   "What topics did the professor cover today?"
   "What did the teacher say about neural networks?"
   "Was homework mentioned in the lecture?"

🖼️ From class diagram:
   "What does this architecture diagram show?"
   "Explain the flowchart in the image"
   "What process is shown in this diagram?"

📚 Mixed search:
   "Give me a complete summary of today's class"
   "What are the key points from all materials?"
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| POST | `/upload` | Upload and index a PDF |
| POST | `/upload-image` | Upload and index an image |
| POST | `/upload-audio` | Upload and transcribe audio |
| POST | `/query` | Query PDF and audio content |
| POST | `/query-image` | Query image content |
| POST | `/graph` | Get knowledge graph nodes and edges |
| DELETE | `/clear-all` | Clear all Pinecone indexes |
| DELETE | `/clear-pdf` | Clear PDF index only |
| GET | `/check-audio` | Check audio index contents |

---

## 🔒 Security & Privacy

- Your `.env` file with API keys is never committed to GitHub
- All uploaded content is stored as vector embeddings — not raw files
- Each session tracks filenames so queries only search your uploaded content
- CORS configured for local development

---

## 🐛 Common Issues & Fixes

| Problem | Fix |
|---|---|
| `uvicorn not recognized` | Activate venv first: `venv\Scripts\activate` |
| `GROQ_API_KEY not set` | Check `.env` file is in `backend/` folder |
| Audio not transcribing | Make sure FFmpeg is installed and in PATH |
| Wrong answers from old PDF | Hit `DELETE /clear-all` in Swagger UI and re-upload |
| Image upload failing | Check `image-index` exists in Pinecone with 512 dims |

---





## 👩‍💻 Author

**S N Sanjana**
3rd Year B.Tech — Artificial Intelligence & Machine Learning
Ramaiah Institute of Technology (MSRIT), Bangalore

---

*Built with ❤️ to make studying smarter — not harder.*
```

---

