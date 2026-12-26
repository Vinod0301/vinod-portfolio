document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("textarea.portfolio-list-editor").forEach((source) => {
    let rows;
    try { rows = JSON.parse(source.value || "[]"); if (!Array.isArray(rows)) return; }
    catch { return; } // Preserve invalid input for manual correction.
    const columns = (source.dataset.columns || "").split(",").filter(Boolean);
    const wrapper = document.createElement("div");
    wrapper.className = "list-editor";
    const fieldLabel = document.querySelector('label[for="' + source.id + '"]')?.textContent || "Entry";
    wrapper.setAttribute("aria-label", fieldLabel);
    wrapper.setAttribute("role", "group");
    source.after(wrapper);
    source.hidden = true;
    source.style.display = "none";
    function save() { source.value = JSON.stringify(rows); }
    function button(label, text, click) {
      const el = document.createElement("button");
      el.type = "button"; el.textContent = text; el.setAttribute("aria-label", label);
      el.addEventListener("click", click);
      return el;
    }
    function render(focusIndex = null) {
      wrapper.replaceChildren();
      rows.forEach((row, index) => {
        const entry = document.createElement("div"); entry.className = "list-entry";
        const fields = document.createElement("div"); fields.className = "list-entry-fields";
        const actions = document.createElement("div"); actions.className = "list-entry-actions";
        (columns.length ? columns : [""]).forEach((column, colIndex) => {
          const input = document.createElement("textarea");
          input.rows = column === "text" || source.id === "id_about" ? 3 : 1;
          input.value = column ? (row?.[column] ?? "") : (typeof row === "string" ? row : "");
          input.id = source.id + "_row_" + index + "_" + colIndex;
          input.setAttribute("aria-label", fieldLabel + " " + (index+1) + (column ? " " + column : ""));
          if (column) {
            const label = document.createElement("label"); label.htmlFor = input.id;
            label.textContent = column[0].toUpperCase()+column.slice(1); fields.append(label);
          }
          input.addEventListener("input", () => {
            if (column) {
              if (!rows[index] || typeof rows[index] !== "object") rows[index] = {};
              rows[index][column] = input.value;
            } else rows[index] = input.value;
            save();
          });
          fields.append(input);
        });
        const up = button("Move entry up", "↑", () => { [rows[index-1], rows[index]] = [rows[index], rows[index-1]]; save(); render(index-1); });
        up.disabled = index === 0;
        const down = button("Move entry down", "↓", () => { [rows[index+1], rows[index]] = [rows[index], rows[index+1]]; save(); render(index+1); });
        down.disabled = index === rows.length-1;
        const remove = button("Remove entry", "×", () => { rows.splice(index,1); save(); render(); });
        actions.append(up, down, remove); entry.append(fields, actions); wrapper.append(entry);
      });
      const add = button("Add entry", "+ Add entry", () => {
        rows.push(columns.length ? Object.fromEntries(columns.map(c=>[c,""])) : "");
        save(); render(rows.length-1);
      });
      add.className = "list-add"; wrapper.append(add);
      if (focusIndex !== null) wrapper.querySelectorAll(".list-entry")[focusIndex]?.querySelector("textarea")?.focus();
    }
    source.form?.addEventListener("submit", save);
    render();
  });
});
