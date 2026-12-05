// Bug report: build text, show issues, show summary.

function reportText(report = latestReport) {
  if (!report) return "No report available. Run a scan first.";

  const lines = [
    "AI BUG FIXER & TUTOR — BUG REPORT",
    `Summary: ${report.summary || "Scan complete"}`,
    `Lines scanned: ${report.lines_scanned ?? "N/A"}`,
    `Chunks processed: ${report.chunks_processed ?? "N/A"}`,
    `Mode: ${report.mode || "static"}`,
    "",
    "ISSUES"
  ];

  (report.issues || []).forEach((issue, index) => {
    lines.push(
      "",
      `${index + 1}. [${issue.severity || "info"}] ${issue.title || "Issue"}`,
      `Line: ${issue.line ?? "N/A"}`,
      `Message: ${issue.message || ""}`,
      `Suggestion: ${issue.suggestion || ""}`,
      issue.code ? `Code: ${issue.code}` : ""
    );
  });

  lines.push("", "EXPLANATION", report.explanation || "");
  return lines.join("\n");
}

function renderIssues(issues = []) {
  if (!$("issuesList")) return;

  const query = $("issueSearch")?.value.trim().toLowerCase() || "";
  const severity = $("severityFilter")?.value || "all";

  const filtered = issues.filter((issue) => {
    const matchesSeverity =
      severity === "all" || issue.severity === severity;

    const searchable = [
      issue.title,
      issue.message,
      issue.suggestion,
      issue.file,
      issue.line,
      issue.code
    ].join(" ").toLowerCase();

    return matchesSeverity && searchable.includes(query);
  });

  if (!filtered.length) {
    $("issuesList").innerHTML =
      '<div class="empty-state">No matching issues. This does not guarantee the code is bug-free.</div>';
    return;
  }

  $("issuesList").innerHTML = filtered.map((issue) => {
    const level = ["error", "warning", "info"].includes(issue.severity)
      ? issue.severity
      : "info";

    return `
      <article class="issue-card severity-${level}">
        <div class="history-top">
          <div class="issue-title">${escapeHtml(issue.title || "Potential issue")}</div>
          <span class="severity ${level}">${escapeHtml(level)}</span>
        </div>

        <div class="issue-meta">
          Line ${escapeHtml(issue.line ?? "—")}
          ${issue.file ? " · " + escapeHtml(issue.file) : ""}
          ${issue.rule ? " · " + escapeHtml(issue.rule) : ""}
        </div>

        <div class="issue-message">${escapeHtml(issue.message || "")}</div>

        ${issue.code
          ? `<pre class="issue-code">${escapeHtml(issue.code)}</pre>`
          : ""}

        ${issue.suggestion ? `
          <div class="issue-suggestion">
            <strong>Suggestion:</strong> ${escapeHtml(issue.suggestion)}
          </div>` : ""}
      </article>
    `;
  }).join("");
}

function renderReport(report) {
  latestReport = report;
  const issues = report.issues || [];

  if ($("summaryBox")) {
    $("summaryBox").className = "notice";
    $("summaryBox").innerHTML = `
      <div class="issue-card">
        <div class="issue-title">${escapeHtml(report.summary || "Scan complete")}</div>

        <div class="issue-meta">
          ${Number(report.lines_scanned || 0).toLocaleString()} lines ·
          ${Number(report.chunks_processed || 0)} chunks ·
          ${escapeHtml(report.mode || "static")} analysis
        </div>

        <div class="issue-message">
          ${issues.length
            ? `Found ${issues.length} potential issue(s). Review the suggestions below.`
            : "No issues detected by the available checks. This does not guarantee the code is bug-free."}
        </div>
      </div>
    `;
  }

  if ($("statLines")) {
    $("statLines").textContent =
      Number(report.lines_scanned || 0).toLocaleString();
  }

  if ($("statChunks")) {
    $("statChunks").textContent = report.chunks_processed ?? 0;
  }

  if ($("statIssues")) {
    $("statIssues").textContent = issues.length;
  }

  if ($("statMode")) {
    $("statMode").textContent =
      report.mode === "ai+static" ? "AI + Static" : "Static";
  }

  if ($("tutorOutput") && report.explanation) {
    $("tutorOutput").textContent = report.explanation;
  }

  renderIssues(issues);
}

function getCurrentAnalysis() {
  if (!latestReport) {
    return "Please inspect the supplied code and identify any errors.";
  }

  const issues = (latestReport.issues || []).map((issue) =>
    `${issue.severity || "info"}: ${issue.title || ""}. ${issue.message || ""}. Suggestion: ${issue.suggestion || ""}`
  ).join("\n");

  return `${latestReport.summary || ""}\n${issues}`;
}
