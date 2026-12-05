// Main button actions: Find Bugs, Generate Fix, AI Fix, AI Explain.


// Returns true when the editor has usable code, otherwise shows a message.
function isCodeValid(code) {
  if (!code.trim()) {
    toast("Paste some code first.");
    return false;
  }

  if (code.length > MAX_INPUT_CHARS) {
    toast("Input is over 2 MB. Please split it into smaller sections.");
    return false;
  }

  return true;
}

/* Find Bugs */
async function analyzeCode() {
  const code = $("codeInput").value;

  if (!isCodeValid(code)) return;

  activeAbort = new AbortController();
  setBusy(true, "analyzeBtn");

  setProgress(5, "Preparing scan...", "Counting lines and preparing code chunks.");

  try {
    setProgress(20, "Scanning code...", "Checking syntax and common bug patterns.");

    const report = await requestEndpoint("/analyze", {
      code,
      language: $("language").value
    });

    setProgress(100, "Scan complete", "Review the findings below.");

    renderReport(report);
    saveRecord(makeRecord(report));

    showResultsBelow("bugReport");
    toast("Bug scan completed.");
  } catch (error) {
    if ($("summaryBox")) {
      $("summaryBox").className = "empty-state";
      $("summaryBox").textContent =
        `Could not analyze code: ${error.message}. Make sure the backend is running at ${API_URL}.`;
    }

    setProgress(100, "Scan failed", error.message);
    showResultsBelow("bugReport");
    toast("Analysis failed. Check the backend terminal.");
  } finally {
    setBusy(false);
    activeAbort = null;
  }
}

/* Existing automatic fix */
async function fixCode() {
  const code = $("codeInput").value;

  if (!isCodeValid(code)) return;

  activeAbort = new AbortController();
  setBusy(true, "fixBtn");

  setProgress(8, "Preparing fix...", "Analyzing code and preparing a fix proposal.");

  try {
    const result = await requestEndpoint("/fix", {
      code,
      language: $("language").value
    });

    latestFixedCode = result.fixed_code || code;

    if ($("fixedOutput")) {
      $("fixedOutput").value = latestFixedCode;
    }

    if ($("tutorOutput")) {
      $("tutorOutput").textContent =
        result.explanation || "Review the proposed changes before using them.";
    }

    setProgress(
      100,
      "Fix proposal ready",
      result.applied_fixes?.length
        ? `${result.applied_fixes.length} automatic fix(es) proposed. Review them carefully.`
        : "No safe automatic fix was applied. Check the bug report suggestions."
    );

    if (result.report) {
      renderReport(result.report);
      saveRecord(makeRecord(result.report, latestFixedCode, result.explanation || ""));
    } else {
      saveRecord(makeRecord({
        summary: "Fix proposal generated",
        issues: [],
        explanation: result.explanation || "",
        mode: "static"
      }, latestFixedCode));
    }

    showResultsBelow("fixedCode");

    toast(result.applied_fixes?.length
      ? "Fix proposal generated. Review it before use."
      : "No automatic fix found; result may match the original code.");
  } catch (error) {
    setProgress(100, "Fix failed", error.message);
    showResultsBelow("fixedCode");
    toast("Fix failed. Check the backend and try again.");
  } finally {
    setBusy(false);
    activeAbort = null;
  }
}

/* NEW: Groq AI Fix */
async function aiFixCode() {
  const code = $("codeInput").value;
  const language = $("language").value;

  if (!isCodeValid(code)) return;

  activeAbort = new AbortController();
  setBusy(true, "aiFixBtn");

  setProgress(
    10,
    "AI is checking your code...",
    "Sending code to Groq AI for correction."
  );

  try {
    const result = await requestEndpoint("/ai-fix", {
      code,
      analysis: getCurrentAnalysis(),
      language
    });

    if (!result.fixed_code) {
      throw new Error("AI did not return corrected code.");
    }

    latestFixedCode = result.fixed_code;
    latestAIExplanation = result.explanation || "";

    if ($("fixedOutput")) {
      $("fixedOutput").value = latestFixedCode;
    }

    if (result.report) {
      renderReport(result.report);
    }

    // Restore the selected AI explanation after rendering the report.
    renderAIExplanation();

    setProgress(
      100,
      "AI fix completed",
      "Groq AI generated a correction. Review and test it before using."
    );

    const report = result.report || {
      summary: "Groq AI code correction",
      issues: [],
      explanation: latestAIExplanation,
      mode: "AI"
    };

    saveRecord(makeRecord(report, latestFixedCode, latestAIExplanation));

    showResultsBelow("fixedCode");
    toast("Groq AI generated corrected code.");
  } catch (error) {
    setProgress(100, "AI fix failed", error.message);
    showResultsBelow("fixedCode");
    toast(`AI Fix failed: ${error.message}`);
  } finally {
    setBusy(false);
    activeAbort = null;
  }
}

/* NEW: Groq AI Bengali Explanation */
async function aiExplainCode() {
  const code = $("codeInput").value;
  const language = $("language").value;

  if (!isCodeValid(code)) return;

  const fixedCode =
    $("fixedOutput")?.value || latestFixedCode || code;

  activeAbort = new AbortController();
  setBusy(true, "aiExplainBtn");

  setProgress(
    10,
    "AI Tutor is preparing...",
    "Groq AI is generating a Bengali explanation."
  );

  try {
    const result = await requestEndpoint("/ai-explain", {
      original_code: code,
      fixed_code: fixedCode,
      analysis: getCurrentAnalysis(),
      language,
      fixes: latestReport?.issues || []
    });

    if (!result.explanation) {
      throw new Error("AI did not return an explanation.");
    }

    latestAIExplanation = result.explanation;
    renderAIExplanation();

    setProgress(
      100,
      "Explanation ready",
      "Groq AI generated your code explanation."
    );

    const report = {
      summary: "Groq AI explanation generated",
      issues: latestReport?.issues || [],
      explanation: latestAIExplanation,
      mode: "AI"
    };

    saveRecord(makeRecord(report, fixedCode, latestAIExplanation));

    showResultsBelow("aiTutor");
    toast("Bengali AI explanation generated.");
  } catch (error) {
    setProgress(100, "Explanation failed", error.message);
    showResultsBelow("aiTutor");
    toast(`AI Explain failed: ${error.message}`);
  } finally {
    setBusy(false);
    activeAbort = null;
  }
}
