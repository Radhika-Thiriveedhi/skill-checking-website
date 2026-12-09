/* Practical Project Submission Drag-and-Drop & File Feedback */

document.addEventListener("DOMContentLoaded", () => {
  const dropzone = document.getElementById("submissionDropzone");
  const fileInput = document.getElementById("project_file");
  const preview = document.getElementById("selectedFilePreview");
  if (!dropzone || !fileInput) return;

  const renderFiles = () => {
    if (!preview) return;
    preview.innerHTML = "";
    Array.from(fileInput.files || []).forEach((f) => {
      const chip = document.createElement("span");
      chip.className = "sp-file-chip me-2 mt-2";
      chip.innerHTML = `<i class="bi bi-file-earmark-code"></i> ${f.name} (${Math.max(1, Math.round(f.size / 1024))} KB)`;
      preview.appendChild(chip);
    });
  };

  fileInput.addEventListener("change", renderFiles);

  ["dragenter", "dragover"].forEach((evt) => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.add("dragover");
    });
  });

  ["dragleave", "drop"].forEach((evt) => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
    });
  });

  dropzone.addEventListener("drop", (e) => {
    if (e.dataTransfer?.files?.length) {
      fileInput.files = e.dataTransfer.files;
      renderFiles();
    }
  });
});
