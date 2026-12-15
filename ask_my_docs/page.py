"""The one-page demo: a question box, a search mode choice, and the answer with sources."""

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ask My Docs</title>
<style>
  body { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; margin: 0; background: #f4f5f7; color: #1d2330; }
  main { max-width: 760px; margin: 0 auto; padding: 24px 16px 48px; }
  h1 { font-size: 1.6rem; margin: 0 0 4px; }
  p.lead { margin: 0 0 20px; color: #4a5568; }
  .card { background: #fff; border: 1px solid #dde2ea; border-radius: 10px; padding: 16px; margin-bottom: 16px; }
  textarea { width: 100%; box-sizing: border-box; min-height: 70px; font: inherit; padding: 10px; border: 1px solid #c3cad6; border-radius: 8px; }
  select { font: inherit; padding: 8px 10px; border: 1px solid #c3cad6; border-radius: 8px; background: #fff; }
  button { font: inherit; padding: 9px 16px; border: 0; border-radius: 8px; background: #2b59c3; color: #fff; cursor: pointer; }
  button:disabled { opacity: 0.6; cursor: default; }
  .samples { margin: 10px 0; }
  .samples button { background: #e8ecf3; color: #1d2330; font-size: 0.85rem; margin: 0 6px 6px 0; padding: 6px 10px; }
  .row { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
  .error { color: #9b1c1c; }
  .meta { color: #5c6675; font-size: 0.85rem; margin: 8px 0 0; }
  h2 { font-size: 1rem; margin: 14px 0 4px; }
  #answer { line-height: 1.5; }
  ul#sources { margin: 4px 0 0; padding-left: 20px; }
  .hit { border-top: 1px solid #e6e9ef; padding: 8px 0; font-size: 0.9rem; }
  .hit strong { color: #1c3f94; }
  .hit p { margin: 2px 0 0; color: #3d4757; }
  [hidden] { display: none !important; }
</style>
</head>
<body>
<main>
  <h1>Ask My Docs</h1>
  <p class="lead">Ask a question about the 8 sample documents on Git, HTTP, Python, Docker, SQL, APIs, machine learning, and testing. Every answer quotes the documents and shows the file it came from. No API key and no language model: the answer is built from the document sentences, so it is the same every time.</p>
  <div class="card">
    <label for="question"><strong>Your question</strong></label>
    <textarea id="question" maxlength="300" placeholder="For example: What is the difference between an inner join and a left join?"></textarea>
    <div class="samples">
      <button type="button" data-sample="What is the difference between an inner join and a left join?">SQL sample</button>
      <button type="button" data-sample="Why should you not commit the .venv folder?">Git sample</button>
      <button type="button" data-sample="What does status code 404 mean?">HTTP sample</button>
    </div>
    <div class="row">
      <label for="mode"><strong>Search method</strong></label>
      <select id="mode">
        <option value="hybrid" selected>hybrid (keyword + vector)</option>
        <option value="keyword">keyword (BM25)</option>
        <option value="vector">vector (TF-IDF)</option>
      </select>
      <button id="go" type="button">Ask</button>
      <span id="status" class="meta"></span>
    </div>
  </div>
  <div id="error" class="card error" hidden></div>
  <div id="out" class="card" hidden>
    <h2>Answer</h2>
    <div id="answer"></div>
    <h2>Sources</h2>
    <ul id="sources"></ul>
    <h2>Top search results</h2>
    <div id="results"></div>
  </div>
  <p class="meta">Search quality on 58 eval questions: keyword 100.0%, vector 94.8%, hybrid 96.6% top-1; all three 100% top-3. Code: <a href="https://github.com/Juzarmm/ask-my-docs">github.com/Juzarmm/ask-my-docs</a>. API: <code>POST /api/ask</code> with <code>{"question": "...", "mode": "hybrid"}</code> and <code>GET /health</code>.</p>
</main>
<script>
const $ = (id) => document.getElementById(id);
const go = $("go");
document.querySelectorAll("[data-sample]").forEach((b) => b.addEventListener("click", () => { $("question").value = b.dataset.sample; }));
go.addEventListener("click", async () => {
  const question = $("question").value.trim();
  $("error").hidden = true;
  if (!question) { $("status").textContent = "Write a question first."; return; }
  go.disabled = true;
  $("status").textContent = "Searching the documents...";
  try {
    const res = await fetch("/api/ask", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question, mode: $("mode").value }) });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || ("Request failed: HTTP " + res.status));
    $("answer").textContent = data.answer;
    const sources = $("sources");
    sources.innerHTML = "";
    data.sources.forEach((source) => {
      const li = document.createElement("li");
      li.textContent = source;
      sources.appendChild(li);
    });
    const results = $("results");
    results.innerHTML = "";
    data.results.forEach((hit, index) => {
      const box = document.createElement("div");
      box.className = "hit";
      const label = document.createElement("strong");
      label.textContent = "[" + (index + 1) + "] " + hit.source + " (score " + hit.score + ")";
      const text = document.createElement("p");
      text.textContent = hit.text;
      box.appendChild(label);
      box.appendChild(text);
      results.appendChild(box);
    });
    $("out").hidden = false;
    $("status").textContent = "";
  } catch (err) {
    $("error").textContent = err.message;
    $("error").hidden = false;
    $("status").textContent = "";
  } finally {
    go.disabled = false;
  }
});
</script>
</body>
</html>
"""
