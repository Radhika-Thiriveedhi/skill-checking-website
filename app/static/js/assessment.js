/* Live Assessment Engine: option selection highlight and background auto-save */

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("assessmentAttemptForm");
  if (!form) return;

  const saveUrl = form.getAttribute("data-autosave-url");
  const statusEl = document.getElementById("autoSaveStatus");
  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
  const csrfToken = csrfMeta ? csrfMeta.getAttribute("content") : "";

  const highlightSelectedOption = () => {
    form.querySelectorAll(".sp-option-card").forEach((card) => {
      const radio = card.querySelector("input[type='radio']");
      card.classList.toggle("selected", Boolean(radio && radio.checked));
    });
  };

  const triggerAutoSave = async () => {
    if (!saveUrl) return;
    const questionId = form.querySelector("input[name='question_id']")?.value;
    const selectedOpt = form.querySelector("input[name='selected_option_id']:checked")?.value || null;
    const answerText = form.querySelector("textarea[name='answer_text']")?.value || "";

    if (statusEl) statusEl.textContent = "Saving...";
    try {
      const resp = await fetch(saveUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify({
          question_id: questionId,
          selected_option_id: selectedOpt,
          answer_text: answerText,
        }),
      });
      if (resp.ok && statusEl) {
        statusEl.textContent = "Saved just now";
      }
    } catch {
      if (statusEl) statusEl.textContent = "Will save on next step";
    }
  };

  form.querySelectorAll("input[name='selected_option_id']").forEach((radio) => {
    radio.addEventListener("change", () => {
      highlightSelectedOption();
      triggerAutoSave();
    });
  });

  const textArea = form.querySelector("textarea[name='answer_text']");
  if (textArea) {
    let debounceTimer;
    textArea.addEventListener("input", () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(triggerAutoSave, 900);
    });
  }

  highlightSelectedOption();
});
