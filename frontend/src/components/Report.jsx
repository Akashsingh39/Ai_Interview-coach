import { useEffect, useState } from "react";
import { getReport } from "../api.js";

export default function Report({ sessionId }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getReport(sessionId).then(setData).catch((e) => setError(e.message));
  }, [sessionId]);

  if (error) return <p className="error" role="alert">{error}</p>;
  if (!data) return <p className="muted" role="status">Building your improvement plan…</p>;

  const s = data.scores;
  return (
    <div className="panel">
      <h2>Your interview report</h2>
      <div className="scores">
        <div className="score big"><strong>{s.overall}</strong><span>Overall /10</span></div>
        <div className="score"><strong>{s.technical}</strong><span>Technical</span></div>
        <div className="score"><strong>{s.communication}</strong><span>Communication</span></div>
      </div>
      <p>{data.summary}</p>

      <div className="cols">
        <div>
          <h4>Strengths</h4>
          <ul>{data.top_strengths?.map((x, k) => <li key={k}>{x}</li>)}</ul>
        </div>
        <div>
          <h4>Work on next</h4>
          <ul>{data.priority_areas?.map((x, k) => <li key={k}><b>{x.area}:</b> {x.why}</li>)}</ul>
        </div>
      </div>

      <h3>7-day improvement plan</h3>
      <ol className="plan">
        {data.plan?.map((d) => (
          <li key={d.day}>
            <b>Day {d.day}: {d.focus}</b> <span className="muted">({d.minutes} min)</span>
            <ul>{d.tasks.map((t, k) => <li key={k}>{t}</li>)}</ul>
          </li>
        ))}
      </ol>

      <h3>Practice these next</h3>
      <ul>{data.practice_questions?.map((x, k) => <li key={k}>{x}</li>)}</ul>
    </div>
  );
}
