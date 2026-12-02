/* Local text assembly only. No requests, analytics, storage or AI generation. */
(function (root) {
  "use strict";
  const sections = ["inputs", "procedure", "output", "checks"];
  function validate(values, messages) {
    const name = values.name.trim();
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(name) || name.length > 64) return {field: "name", message: messages.invalidName};
    if (!values.description.trim() || Array.from(values.description.trim()).length > 1024) return {field: "description", message: messages.invalidDescription};
    const missing = sections.find(key => !values[key].trim());
    return missing ? {field: missing, message: messages.required} : null;
  }
  function assemble(values, headings) {
    return ["---", "name: " + values.name.trim(), "description: " + JSON.stringify(values.description.trim()), "---", "", "# " + values.name.trim(), "",
      ...sections.map(key => "## " + headings[key] + "\n\n" + values[key].trim() + "\n")].join("\n");
  }
  if (typeof module !== "undefined" && module.exports) module.exports = {validate, assemble};
  if (!root.document) return;
  const document = root.document;
  const configNode = document.getElementById("skill-config");
  if (!configNode) return;
  const config = JSON.parse(configNode.textContent);
  const form = document.getElementById("skill-form");
  const preview = document.querySelector("#skill-preview code");
  const validation = document.getElementById("skill-validation");
  const status = document.getElementById("skill-status");
  const copy = document.getElementById("copy-skill");
  const download = document.getElementById("download-skill");
  const reset = document.getElementById("reset-skill");
  const converter = document.getElementById("copy-converter");
  const fields = Object.keys(config.defaults);
  const values = () => Object.fromEntries(fields.map(key => [key, form.elements.namedItem(key).value]));
  const update = () => {
    const current = values();
    const error = validate(current, config);
    fields.forEach(key => form.elements.namedItem(key).setAttribute("aria-invalid", String(Boolean(error && error.field === key))));
    preview.textContent = assemble(current, config.headings);
    validation.textContent = error ? error.message : config.valid;
    validation.dataset.valid = String(!error);
    copy.disabled = download.disabled = Boolean(error);
    status.textContent = "";
  };
  async function copyText(text, target, success) {
    try {
      if (!root.navigator.clipboard) throw new Error("clipboard unavailable");
      await root.navigator.clipboard.writeText(text);
      target.textContent = success;
    } catch (_) {
      target.textContent = config.copyFailed;
    }
  }
  form.addEventListener("submit", event => event.preventDefault());
  form.addEventListener("input", update);
  copy.addEventListener("click", () => copyText(assemble(values(), config.headings), status, config.copied));
  download.addEventListener("click", () => {
    const current = values();
    if (validate(current, config)) return;
    const url = URL.createObjectURL(new Blob([assemble(current, config.headings)], {type: "text/markdown;charset=utf-8"}));
    const link = document.createElement("a");
    link.href = url;
    link.download = "SKILL.md";
    document.body.append(link);
    link.click();
    link.remove();
    root.setTimeout(() => URL.revokeObjectURL(url), 1000);
    status.textContent = config.downloaded;
  });
  reset.addEventListener("click", () => {
    fields.forEach(key => { form.elements.namedItem(key).value = config.defaults[key]; });
    update();
    status.textContent = config.resetDone;
  });
  converter.addEventListener("click", () => copyText(document.querySelector("#conversion-prompt code").textContent, document.getElementById("converter-status"), config.converterCopied));
  document.getElementById("skill-fields").disabled = false;
  reset.disabled = converter.disabled = false;
  update();
})(typeof window !== "undefined" ? window : globalThis);
