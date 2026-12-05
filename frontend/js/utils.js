// Small helper functions: escape HTML, toast message, copy, download, language names.

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  })[char]);
}

function toast(message) {
  const el = $("toast");
  if (!el) return;

  el.textContent = message;
  el.classList.add("show");

  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => el.classList.remove("show"), 2800);
}

function languageName(language) {
  return ({
    python: "Python",
    javascript: "JavaScript",
    java: "Java",
    c: "C",
    cpp: "C++",
    html: "HTML",
    css: "CSS",
    unknown: "Other"
  })[language] || language || "Unknown";
}

async function copyText(text) {
  const value = String(text ?? "");

  try {
    await navigator.clipboard.writeText(value);
    toast("Copied to clipboard.");
  } catch {
    const area = document.createElement("textarea");
    area.value = value;
    area.style.position = "fixed";
    area.style.opacity = "0";

    document.body.appendChild(area);
    area.select();

    const success = document.execCommand("copy");
    area.remove();

    toast(success ? "Copied to clipboard." : "Copy failed. Please copy manually.");
  }
}

function downloadText(filename, text) {
  const blob = new Blob([text ?? ""], {
    type: "text/plain;charset=utf-8"
  });

  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = filename;

  document.body.appendChild(link);
  link.click();
  link.remove();

  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
