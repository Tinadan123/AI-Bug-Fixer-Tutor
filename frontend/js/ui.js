// Screen updates: line counter, busy buttons, progress bar, scroll to results.

function updateCounts() {
  const input = $("codeInput");
  if (!input) return;

  const code = input.value;
  const lines = code ? code.split(/\r\n|\r|\n/).length : 0;

  if ($("lineCount")) {
    $("lineCount").textContent = `${lines.toLocaleString()} lines`;
  }

  if ($("charCount")) {
    $("charCount").textContent = `${code.length.toLocaleString()} characters`;
  }
}

function setBusy(busy, activeButton = "") {
  [
    "analyzeBtn",
    "fixBtn",
    "aiFixBtn",
    "aiExplainBtn",
    "loadSampleBtn",
    "fileInput"
  ].forEach((id) => {
    const el = $(id);
    if (el) el.disabled = busy;
  });

  const labels = {
    analyzeBtn: "Find Bugs",
    fixBtn: "Generate Fix",
    aiFixBtn: "AI Fix Code",
    aiExplainBtn: "AI Explain"
  };

  const loadingLabels = {
    analyzeBtn: "Scanning...",
    fixBtn: "Working...",
    aiFixBtn: "AI Fixing...",
    aiExplainBtn: "Explaining..."
  };

  Object.keys(labels).forEach((id) => {
    const el = $(id);
    if (el) {
      el.textContent =
        busy && activeButton === id
          ? loadingLabels[id]
          : labels[id];
    }
  });
}

function setProgress(percent, title, message) {
  if ($("progressPanel")) $("progressPanel").hidden = false;
  if ($("progressTitle")) $("progressTitle").textContent = title;
  if ($("progressPercent")) $("progressPercent").textContent = `${percent}%`;

  if ($("progressBar")) {
    $("progressBar").style.width = `${percent}%`;
    $("progressBar").setAttribute("aria-valuenow", String(percent));
  }

  if ($("progressMessage")) $("progressMessage").textContent = message;
}

function showResultsBelow(sectionId) {
  const section = $(sectionId);
  if (!section) {
    console.warn(`Section not found: ${sectionId}`);
    return;
  }

  section.hidden = false;

  requestAnimationFrame(() => {
    section.scrollIntoView({
      behavior: "smooth",
      block: "start"
    });
  });
}
