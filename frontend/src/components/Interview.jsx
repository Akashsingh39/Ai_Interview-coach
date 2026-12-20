import { useRef, useState } from "react";
import { sendAudio, sendText } from "../api.js";
import Feedback from "./Feedback.jsx";

export default function Interview({ session, onFinish }) {
  const { session_id, questions, skills } = session;
  const [i, setI] = useState(0);
  const [recording, setRecording] = useState(false);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [typed, setTyped] = useState("");
  const [textMode, setTextMode] = useState(false);
  const recorder = useRef(null);
  const chunks = useRef([]);

  const q = questions[i];
  const last = i === questions.length - 1;

  const speak = () => {
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(new SpeechSynthesisUtterance(q.question));
  };

  const start = async () => {
    setError("");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const rec = new MediaRecorder(stream);
      chunks.current = [];
      rec.ondataavailable = (e) => chunks.current.push(e.data);
      rec.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        setBusy(true);
        try {
          const blob = new Blob(chunks.current, { type: "audio/webm" });
          setResult(await sendAudio(session_id, i, blob));
        } catch (err) {
          setError(err.message);
        } finally {
          setBusy(false);
        }
      };
      rec.start();
      recorder.current = rec;
      setRecording(true);
    } catch {
      setError("Microphone unavailable. Allow access, or switch to typing.");
      setTextMode(true);
    }
  };

  const stop = () => {
    recorder.current?.stop();
    setRecording(false);
  };

  const submitText = async () => {
    setBusy(true);
    setError("");
    try {
      setResult(await sendText(session_id, i, typed));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const next = () => {
    if (last) return onFinish();
    setI(i + 1);
    setResult(null);
    setTyped("");
  };

  return (
    <div className="panel">
      <p className="progress">Question {i + 1} of {questions.length} · {q.type}</p>
      <h2 className="question">{q.question}</h2>

      {!result && (
        <>
          <div className="actions">
            <button onClick={speak} className="secondary">Read aloud</button>
            {!textMode && !recording && (
              <button className="primary" onClick={start} disabled={busy}>Start answering</button>
            )}
            {recording && <button className="danger" onClick={stop}>Stop and submit</button>}
            <button className="link" onClick={() => setTextMode(!textMode)}>
              {textMode ? "Use voice instead" : "Type instead"}
            </button>
          </div>

          {recording && <p className="live" role="status">Recording… speak naturally.</p>}
          {textMode && (
            <>
              <textarea rows="6" value={typed} onChange={(e) => setTyped(e.target.value)}
                placeholder="Type your answer as you would say it" />
              <button className="primary" onClick={submitText} disabled={busy || typed.length < 5}>
                Submit answer
              </button>
            </>
          )}
          {busy && <p className="muted" role="status">Transcribing and scoring your answer…</p>}
          {error && <p className="error" role="alert">{error}</p>}
          <p className="muted small">Skills picked up from your resume: {skills.join(", ") || "none"}</p>
        </>
      )}

      {result && (
        <>
          <Feedback result={result} />
          <button className="primary" onClick={next}>
            {last ? "See my report" : "Next question"}
          </button>
        </>
      )}
    </div>
  );
}
