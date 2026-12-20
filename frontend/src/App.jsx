import { useState } from "react";
import Setup from "./components/Setup.jsx";
import Interview from "./components/Interview.jsx";
import Report from "./components/Report.jsx";

export default function App() {
  const [session, setSession] = useState(null);
  const [finished, setFinished] = useState(false);

  const restart = () => {
    setSession(null);
    setFinished(false);
  };

  return (
    <div className="shell">
      <header className="top">
        <h1>AI Interview Coach</h1>
        {session && <button className="link" onClick={restart}>Start over</button>}
      </header>
      <main>
        {!session && <Setup onReady={setSession} />}
        {session && !finished && <Interview session={session} onFinish={() => setFinished(true)} />}
        {session && finished && <Report sessionId={session.session_id} />}
      </main>
    </div>
  );
}
