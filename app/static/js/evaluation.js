/* Evaluator Rubric Real-Time Score Summation & Tier Preview */

document.addEventListener("DOMContentLoaded", () => {
  const scoreInputs = document.querySelectorAll(".rubric-score-input");
  const totalEl = document.getElementById("rubricTotalScore");
  const pctEl = document.getElementById("rubricPercentage");
  const tierEl = document.getElementById("rubricTierLabel");
  if (!scoreInputs.length || !totalEl) return;

  const recalculate = () => {
    let awarded = 0;
    let maxTotal = 0;
    scoreInputs.forEach((inp) => {
      const maxVal = parseFloat(inp.getAttribute("data-max") || "20");
      let val = parseFloat(inp.value || "0");
      if (Number.isNaN(val)) val = 0;
      val = Math.max(0, Math.min(val, maxVal));
      awarded += val;
      maxTotal += maxVal;
    });

    const pct = maxTotal > 0 ? Math.round((awarded / maxTotal) * 1000) / 10 : 0;
    totalEl.textContent = `${awarded.toFixed(1)} / ${maxTotal.toFixed(0)}`;
    if (pctEl) pctEl.textContent = `${pct.toFixed(1)}%`;
    if (tierEl) {
      let tier = "Foundational";
      if (pct >= 90) tier = "Expert";
      else if (pct >= 80) tier = "Proficient";
      else if (pct >= 70) tier = "Practitioner";
      tierEl.textContent = tier;
    }
  };

  scoreInputs.forEach((inp) => inp.addEventListener("input", recalculate));
  recalculate();
});


/* Clamp numeric rubric inputs cleanly on blur */
document.addEventListener("blur", (event) => {
  const target = event.target;
  if (!target || !target.classList || !target.classList.contains("rubric-score-input")) return;
  const maxVal = parseFloat(target.getAttribute("max") || "100");
  const val = parseFloat(target.value || "0");
  if (Number.isNaN(val) || val < 0) target.value = "0";
  else if (!Number.isNaN(maxVal) && val > maxVal) target.value = String(maxVal);
}, true);
