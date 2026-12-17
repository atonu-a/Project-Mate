/* ---------- Image upload field ---------- */
(function () {
  const TYPES = ["image/png", "image/jpeg", "image/webp"];
  const MB = 1024 * 1024;

  function refs(root) {
    return {
      input: root.querySelector("[data-upload-input]"),
      drop: root.querySelector("[data-upload-drop]"),
      preview: root.querySelector("[data-upload-preview]"),
      img: root.querySelector("[data-upload-img]"),
      placeholder: root.querySelector("[data-upload-placeholder]"),
      meta: root.querySelector("[data-upload-meta]"),
      name: root.querySelector("[data-upload-name]"),
      error: root.querySelector("[data-upload-error]"),
    };
  }

  function showPreview(root, src, label) {
    const r = refs(root);
    r.img.src = src;
    r.preview.hidden = false;
    r.placeholder.hidden = true;
    r.meta.hidden = false;
    r.name.textContent = label;
  }

  function reset(root) {
    const r = refs(root);
    const current = root.dataset.current;
    if (r.img.dataset.objectUrl) URL.revokeObjectURL(r.img.src);
    r.input.value = "";
    r.error.hidden = true;
    root.classList.remove("has-error");

    if (current) {
      showPreview(root, current, "Current image");
      r.meta.querySelector("[data-upload-remove]").hidden = true;
    } else {
      r.preview.hidden = true;
      r.placeholder.hidden = false;
      r.meta.hidden = true;
      r.img.removeAttribute("src");
    }
  }

  function fail(root, message) {
    const r = refs(root);
    r.error.textContent = message;
    r.error.hidden = false;
    root.classList.add("has-error");
    r.input.value = "";
  }

  function handleFile(root, file) {
    const r = refs(root);
    const maxBytes = Number(root.dataset.maxMb || 5) * MB;

    if (!TYPES.includes(file.type))
      return fail(root, "Please choose a PNG, JPG or WebP image.");
    if (file.size > maxBytes)
      return fail(
        root,
        `This image is larger than ${root.dataset.maxMb || 5} MB.`,
      );

    r.error.hidden = true;
    root.classList.remove("has-error");
    if (r.img.dataset.objectUrl) URL.revokeObjectURL(r.img.src);

    const url = URL.createObjectURL(file);
    r.img.dataset.objectUrl = "1";
    showPreview(root, url, file.name);
    r.meta.querySelector("[data-upload-remove]").hidden = false;
  }


  document.addEventListener("change", (e) => {
    if (!e.target.matches("[data-upload-input]")) return;
    const root = e.target.closest("[data-upload]");
    if (e.target.files[0]) handleFile(root, e.target.files[0]);
  });

  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-upload-remove]");
    if (!btn) return;
    e.preventDefault();
    reset(btn.closest("[data-upload]"));
  });


  document.addEventListener("dragover", (e) => {
    const drop = e.target.closest("[data-upload-drop]");
    if (!drop) return;
    e.preventDefault();
    drop.classList.add("is-dragover");
  });

  document.addEventListener("dragleave", (e) => {
    const drop = e.target.closest("[data-upload-drop]");
    if (drop) drop.classList.remove("is-dragover");
  });

  document.addEventListener("drop", (e) => {
    const drop = e.target.closest("[data-upload-drop]");
    if (!drop) return;
    e.preventDefault();
    drop.classList.remove("is-dragover");
    const file = e.dataTransfer.files[0];
    if (!file) return;
    const root = drop.closest("[data-upload]");
    refs(root).input.files = e.dataTransfer.files;
    handleFile(root, file);
  });


  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-upload][data-current]").forEach((root) => {
      showPreview(root, root.dataset.current, "Current image");
      refs(root).meta.querySelector("[data-upload-remove]").hidden = true;
    });
  });
})();
