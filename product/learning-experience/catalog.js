/* Complete static catalogue: no requests, tracking, accounts or persistence. */
(function (root) {
  "use strict";
  const normalise = value => String(value || "").toLocaleLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").trim();
  function matches(item, filters) {
    const words = normalise(filters.query).split(/\s+/).filter(Boolean);
    return ["topic", "level", "format"].every(key => !filters[key] || filters[key] === "all" || item[key] === filters[key]) &&
      words.every(word => normalise(item.text).includes(word));
  }
  if (typeof module !== "undefined" && module.exports) module.exports = {normalise, matches};
  if (!root.document) return;
  const catalog = root.document.querySelector('[data-ma-unified-catalog="v1"]');
  if (!catalog) return;
  const cards = [...catalog.querySelectorAll("[data-ma-resource-id]")];
  const query = catalog.querySelector("#ma-course-search");
  const selects = Object.fromEntries(["topic", "level", "format"].map(key => [key, catalog.querySelector('[data-ma-select="' + key + '"]')]));
  const count = catalog.querySelector("[data-ma-count]");
  const empty = catalog.querySelector("[data-ma-empty]");
  const reset = catalog.querySelector("[data-ma-clear]");
  function update() {
    const filters = {query: query.value, ...Object.fromEntries(Object.entries(selects).map(([key, node]) => [key, node.value]))};
    let total = 0;
    cards.forEach(card => {
      const visible = matches({text: card.dataset.maSearch, topic: card.dataset.maCategory, level: card.dataset.maLevel, format: card.dataset.maFormat}, filters);
      card.hidden = !visible;
      if (visible) total++;
    });
    count.textContent = String(total);
    empty.hidden = total !== 0;
  }
  query.addEventListener("input", update);
  Object.values(selects).forEach(select => select.addEventListener("change", update));
  reset.addEventListener("click", () => {
    query.value = "";
    Object.values(selects).forEach(select => { select.value = "all"; });
    update();
    query.focus();
  });
  catalog.querySelector("fieldset").disabled = false;
  update();
})(typeof window !== "undefined" ? window : globalThis);
