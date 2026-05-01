import React, { useState } from "react";
import ForceGraph2D from "react-force-graph-2d";

const API = "http://127.0.0.1:8000";

function GraphView() {
  const [query, setQuery] = useState("");
  const [graphData, setGraphData] = useState({ nodes: [], links: [] });
  const [loading, setLoading] = useState(false);

  const fetchGraph = async () => {
    if (!query) return alert("Enter a query");

    setLoading(true);

    const res = await fetch(`${API}/graph`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ query })
    });

    const data = await res.json();

    if (data.error) {
      alert(data.error);
      setLoading(false);
      return;
    }

    // Convert backend edges → links
    const links = data.edges.map((e) => ({
      source: e.source,
      target: e.target
    }));

    setGraphData({
      nodes: data.nodes,
      links: links
    });

    setLoading(false);
  };

  // 🎨 Color by type
  const getColor = (node) => {
    if (node.type === "query") return "#ff4d4f";
    if (node.type === "pdf") return "#1890ff";
    if (node.type === "audio") return "#52c41a";
    if (node.type === "image") return "#722ed1";
    return "#999";
  };

  return (
    <div style={{ padding: 20 }}>
      <h2 style={{ textAlign: "center" }}>🧠 Graph RAG Visualization</h2>

      {/* Input */}
      <div style={{ textAlign: "center", marginBottom: 15 }}>
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask something to visualize graph..."
          style={{
            padding: 8,
            width: 300,
            borderRadius: 5,
            border: "1px solid #ccc"
          }}
        />

        <button
          onClick={fetchGraph}
          style={{
            marginLeft: 10,
            padding: "8px 14px",
            background: "black",
            color: "white",
            border: "none",
            borderRadius: 5,
            cursor: "pointer"
          }}
        >
          {loading ? "Loading..." : "Generate Graph"}
        </button>
      </div>

      {/* Graph */}
      <div style={{ height: "600px", border: "1px solid #ddd" }}>
        <ForceGraph2D
          graphData={graphData}
          nodeAutoColorBy="type"
          nodeCanvasObject={(node, ctx, globalScale) => {
            const label = node.label;
            const fontSize = 12 / globalScale;
            ctx.font = `${fontSize}px Arial`;
            ctx.fillStyle = getColor(node);

            ctx.beginPath();
            ctx.arc(node.x, node.y, 6, 0, 2 * Math.PI, false);
            ctx.fill();

            ctx.fillStyle = "#000";
            ctx.fillText(label, node.x + 8, node.y + 3);
          }}
          linkDirectionalParticles={2}
          linkDirectionalParticleSpeed={0.005}
        />
      </div>

      {/* Legend */}
      <div style={{ marginTop: 15 }}>
        <strong>Legend:</strong>
        <ul>
          <li style={{ color: "#ff4d4f" }}>● Query</li>
          <li style={{ color: "#1890ff" }}>● PDF</li>
          <li style={{ color: "#52c41a" }}>● Audio</li>
          <li style={{ color: "#722ed1" }}>● Image</li>
        </ul>
      </div>
    </div>
  );
}

export default GraphView;