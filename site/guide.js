"use strict";

const legacy = document.querySelector("#legacy-anchors");
function followOldLink() {
  if (legacy && legacy.dataset.ids.split(",").includes(location.hash.slice(1))) {
    location.replace("directory.html" + location.hash);
  }
}
followOldLink();
window.addEventListener("hashchange", followOldLink);

document.querySelectorAll("[data-filter-controls]").forEach(group => { group.hidden = false; });

function enableFilter(inputId, selector, statusId, extraControls, noun) {
  const input = document.getElementById(inputId);
  if (!input) return;
  const rows = Array.from(document.querySelectorAll(selector));
  const status = document.getElementById(statusId);
  const controls = extraControls.map(id => document.getElementById(id));

  function update() {
    const terms = input.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    let visible = 0;
    for (const row of rows) {
      const matchesText = terms.every(term => row.dataset.search.toLowerCase().includes(term));
      const matchesFilters = controls.every(control => !control.value || row.dataset[control.id] === control.value);
      row.hidden = !(matchesText && matchesFilters);
      if (!row.hidden) visible++;
    }
    status.textContent = visible ? visible + " of " + rows.length + " " + noun : "No matches. Try a broader search or clear your filters.";
  }

  input.addEventListener("input", update);
  controls.forEach(control => control.addEventListener("change", update));
  update();
}
enableFilter("kit-search", ".kit-card", "kit-count", [], "workflows");
enableFilter("resource-search", ".resource", "resource-count", ["kind", "category"], "entries");

for (const button of document.querySelectorAll(".copy")) {
  button.hidden = false;
  button.addEventListener("click", async () => {
    const pre = button.closest(".snippet").querySelector("pre");
    const status = document.getElementById("copy-status");
    try {
      await navigator.clipboard.writeText(pre.textContent);
      button.textContent = "Copied";
      status.textContent = "Copied to clipboard.";
    } catch {
      const range = document.createRange();
      range.selectNodeContents(pre);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      pre.focus();
      button.textContent = "Text selected";
      status.textContent = "Text selected. Use your device’s Copy command.";
    }
    window.setTimeout(() => { button.textContent = "Copy"; }, 2000);
  });
}
