import { useState } from "react";
import GraphView from "./GraphView";

function App() {
  const [pdf, setPdf] = useState(null);
  const [image, setImage] = useState(null);
  const [audio, setAudio] = useState(null);
  const [query, setQuery] = useState("");
  const [answer, setAnswer] = useState("");
  const [searchMode, setSearchMode] = useState("auto");
  const [loading, setLoading] = useState(false);
  const [showGraph, setShowGraph] = useState(false);

  const [uploadedPDF, setUploadedPDF] = useState(null);
  const [uploadedAudio, setUploadedAudio] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("");

  const API = "http://127.0.0.1:8000";

  const btnStyleBlue = {
    marginTop: 5, padding: "6px 12px", background: "#007bff",
    color: "white", border: "none", borderRadius: 5, cursor: "pointer"
  };
  const btnStyleGreen = { ...btnStyleBlue, background: "#28a745" };
  const btnStylePurple = { ...btnStyleBlue, background: "#6f42c1" };
  const btnStyleBlack = { ...btnStyleBlue, background: "black", width: "100%" };

  // -------- UPLOAD PDF --------
  const uploadPDF = async () => {
    if (!pdf) return alert("Select PDF");
    setUploadStatus("Uploading PDF...");
    const fd = new FormData();
    fd.append("file", pdf);
    const res = await fetch(`${API}/upload`, { method: "POST", body: fd });
    const data = await res.json();
    setUploadedPDF(data.filename);
    setUploadStatus(`✅ PDF uploaded: ${data.filename}`);
    alert(`✅ PDF uploaded! ${data.chunks} chunks stored.`);
  };

  // -------- UPLOAD IMAGE --------
  const uploadImage = async () => {
    if (!image) return alert("Select image");
    setUploadStatus("Uploading image...");
    const fd = new FormData();
    fd.append("file", image);
    const res = await fetch(`${API}/upload-image`, { method: "POST", body: fd });
    const data = await res.json();
    setUploadStatus(`✅ Image uploaded! Caption: ${data.description || "No caption"}`);
    alert(`✅ Image uploaded!\nCaption: ${data.description || "No caption"}`);
  };

  // -------- UPLOAD AUDIO --------
  const uploadAudio = async () => {
    if (!audio) return alert("Select audio");
    setUploadStatus("Uploading audio... (may take a minute)");
    const fd = new FormData();
    fd.append("file", audio);
    const res = await fetch(`${API}/upload-audio`, { method: "POST", body: fd });
    const data = await res.json();
    setUploadedAudio(data.filename);
    setUploadStatus(`✅ Audio uploaded: ${data.filename}`);
    alert(`✅ Audio uploaded!`);
  };

  // -------- ASK QUESTION --------
  const ask = async () => {
    if (!query) return alert("Enter a question");
    setLoading(true);
    setAnswer("Thinking...");

    const body = { query: query };

    if (searchMode === "pdf" && uploadedPDF) {
      body.filename = uploadedPDF;
      body.type = "pdf";
    } else if (searchMode === "audio" && uploadedAudio) {
      body.filename = uploadedAudio;
      body.audio_filename = uploadedAudio;
      body.type = "audio";
    } else if (searchMode === "image") {
      body.type = "image";
    } else if (searchMode === "auto" || searchMode === "mixed") {
      if (uploadedPDF) body.filename = uploadedPDF;
      if (uploadedAudio) body.audio_filename = uploadedAudio;
      body.type = searchMode;
    }

    console.log("Sending to backend:", body);

    try {
      const res = await fetch(`${API}/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
      });
      const data = await res.json();
      setAnswer(data.answer || "No answer received");
    } catch (err) {
      setAnswer("Error connecting to backend");
      console.error(err);
    }

    setLoading(false);
  };

  return (
    <div style={{
      padding: 30, fontFamily: "Arial",
      backgroundColor: "#f5f5f5", minHeight: "100vh"
    }}>
      <h2 style={{ textAlign: "center", marginBottom: 20 }}>
        🚀 Multi-Modal RAG System
      </h2>

      <div style={{
        background: "white", padding: 20, borderRadius: 10,
        maxWidth: 600, margin: "auto",
        boxShadow: "0 2px 8px rgba(0,0,0,0.1)"
      }}>

        {/* Upload Status Banner */}
        {uploadStatus && (
          <div style={{
            background: "#e8f5e9", border: "1px solid #a5d6a7",
            borderRadius: 5, padding: "8px 12px",
            marginBottom: 15, fontSize: 13, color: "#2e7d32"
          }}>
            {uploadStatus}
          </div>
        )}

        {/* Active Files Indicator */}
        <div style={{
          background: "#f0f4ff", border: "1px solid #c5cae9",
          borderRadius: 5, padding: "8px 12px",
          marginBottom: 15, fontSize: 12
        }}>
          <strong>Active files:</strong><br />
          📄 PDF: {uploadedPDF || "none"}<br />
          🎵 Audio: {uploadedAudio || "none"}
        </div>

        {/* PDF */}
        <div style={{ marginBottom: 15 }}>
          <h4>📄 Upload PDF</h4>
          <input type="file" accept=".pdf"
            onChange={(e) => setPdf(e.target.files[0])} />
          <br />
          <button onClick={uploadPDF} style={btnStyleBlue}>Upload PDF</button>
        </div>

        {/* Image */}
        <div style={{ marginBottom: 15 }}>
          <h4>🖼️ Upload Image</h4>
          <input type="file" accept="image/*"
            onChange={(e) => setImage(e.target.files[0])} />
          <br />
          <button onClick={uploadImage} style={btnStyleGreen}>Upload Image</button>
        </div>

        {/* Audio */}
        <div style={{ marginBottom: 15 }}>
          <h4>🎵 Upload Audio</h4>
          <input type="file" accept="audio/*"
            onChange={(e) => setAudio(e.target.files[0])} />
          <br />
          <button onClick={uploadAudio} style={btnStylePurple}>Upload Audio</button>
        </div>

        <hr />

        {/* Search Mode */}
        <div style={{ marginBottom: 15 }}>
          <h4>🔍 Search Mode</h4>
          <select value={searchMode}
            onChange={(e) => setSearchMode(e.target.value)}
            style={{
              width: "100%", padding: 8, borderRadius: 5,
              border: "1px solid #ccc", marginBottom: 10
            }}>
            <option value="auto">🤖 Auto-detect</option>
            <option value="pdf">📄 PDF Only</option>
            <option value="audio">🎵 Audio Only</option>
            <option value="image">🖼️ Images Only</option>
            <option value="mixed">📚 Mixed</option>
          </select>
        </div>

        {/* Query */}
        <h4>❓ Ask Question</h4>
        <textarea value={query}
          onChange={(e) => setQuery(e.target.value)}
          rows="3"
          style={{
            width: "100%", padding: 8, marginBottom: 10,
            borderRadius: 5, border: "1px solid #ccc"
          }} />

        <button onClick={ask} style={btnStyleBlack} disabled={loading}>
          {loading ? "Processing..." : "Ask Question"}
        </button>

        {/* Answer */}
        <h4 style={{ marginTop: 20 }}>💡 Answer:</h4>
        <div style={{
          background: "#fafafa", padding: 12, borderRadius: 5,
          minHeight: 80, border: "1px solid #ddd", whiteSpace: "pre-wrap"
        }}>
          {answer || "Ask a question to get an answer..."}
        </div>

        {/* Graph Toggle */}
        <button onClick={() => setShowGraph(!showGraph)}
          style={{
            marginTop: 15, padding: "8px 12px", background: "#222",
            color: "white", border: "none", borderRadius: 5,
            cursor: "pointer", width: "100%"
          }}>
          {showGraph ? "Hide Graph 🔽" : "Show Graph 🧠"}
        </button>

      </div>

      {/* Graph Section */}
      {showGraph && (
        <div style={{ marginTop: 30 }}>
          <GraphView />
        </div>
      )}

    </div>
  );
}

export default App;