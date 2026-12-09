/* Assessment Countdown Timer with Auto-Submit Guard */

document.addEventListener("DOMContentLoaded", () => {
  const timerEl = document.getElementById("assessmentTimer");
  if (!timerEl) return;

  let secondsLeft = Math.max(0, parseInt(timerEl.getAttribute("data-seconds-remaining") || "0", 10) || 0);
  const form = document.getElementById("assessmentAttemptForm");

  const renderClock = () => {
    const mins = Math.floor(secondsLeft / 60);
    const secs = secondsLeft % 60;
    timerEl.textContent = `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
    if (secondsLeft <= 120) {
      timerEl.classList.add("urgent");
    }
  };

  renderClock();
  const intervalId = setInterval(() => {
    if (secondsLeft <= 0) {
      clearInterval(intervalId);
      if (form) {
        const navInput = document.createElement("input");
        navInput.type = "hidden";
        navInput.name = "nav_action";
        navInput.value = "finish";
        form.appendChild(navInput);
        form.submit();
      }
      return;
    }
    secondsLeft -= 1;
    renderClock();
  }, 1000);
});
