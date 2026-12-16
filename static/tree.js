(() => {
  const byId = (id) => document.getElementById(id);
  const selects = [...document.querySelectorAll("#tree select")];
  const result = byId("dtResult"), error = byId("dtErr");

  function clear() {
    result.hidden = true;
    error.textContent = "";
    document.querySelectorAll(".t-all li").forEach((li) => li.classList.remove("used"));
  }

  async function predict() {
    clear();
    const data = Object.fromEntries(selects.map((s) => [s.dataset.key, s.value]));
    if (Object.values(data).some((v) => !v)) {
      error.textContent = "Select all four attributes.";
      return;
    }
    try {
      const r = await fetch("/api/predict", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data),
      });
      const d = await r.json();
      if (!r.ok) { error.textContent = d.error || "An error occurred."; return; }

      byId("dtWord").textContent = d.prediction;
      byId("dtId").textContent = d.rule_id;
      byId("dtRule").textContent = d.rule;
      byId("dtNote").textContent = d.note || "";
      byId("dtPath").replaceChildren(...d.path.map((p) => {
        const s = document.createElement("span");
        s.textContent = `${p.attr}: ${p.value}`;
        return s;
      }));
      result.dataset.p = d.prediction;
      result.hidden = false;
      result.scrollIntoView({behavior:"smooth",block:"nearest"});
      document.querySelector(`.t-all li[data-id="${d.rule_id}"]`)?.classList.add("used");
    } catch (e) {
      error.textContent = "Server unavailable. Check that the application is running.";
    }
  }

  byId("predict").addEventListener("click", predict);
  selects.forEach((s) => s.addEventListener("change", clear));
})();
