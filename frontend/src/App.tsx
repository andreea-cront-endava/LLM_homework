import { useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8081";

export default function App() {
  const [query, setQuery] = useState("");
  const [withTts, setWithTts] = useState(true);
  const [withImage, setWithImage] = useState(true);
  const [loading, setLoading] = useState(false);
  const [answer, setAnswer] = useState<string | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setAnswer(null);
    setAudioUrl(null);
    setImageUrl(null);
    try {
      const res = await fetch(`${API_BASE}/api/recommendations`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, tts: withTts, image: withImage }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      setAnswer(data.answer);
      if (data.audio_url) setAudioUrl(`${API_BASE}${data.audio_url}`);
      if (data.image_url) setImageUrl(`${API_BASE}${data.image_url}`);
    } catch (err: any) {
      setError(err.message || "Eroare la apelul API");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 900, margin: "0 auto", padding: 24, fontFamily: "Inter, system-ui, Arial" }}>
      <h1 style={{ fontSize: 28, marginBottom: 8 }}> Smart Librarian</h1>
      <p style={{ color: "#555", marginTop: 0 }}>Recomandări cu audio + imagine (React + FastAPI)</p>

      <form onSubmit={onSubmit} style={{ display: "grid", gap: 12, marginTop: 16 }}>
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="ex: distopii despre libertate și control"
          style={{ padding: 12, fontSize: 16, borderRadius: 8, border: "1px solid #ddd" }}
        />
        <div style={{ display: "flex", gap: 16, alignItems: "center" }}>
          <label style={{ display: "flex", gap: 8, alignItems: "center" }}>
            <input type="checkbox" checked={withTts} onChange={(e) => setWithTts(e.target.checked)} />
            Generează audio (mp3)
          </label>
          <label style={{ display: "flex", gap: 8, alignItems: "center" }}>
            <input type="checkbox" checked={withImage} onChange={(e) => setWithImage(e.target.checked)} />
            Generează imagine (png)
          </label>
          <button
            type="submit"
            disabled={loading || !query.trim()}
            style={{ padding: "10px 16px", borderRadius: 8, border: 0, background: "black", color: "white" }}
          >
            {loading ? "Se generează..." : "Generează recomandare"}
          </button>
        </div>
      </form>

      {error && <div style={{ marginTop: 16, color: "#b00020" }}>Eroare: {error}</div>}

      {answer && (
        <div style={{ marginTop: 24 }}>
          <h2 style={{ fontSize: 22, marginBottom: 8 }}>Răspuns</h2>
          <div style={{ border: "1px solid #eee", borderRadius: 8, padding: 16 }}>
           <p>{answer}</p>
          </div>
        </div>
      )}

      {audioUrl && (
        <div style={{ marginTop: 16 }}>
          <h3>Audio</h3>
          <audio controls src={audioUrl} style={{ width: "100%" }} />
          <a href={audioUrl} download style={{ display: "inline-block", marginTop: 8 }}>Descarcă MP3</a>
        </div>
      )}

      {imageUrl && (
        <div style={{ marginTop: 16 }}>
          <h3>Imagine</h3>
          <img src={imageUrl} alt="Copertă generată" style={{ maxWidth: "100%", borderRadius: 12, border: "1px solid #eee" }} />
          <div style={{ marginTop: 8 }}>
            <a href={imageUrl} download>Descarcă PNG</a>
          </div>
        </div>
      )}

      <footer style={{ marginTop: 48, color: "#888", fontSize: 13 }}>
        Rulează backend-ul pe <code>{API_BASE}</code>. Schimbă <code>VITE_API_BASE</code> dacă folosești alt port.
      </footer>
    </div>
  );
}
