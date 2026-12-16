const $ = (id) => document.getElementById(id);
const inp = $("inp"), err = $("err"), steps = $("steps"), verdict = $("verdict");

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
function setBody(i, node) {
  const body = steps.children[i].querySelector(".body");
  body.replaceChildren(node);
}
function tokens(list, only) {
  const wrap = el("div", "out");
  list.forEach((t) => {
    if (only && !only.includes(t.kind)) return;
    wrap.appendChild(el("span", "tok " + t.kind, t.word));
  });
  return wrap;
}

function render(d) {
  // vonis
  verdict.hidden = false;
  verdict.dataset.s = d.sentiment;
  verdict.classList.remove("pop"); void verdict.offsetWidth; verdict.classList.add("pop");
  $("vWord").textContent = d.sentiment;
  const key = $("vKey");
  key.replaceChildren(document.createTextNode("Keywords: "));
  if (d.keywords.length) {
    d.keywords.forEach((k, i) => {
      key.appendChild(el("b", "", k));
      if (i < d.keywords.length - 1) key.appendChild(document.createTextNode(" · "));
    });
  } else key.appendChild(document.createTextNode("-"));
  $("cPos").textContent = d.pos;
  $("cNeg").textContent = d.neg;
  const total = d.pos + d.neg;
  const pct = total === 0 ? 50 : 50 + 42 * ((d.pos - d.neg) / total);
  $("mark").style.left = "50%";
  requestAnimationFrame(() => requestAnimationFrame(() => ($("mark").style.left = pct + "%")));

  const notes = $("notes");
  notes.replaceChildren(...d.notes.map((n) => el("li", "", n)));

  // langkah 1-2
  setBody(0, el("div", "out", d.original));
  setBody(1, el("div", "out mono", d.clean));

  // langkah 3: semua token, stopword dicoret
  const s3 = el("div");
  s3.appendChild(tokens(d.tokens));
  const left = d.keywords.length;
  s3.appendChild(el("p", "desc", `${d.tokens.length - left} stopword dibuang, sisa ${left} kata (keywords).`));
  setBody(2, s3);

  // langkah 4: hanya yang cocok lexicon
  const s4 = el("div");
  const hits = d.tokens.filter((t) => t.kind === "pos" || t.kind === "neg");
  if (hits.length) s4.appendChild(tokens(d.tokens, ["pos", "neg"]));
  else s4.appendChild(el("div", "out", "Tidak ada kata yang cocok."));
  const lg = el("div", "legend");
  lg.append(el("span", "", "Biru = positif"), el("span", "", "Merah = negatif"));
  s4.appendChild(lg);
  setBody(3, s4);

  // langkah 5: rumus
  const f = el("div", "out formula");
  const p = el("span", "p", `positif = ${d.pos}`);
  const n = el("span", "n", `negatif = ${d.neg}`);
  const cmp = d.pos > d.neg ? " > " : d.neg > d.pos ? " < " : " = ";
  f.append(p, document.createTextNode(cmp), n, document.createTextNode("  →  " + d.sentiment));
  setBody(4, f);

  // animasi berurutan
  steps.classList.remove("done"); void steps.offsetWidth;
  [...steps.children].forEach((li, i) => li.style.setProperty("--d", i));
  steps.classList.add("done");
  verdict.scrollIntoView({ behavior: "smooth", block: "start" });
}

async function run() {
  err.textContent = "";
  const text = inp.value.trim();
  if (!text) { err.textContent = "Ketik alasanmu dulu, lalu tekan Analisis."; inp.focus(); return; }
  try {
    const r = await fetch("/api/analyze", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text }),
    });
    const d = await r.json();
    if (!r.ok) { err.textContent = d.error || "Terjadi kesalahan."; return; }
    render(d);
  } catch (e) {
    err.textContent = "Server tidak merespons. Pastikan python app.py masih berjalan.";
  }
}

$("go").addEventListener("click", run);
inp.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); run(); } });
document.querySelectorAll(".chip").forEach((c) =>
  c.addEventListener("click", () => { inp.value = c.dataset.t; run(); }));
inp.focus();
