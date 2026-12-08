async function request(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) {
    let detail = "Request failed";
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch (e) {
      detail = res.statusText || detail;
    }
    throw new Error(detail);
  }
  return res.json();
}

export function getCatalog() {
  return request("/api/catalog");
}

export function assess(role, scores) {
  return request("/api/assess", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ role, scores })
  });
}

export function createQuiz({ file, text, count }) {
  const form = new FormData();
  if (file) form.append("file", file);
  form.append("text", text || "");
  form.append("count", String(count));
  return request("/api/quiz", { method: "POST", body: form });
}
