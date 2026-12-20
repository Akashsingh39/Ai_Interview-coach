async function handle(res) {
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Request failed (${res.status})`);
  }
  return res.json();
}

export const createSession = (form) =>
  fetch("/api/sessions", { method: "POST", body: form }).then(handle);

export const sendAudio = (sessionId, index, blob) => {
  const form = new FormData();
  form.append("index", index);
  form.append("audio", blob, "answer.webm");
  return fetch(`/api/sessions/${sessionId}/answer/audio`, { method: "POST", body: form }).then(handle);
};

export const sendText = (sessionId, index, text) =>
  fetch(`/api/sessions/${sessionId}/answer/text`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ index, text }),
  }).then(handle);

export const getReport = (sessionId) =>
  fetch(`/api/sessions/${sessionId}/report`).then(handle);
