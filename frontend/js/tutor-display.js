// Shows the AI Tutor explanation (Bengali / English / both).

// ==========================================
// BILINGUAL EXPLANATION DISPLAY
// ==========================================

function splitBilingualExplanation(text) {
  const content = String(text || "");

  const bnMarker = /\*{0,2}\s*BENGALI EXPLANATION\s*:\s*\*{0,2}/i;
  const enMarker = /\*{0,2}\s*ENGLISH EXPLANATION\s*:\s*\*{0,2}/i;

  const bnMatch = bnMarker.exec(content);
  const enMatch = enMarker.exec(content);

  if (!bnMatch || !enMatch) {
    return { bn: content, en: content };
  }

  const bnStart = bnMatch.index + bnMatch[0].length;
  const enStart = enMatch.index + enMatch[0].length;

  if (bnMatch.index < enMatch.index) {
    return {
      bn: content.slice(bnStart, enMatch.index).trim(),
      en: content.slice(enStart).trim()
    };
  }

  return {
    en: content.slice(enStart, bnMatch.index).trim(),
    bn: content.slice(bnStart).trim()
  };
}

function renderAIExplanation() {
  const output = $("tutorOutput");
  if (!output) return;

  const explanation = splitBilingualExplanation(latestAIExplanation);
  const selectedLanguage = $("explanationLanguage")?.value || "both";

  if (selectedLanguage === "bn") {
    output.textContent = explanation.bn;
  } else if (selectedLanguage === "en") {
    output.textContent = explanation.en;
  } else {
    output.textContent = latestAIExplanation || "No explanation was returned.";
  }
}
