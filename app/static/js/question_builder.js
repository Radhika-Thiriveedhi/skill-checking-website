/* Dynamic MCQ vs Descriptive Question Builder Toggle */

document.addEventListener("DOMContentLoaded", () => {
  const typeSelect = document.getElementById("question_type");
  const mcqPanel = document.getElementById("mcqOptionsPanel");
  const descPanel = document.getElementById("descriptiveHintsPanel");
  if (!typeSelect || !mcqPanel || !descPanel) return;

  const syncPanels = () => {
    const isMcq = typeSelect.value === "mcq";
    mcqPanel.style.display = isMcq ? "block" : "none";
    descPanel.style.display = isMcq ? "none" : "block";
  };

  typeSelect.addEventListener("change", syncPanels);
  syncPanels();
});
