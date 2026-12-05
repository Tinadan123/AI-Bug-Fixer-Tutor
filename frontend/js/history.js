// Scan history saved in the browser (localStorage).

function getHistory() {
  try {
    const value = JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
    return Array.isArray(value) ? value : [];
  } catch {
    return [];
  }
}

function saveHistory(items) {
  try {
    localStorage.setItem(
      HISTORY_KEY,
      JSON.stringify(items.slice(0, MAX_HISTORY))
    );
    return true;
  } catch {
    toast("Could not save history. Browser storage may be full.");
    return false;
  }
}

function makeRecord(report, correctedCode = "", explanationOverride = "") {
  const code = $("codeInput").value;

  return {
    id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
    date: new Date().toISOString(),
    language: $("language").value,
    lines: code ? code.split(/\r\n|\r|\n/).length : 0,
    originalCode: code,
    correctedCode,
    analysis: report.summary || "Code scan",
    issues: report.issues || [],
    explanation: explanationOverride || report.explanation || ""
  };
}

function saveRecord(record) {
  const items = getHistory();
  items.unshift(record);
  saveHistory(items);
  renderHistory();
}

/* History rendering */
function renderHistory() {
  if (!$("historyList")) return;

  const query = $("historySearch")?.value.trim().toLowerCase() || "";
  const language = $("historyLanguage")?.value || "all";

  const items = getHistory().filter((record) => {
    const languageMatches =
      language === "all" || record.language === language;

    const text = [
      record.language,
      record.analysis,
      record.originalCode,
      record.correctedCode,
      record.explanation
    ].join(" ").toLowerCase();

    return languageMatches && text.includes(query);
  });

  if (!items.length) {
    $("historyList").innerHTML =
      '<div class="empty-state">No matching history records.</div>';
    return;
  }

  $("historyList").innerHTML = items.map((record) => `
    <article class="history-card">
      <div class="history-top">
        <div>
          <div class="history-title">
            ${escapeHtml(languageName(record.language))} ·
            ${Number(record.lines || 0).toLocaleString()} lines
          </div>

          <div class="history-meta">
            ${escapeHtml(new Date(record.date).toLocaleString())} ·
            ${escapeHtml(record.analysis || "Scan record")}
          </div>
        </div>

        <span class="severity info">${(record.issues || []).length} issues</span>
      </div>

      <div class="history-actions">
        <button class="btn btn-ghost" data-action="details" data-id="${escapeHtml(record.id)}">View details</button>
        <button class="btn btn-ghost" data-action="load" data-id="${escapeHtml(record.id)}">Load code</button>
        <button class="btn btn-ghost" data-action="copy" data-id="${escapeHtml(record.id)}">Copy record</button>
        <button class="btn btn-danger" data-action="delete" data-id="${escapeHtml(record.id)}">Delete</button>
      </div>

      <div class="history-details" id="detail-${escapeHtml(record.id)}" hidden>
        <div class="detail-block">
          <h4>Original code</h4>
          <pre>${escapeHtml(record.originalCode || "")}</pre>
          <button class="btn btn-ghost" data-action="copy-original" data-id="${escapeHtml(record.id)}">Copy original code</button>
        </div>

        ${record.correctedCode ? `
          <div class="detail-block">
            <h4>Fixed code</h4>
            <pre>${escapeHtml(record.correctedCode)}</pre>
            <button class="btn btn-ghost" data-action="copy-fixed" data-id="${escapeHtml(record.id)}">Copy fixed code</button>
          </div>` : ""}

        <div class="detail-block">
          <h4>Issues & explanation</h4>
          <p>${escapeHtml(record.analysis || "")}</p>
          <p>${escapeHtml((record.issues || []).map((issue) =>
            `${issue.severity}: ${issue.title} (line ${issue.line ?? "—"}) — ${issue.message}`
          ).join("\n"))}</p>
          <p>${escapeHtml(record.explanation || "")}</p>
        </div>
      </div>
    </article>
  `).join("");
}

// Turns all saved records into one text block (used by Copy / Export).
function historyAsText() {
  return getHistory().map((record) =>
    `${languageName(record.language)} | ${record.date}\n` +
    `${record.analysis}\nOriginal:\n${record.originalCode}\n` +
    `Fixed:\n${record.correctedCode || ""}\n` +
    `Explanation:\n${record.explanation || ""}`
  ).join("\n\n================\n\n");
}
