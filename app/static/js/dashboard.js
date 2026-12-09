/* Dashboard quick table filtering & greeting helpers */

document.addEventListener("DOMContentLoaded", () => {
  const filterInput = document.querySelector("[data-table-filter]");
  if (!filterInput) return;

  const targetSelector = filterInput.getAttribute("data-table-filter");
  const rows = document.querySelectorAll(`${targetSelector} tbody tr`);

  filterInput.addEventListener("input", () => {
    const query = filterInput.value.trim().toLowerCase();
    rows.forEach((row) => {
      const text = row.textContent.toLowerCase();
      row.style.display = text.includes(query) ? "" : "none";
    });
  });
});

document.addEventListener("DOMContentLoaded", () => {
  const alerts = document.querySelectorAll(".alert[data-auto-dismiss='true']");
  alerts.forEach((el) => {
    window.setTimeout(() => {
      el.classList.remove("show");
    }, 5500);
  });
});
