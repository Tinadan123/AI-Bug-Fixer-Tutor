// Shared helpers and values that change while the app runs.

const $ = (id) => document.getElementById(id);

let latestReport = null;
let latestFixedCode = "";
let latestAIExplanation = "";
let activeAbort = null;
