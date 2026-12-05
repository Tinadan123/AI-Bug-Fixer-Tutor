// Connects buttons and inputs to their functions.

function setupEvents() {

/* History buttons */
if ($("historyList")) {
  $("historyList").addEventListener("click", async (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button) return;

    const { action, id } = button.dataset;
    const items = getHistory();
    const record = items.find((item) => item.id === id);
    if (!record) return;

    if (action === "details") {
      const details = $(`detail-${id}`);
      if (!details) return;

      details.hidden = !details.hidden;
      button.textContent = details.hidden ? "View details" : "Hide details";
    }

    if (action === "load") {
      $("codeInput").value = record.originalCode || "";
      $("language").value = record.language || "python";
      updateCounts();

      $("workspace").scrollIntoView({
        behavior: "smooth",
        block: "start"
      });

      toast("Code loaded into editor.");
    }

    if (action === "copy") {
      await copyText(
        `${languageName(record.language)}\n${record.analysis}\n\n` +
        `Original code:\n${record.originalCode}\n\n` +
        `Fixed code:\n${record.correctedCode || "(none)"}\n\n` +
        `Explanation:\n${record.explanation || "(none)"}`
      );
    }

    if (action === "copy-original") {
      await copyText(record.originalCode || "");
    }

    if (action === "copy-fixed") {
      await copyText(record.correctedCode || "");
    }

    if (action === "delete" && confirm("Delete this history record?")) {
      saveHistory(items.filter((item) => item.id !== id));
      renderHistory();
      toast("Record deleted.");
    }
  });
}
// Change explanation language without another API call
if ($("explanationLanguage")) {
  $("explanationLanguage").addEventListener("change", () => {
    renderAIExplanation();
  });
}
/* Editor controls */
if ($("codeInput")) {
  $("codeInput").addEventListener("input", updateCounts);
}

if ($("analyzeBtn")) {
  $("analyzeBtn").addEventListener("click", analyzeCode);
}

if ($("fixBtn")) {
  $("fixBtn").addEventListener("click", fixCode);
}

if ($("aiFixBtn")) {
  $("aiFixBtn").addEventListener("click", aiFixCode);
}

if ($("aiExplainBtn")) {
  $("aiExplainBtn").addEventListener("click", aiExplainCode);
}

if ($("issueSearch")) {
  $("issueSearch").addEventListener("input", () => {
    renderIssues(latestReport?.issues || []);
  });
}

if ($("severityFilter")) {
  $("severityFilter").addEventListener("change", () => {
    renderIssues(latestReport?.issues || []);
  });
}

if ($("historySearch")) {
  $("historySearch").addEventListener("input", renderHistory);
}

if ($("historyLanguage")) {
  $("historyLanguage").addEventListener("change", renderHistory);
}

if ($("clearCodeBtn")) {
  $("clearCodeBtn").addEventListener("click", () => {
    if ($("codeInput").value && !confirm("Clear the editor?")) return;

    $("codeInput").value = "";
    updateCounts();
  });
}

if ($("loadSampleBtn")) {
  $("loadSampleBtn").addEventListener("click", () => {
    $("language").value = "python";

    $("codeInput").value =
      'def add_numbers(a, b):\n' +
      '    result = a + b\n' +
      '    print(result)\n' +
      '    return result\n\n' +
      'print(add_numbers(3, "4"))\n';

    updateCounts();
    toast("Sample code loaded.");
  });
}

/* Upload code file */
if ($("fileInput")) {
  $("fileInput").addEventListener("change", async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (file.size > MAX_INPUT_CHARS) {
      toast("File is over 2 MB. Please split it before opening.");
      event.target.value = "";
      return;
    }

    try {
      $("codeInput").value = await file.text();
      const extension = file.name.split(".").pop().toLowerCase();

      const map = {
        py: "python",
        js: "javascript",
        java: "java",
        c: "c",
        cpp: "cpp",
        h: "c",
        html: "html",
        css: "css",
        ts: "javascript",
        jsx: "javascript",
        tsx: "javascript"
      };

      if (map[extension]) $("language").value = map[extension];

      updateCounts();
      toast(`${file.name} loaded.`);
    } catch {
      toast("Could not read this file.");
    }

    event.target.value = "";
  });
}

/* Download and copy buttons */
if ($("downloadOriginalBtn")) {
  $("downloadOriginalBtn").addEventListener("click", () => {
    downloadText("original-code.txt", $("codeInput").value);
  });
}

if ($("copyReportBtn")) {
  $("copyReportBtn").addEventListener("click", () => {
    copyText(reportText());
  });
}

if ($("downloadReportBtn")) {
  $("downloadReportBtn").addEventListener("click", () => {
    downloadText("bug-report.txt", reportText());
  });
}

if ($("copyFixedBtn")) {
  $("copyFixedBtn").addEventListener("click", () => {
    copyText($("fixedOutput").value);
  });
}

if ($("downloadFixedBtn")) {
  $("downloadFixedBtn").addEventListener("click", () => {
    downloadText("fixed-code.txt", $("fixedOutput").value);
  });
}

if ($("useFixedBtn")) {
  $("useFixedBtn").addEventListener("click", () => {
    const fixed = $("fixedOutput").value;

    if (!fixed) {
      toast("No fixed code available yet.");
      return;
    }

    if (!confirm("Replace editor code with the proposed fix? Keep a backup first.")) {
      return;
    }

    $("codeInput").value = fixed;
    updateCounts();

    $("workspace").scrollIntoView({
      behavior: "smooth",
      block: "start"
    });

    toast("Proposed code loaded into editor.");
  });
}

if ($("compareBtn")) {
  $("compareBtn").addEventListener("click", () => {
    const output = $("compareOutput");
    if (!output) return;

    output.hidden = !output.hidden;

    if (!output.hidden) {
      output.innerHTML = `
        <div>
          <h3>Original code</h3>
          <pre>${escapeHtml($("codeInput").value)}</pre>
        </div>

        <div>
          <h3>Proposed fixed code</h3>
          <pre>${escapeHtml($("fixedOutput").value)}</pre>
        </div>
      `;
    }
  });
}

if ($("copyTutorBtn")) {
  $("copyTutorBtn").addEventListener("click", () => {
    copyText($("tutorOutput").textContent);
  });
}

/* Export or clear history */
if ($("copyAllHistoryBtn")) {
  $("copyAllHistoryBtn").addEventListener("click", () => {
    const text = historyAsText();

    copyText(text || "No history available.");
  });
}

if ($("exportHistoryBtn")) {
  $("exportHistoryBtn").addEventListener("click", () => {
    const text = historyAsText();

    downloadText("bug-fixer-history.txt", text);
  });
}

if ($("clearHistoryBtn")) {
  $("clearHistoryBtn").addEventListener("click", () => {
    if (!confirm("Delete all saved history from this browser?")) return;

    localStorage.removeItem(HISTORY_KEY);
    renderHistory();
    toast("History cleared.");
  });
}

/* Navigation */
document.querySelectorAll(
  ".dashboard-nav a, .dashboard-shortcuts a"
).forEach((link) => {
  link.addEventListener("click", (event) => {
    const href = link.getAttribute("href");

    if (!href || !href.startsWith("#")) return;

    const target = document.querySelector(href);
    if (!target) return;

    event.preventDefault();
    history.replaceState(null, "", href);

    target.hidden = false;
    target.scrollIntoView({
      behavior: "smooth",
      block: "start"
    });
  });
});

}
