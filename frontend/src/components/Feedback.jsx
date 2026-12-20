function Score({ label, value }) {
  return (
    <div className="score">
      <strong>{value ?? "–"}</strong>
      <span>{label}</span>
    </div>
  );
}

const List = ({ title, items }) =>
  items?.length ? (
    <div>
      <h4>{title}</h4>
      <ul>{items.map((x, k) => <li key={k}>{x}</li>)}</ul>
    </div>
  ) : null;

export default function Feedback({ result }) {
  const { transcript, evaluation: ev, metrics: m, grammar: g } = result;
  const fillers = Object.entries(m.filler_words).map(([w, n]) => `“${w}” × ${n}`);

  return (
    <div className="feedback">
      <div className="scores">
        <Score label="Technical /10" value={ev.score} />
        <Score label="Delivery /10" value={m.delivery_score} />
        <Score label="Grammar /10" value={g.grammar_score} />
        <Score label="Words per minute" value={m.words_per_minute} />
      </div>

      <h4>What we heard</h4>
      <blockquote>{transcript || "No speech detected."}</blockquote>

      <div className="cols">
        <List title="Strengths" items={ev.strengths} />
        <List title="Missing or incorrect" items={ev.gaps} />
      </div>

      <h4>Stronger answer</h4>
      <p>{ev.ideal_answer}</p>

      {g.issues?.length > 0 && (
        <>
          <h4>Grammar fixes</h4>
          <ul>
            {g.issues.map((x, k) => (
              <li key={k}><s>{x.original}</s> → <b>{x.correction}</b>. {x.note}</li>
            ))}
          </ul>
        </>
      )}

      <List title="Communication tips" items={g.clarity_tips} />
      {g.improved_opening && <p><b>Try opening with:</b> {g.improved_opening}</p>}

      <p className="muted small">
        {m.word_count} words · {m.long_pauses} long pauses · {m.filler_rate_per_100_words} fillers per 100 words
        {fillers.length ? ` (${fillers.join(", ")})` : ""}
      </p>
      {ev.follow_up && <p className="muted small">Likely follow-up: {ev.follow_up}</p>}
    </div>
  );
}
