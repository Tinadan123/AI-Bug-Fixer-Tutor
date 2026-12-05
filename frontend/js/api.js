// Talks to the Flask backend.

async function requestEndpoint(path, body) {
  const response = await fetch(`${API_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal: activeAbort?.signal
  });

  const data = await response.json().catch(() => ({
    error: "The server returned an unreadable response."
  }));

  if (!response.ok) {
    throw new Error(data.error || `Server error (${response.status})`);
  }

  return data;
}
