import { useState } from "react";
import { createSession } from "../api.js";

export default function Setup({ onReady }) {
  const [file, setFile] = useState(null);
  const [role, setRole] = useState("Software Engineer");
  const [level, setLevel] = useState("junior");
  const [count, setCount] = useState(6);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    if (!file) return setError("Choose your resume (PDF, DOCX or TXT).");
    setBusy(true);
    setError("");
    try {
      const form = new FormData();
      form.append("resume_file", file);
      form.append("role", role);
      form.append("level", level);
      form.append("num_questions", count);
      onReady(await createSession(form));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="panel setup" onSubmit={submit}>
      <h2>Practice with questions from your own resume</h2>
      <p className="muted">
        Upload your resume, answer out loud, and get feedback on your technical
        answer, grammar and delivery.
      </p>

      <label>
        Resume
        <input type="file" accept=".pdf,.docx,.txt" onChange={(e) => setFile(e.target.files[0])} />
      </label>
      <label>
        Target role
        <input value={role} onChange={(e) => setRole(e.target.value)} />
      </label>
      <div className="row">
        <label>
          Level
          <select value={level} onChange={(e) => setLevel(e.target.value)}>
            <option value="intern">Intern</option>
            <option value="junior">Junior</option>
            <option value="mid">Mid-level</option>
            <option value="senior">Senior</option>
          </select>
        </label>
        <label>
          Questions
          <input type="number" min="3" max="12" value={count} onChange={(e) => setCount(e.target.value)} />
        </label>
      </div>

      {error && <p className="error" role="alert">{error}</p>}
      <button className="primary" disabled={busy}>
        {busy ? "Reading your resume…" : "Generate interview"}
      </button>
    </form>
  );
}
