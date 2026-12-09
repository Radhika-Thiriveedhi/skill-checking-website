/* Global SkillProof UI Interactions */

document.addEventListener("DOMContentLoaded", () => {
  // Mobile sidebar toggle
  const sidebarToggle = document.getElementById("sidebarToggleBtn");
  const sidebar = document.getElementById("spSidebar");
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
  }

  // Auto-dismiss non-error flash banners after 5s
  document.querySelectorAll(".alert-dismissible[data-auto-dismiss='true']").forEach((el) => {
    setTimeout(() => {
      const closeBtn = el.querySelector(".btn-close");
      if (closeBtn) closeBtn.click();
    }, 5000);
  });

  // Confirm destructive actions
  document.querySelectorAll("[data-confirm]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      const msg = btn.getAttribute("data-confirm") || "Are you sure?";
      if (!window.confirm(msg)) {
        e.preventDefault();
      }
    });
  });
});
