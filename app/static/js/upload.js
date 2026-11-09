(function () {
  var form = document.getElementById("upload-form");
  var fileInput = document.getElementById("file-input");
  var dropzone = document.getElementById("dropzone");
  var dzTitle = document.getElementById("dz-title");
  var fileError = document.getElementById("file-error");
  var submitBtn = document.getElementById("submit-btn");
  var taskSelect = document.getElementById("task_id");
  var taskHint = document.getElementById("task-hint");
  var defaultTitle = dzTitle.textContent;
  var MAX_BYTES = 1024 * 1024;

  function showError(message) {
    fileError.textContent = message;
    fileError.hidden = false;
  }

  function reset() {
    fileInput.value = "";
    dzTitle.textContent = defaultTitle;
    dropzone.classList.remove("has-file");
    submitBtn.disabled = true;
  }

  function validate() {
    var file = fileInput.files && fileInput.files[0];
    fileError.hidden = true;
    if (!file) { reset(); return; }

    if (!/\.py$/i.test(file.name)) {
      reset();
      showError("Only .py files are accepted.");
      return;
    }
    if (file.size > MAX_BYTES) {
      reset();
      showError("That file is too large. The limit is 1 MB.");
      return;
    }
    dzTitle.textContent = file.name + " (" + Math.max(1, Math.round(file.size / 1024)) + " KB)";
    dropzone.classList.add("has-file");
    submitBtn.disabled = false;
  }

  function updateTaskHint() {
    var option = taskSelect.options[taskSelect.selectedIndex];
    taskHint.textContent = option && option.dataset.hint ? option.dataset.hint : "";
  }

  fileInput.addEventListener("change", validate);
  taskSelect.addEventListener("change", updateTaskHint);
  updateTaskHint();

  ["dragenter", "dragover"].forEach(function (name) {
    dropzone.addEventListener(name, function (e) {
      e.preventDefault();
      dropzone.classList.add("is-dragging");
    });
  });
  ["dragleave", "drop"].forEach(function (name) {
    dropzone.addEventListener(name, function (e) {
      e.preventDefault();
      dropzone.classList.remove("is-dragging");
    });
  });
  dropzone.addEventListener("drop", function (e) {
    if (e.dataTransfer && e.dataTransfer.files.length) {
      fileInput.files = e.dataTransfer.files;
      validate();
    }
  });

  form.addEventListener("submit", function () {
    submitBtn.textContent = "Checking...";
    submitBtn.disabled = true;
  });
})();
