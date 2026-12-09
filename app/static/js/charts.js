function safeParseJson(raw, fallback) {
  try {
    return raw ? JSON.parse(raw) : fallback;
  } catch (err) {
    return fallback;
  }
}

/* Chart.js Visualizations — Warm Terracotta, Pine, Ochre, Plum (Zero Blue) */

document.addEventListener("DOMContentLoaded", () => {
  const skillChartCanvas = document.getElementById("skillPerformanceChart");
  const bandChartCanvas = document.getElementById("scoreDistributionChart");
  if (typeof Chart === "undefined") return;

  Chart.defaults.font.family = "'Plus Jakarta Sans', system-ui, sans-serif";
  Chart.defaults.color = "#44403C";

  if (skillChartCanvas) {
    const labels = safeParseJson(skillChartCanvas.getAttribute("data-labels"), []);
    const scores = JSON.parse(skillChartCanvas.getAttribute("data-scores") || "[]");
    new Chart(skillChartCanvas, {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label: "Average Score (%)",
            data: scores,
            backgroundColor: ["#1B4D3E", "#C2593F", "#B45309", "#6B3F5E", "#2F6B57"],
            borderRadius: 6,
            barThickness: 28,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { beginAtZero: true, max: 100, grid: { color: "#EFEAE1" } },
          x: { grid: { display: false } },
        },
        plugins: { legend: { display: false } },
      },
    });
  }

  if (bandChartCanvas) {
    const labels = JSON.parse(bandChartCanvas.getAttribute("data-labels") || "[]");
    const counts = JSON.parse(bandChartCanvas.getAttribute("data-counts") || "[]");
    new Chart(bandChartCanvas, {
      type: "doughnut",
      data: {
        labels,
        datasets: [
          {
            data: counts,
            backgroundColor: ["#1B4D3E", "#C2593F", "#B45309", "#A8A29E"],
            borderColor: "#FAF8F5",
            borderWidth: 3,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "bottom" },
        },
      },
    });
  }
});
