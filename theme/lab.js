/* Laboratorium: prawdziwy Python 3.14 + Django 6.1 w przeglądarce (Pyodide).
   Ładuje się dopiero przy pierwszym użyciu. Kod Pythona (lab.py) wstawia build.py w miejsce __LAB_PY__. */
(() => {
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const LAB_PY = "__LAB_PY__";
const PYO = ["https://cdn.jsdelivr.net/pyodide/v314.0.8/full/", "https://cdn.jsdelivr.net/npm/pyodide@314.0.8/"];
const ASSETS = document.body.dataset.assets ?? "../assets/";
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
const KEY = "pl:" + (document.body.dataset.slug || "") + ":lab";
let store = {};
try { store = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };
store.tasks = store.tasks || {};

/* ---------- ładowanie Pythona i Django ---------- */
let boot = null;
const listeners = new Set();
const status = (txt, p, state) => listeners.forEach((f) => f(txt, p, state));
function start() {
  if (boot) return boot;
  boot = (async () => {
    status("Pobieram Pythona 3.14 (ok. 13 MB, tylko za pierwszym razem)…", 0.08, "load");
    let mod = null, base = null;
    for (const u of PYO) { try { mod = await import(u + "pyodide.mjs"); base = u; break; } catch (e) { console.warn("Pyodide:", u, e); } }
    if (!mod) throw new Error("Nie udało się pobrać Pythona (Pyodide). Sprawdź połączenie z internetem.");
    const py = await mod.loadPyodide({indexURL: base});
    status("Pobieram Django…", 0.62, "load");
    const res = await fetch(ASSETS + "django-lab.json");
    if (!res.ok) throw new Error("Brak pliku django-lab.json (" + res.status + ").");
    const total = +res.headers.get("content-length") || 0, reader = res.body.getReader(), chunks = [];
    let got = 0;
    for (;;) {
      const {done, value} = await reader.read();
      if (done) break;
      chunks.push(value); got += value.length;
      status(`Pobieram Django… ${(got / 1e6).toFixed(1)} MB`, 0.62 + (total ? 0.2 * got / total : 0.1), "load");
    }
    const raw = new Uint8Array(got); let off = 0;
    for (const c of chunks) { raw.set(c, off); off += c.length; }
    const b64 = JSON.parse(new TextDecoder().decode(raw)).zip, bin = atob(b64), buf = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
    const site = py.runPython("import sys; [p for p in sys.path if p.endswith('site-packages')][0]");
    py.unpackArchive(buf, "zip", {extractDir: site});
    status("Uruchamiam Django…", 0.9, "load");
    py.runPython(LAB_PY);
    const info = JSON.parse(py.globals.get("READY"));
    const fn = (n) => { const f = py.globals.get(n); return (...a) => JSON.parse(f(...a)); };
    const api = {info, apply: fn("apply"), run: fn("run"), block: fn("run_block"), check: fn("check")};
    status(`Python ${info.python} i Django ${info.django} działają w twojej przeglądarce`, 1, "ready");
    return api;
  })();
  boot.catch((e) => { status(e.message || String(e), 0, "error"); boot = null; });
  return boot;
}

/* ---------- edytor z kolorowaniem Pythona ---------- */
const KW = "False|None|True|and|as|assert|async|await|break|class|continue|def|del|elif|else|except|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield";
const PYRE = new RegExp(`(#[^\\n]*)|("""[\\s\\S]*?(?:"""|$)|'''[\\s\\S]*?(?:'''|$)|[rbfuRBFU]{0,2}"(?:\\\\.|[^"\\\\\\n])*"?|[rbfuRBFU]{0,2}'(?:\\\\.|[^'\\\\\\n])*'?)|\\b(${KW})\\b|\\b(\\d+(?:\\.\\d+)?)\\b|(@[\\w.]+)|\\b(self|super|print|len|str|int|range|dict|list|set|models)\\b|\\b([A-Z]\\w*)\\b`, "g");
const CLS = ["", "c", "s", "k", "m", "d", "b", "n"];
function hl(src) {
  let out = "", last = 0, m;
  PYRE.lastIndex = 0;
  while ((m = PYRE.exec(src))) {
    if (m[0] === "") { PYRE.lastIndex++; continue; }
    out += esc(src.slice(last, m.index));
    const g = m.slice(1).findIndex((x) => x !== undefined) + 1;
    out += `<span class="t${CLS[g]}">${esc(m[0])}</span>`;
    last = m.index + m[0].length;
  }
  return out + esc(src.slice(last));
}
function editor(host, code, onRun, onChange) {
  host.innerHTML = '<div class="ed"><div class="ed-g" aria-hidden="true"></div><div class="ed-w"><pre class="ed-hl" aria-hidden="true"><code></code></pre>'
    + '<textarea class="ed-ta" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" aria-label="Edytor kodu: models.py"></textarea></div></div>';
  const ta = $(".ed-ta", host), pre = $(".ed-hl code", host), gut = $(".ed-g", host);
  const sync = () => {
    pre.innerHTML = hl(ta.value) + "\n";
    const n = ta.value.split("\n").length;
    gut.innerHTML = Array.from({length: n}, (_, i) => `<span>${i + 1}</span>`).join("");
  };
  const put = (txt, s, e) => { ta.setRangeText(txt, s, e, "end"); sync(); onChange && onChange(ta.value); };
  ta.addEventListener("input", () => { sync(); onChange && onChange(ta.value); });
  ta.addEventListener("keydown", (e) => {
    const s = ta.selectionStart, en = ta.selectionEnd, v = ta.value;
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") { e.preventDefault(); onRun && onRun(); return; }
    if (e.key === "Tab" && !e.ctrlKey && !e.altKey) {
      const ls = v.lastIndexOf("\n", s - 1) + 1;
      if (e.shiftKey) { e.preventDefault(); const cut = v.slice(ls).match(/^ {1,4}/); if (cut) { ta.setRangeText("", ls, ls + cut[0].length, "end"); sync(); onChange && onChange(ta.value); } return; }
      if (s === en) { e.preventDefault(); put("    ", s, en); }
      return;
    }
    if (e.key === "Enter" && !e.shiftKey) {
      const ls = v.lastIndexOf("\n", s - 1) + 1, line = v.slice(ls, s), ind = line.match(/^\s*/)[0];
      e.preventDefault(); put("\n" + ind + (/:\s*$/.test(line) ? "    " : ""), s, en);
    }
  });
  const api = {get: () => ta.value, set: (c) => { ta.value = c; sync(); }, focus: () => ta.focus(), el: ta};
  api.set(code);
  return api;
}

/* ---------- konsola (szuflada) ---------- */
const lab = $("#lab");
const DEFAULT = `from django.db import models


class Person(models.Model):
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
`;
let ed = null, outEl, input, prompt, sug, applied = false, hist = [], hi = 0;
function line(cls, html) {
  const d = document.createElement("div"); d.className = "lo " + cls; d.innerHTML = html; outEl.appendChild(d);
  outEl.scrollTop = outEl.scrollHeight; return d;
}
function showResult(cmd, r) {
  if (cmd !== null) line("in", `<span class="pr">${r && r.cont ? "..." : "&gt;&gt;&gt;"}</span> ${hl(cmd)}`);
  if (!r) return;
  if (r.out) line(r.error ? "err" : "out", esc(r.out.replace(/\n$/, "")));
  if (r.sql && r.sql.length) {
    const d = line("sql", `<details><summary>SQL wysłany do bazy (${r.sql.length})</summary>${r.sql.map((q) => `<code>${esc(q)}</code>`).join("")}</details>`);
    if (!calm) d.animate([{opacity: 0, transform: "translateY(6px)"}, {opacity: 1, transform: "none"}], {duration: 300});
  }
}
function setSug(models) {
  const items = [];
  for (const m of models) {
    if (m.kind === "proxy") items.push(`${m.name}.objects.all()`);
    if (m.create) items.push(m.create);
    items.push(`${m.name}.objects.all()`, `tabela(${m.name})`, `pola(${m.name})`, `sql(${m.name})`);
  }
  sug.innerHTML = [...new Set(items)].slice(0, 8).map((c) => `<button type="button" class="sgc">${esc(c)}</button>`).join("");
}
async function applyModels(code) {
  const api = await start();
  const r = api.apply(code);
  applied = r.ok;
  if (r.stdout) line("out", esc(r.stdout));
  if (!r.ok) line("err", `${icon("circle-x")} ${esc(r.error)}`);
  else line("ok", `${icon("circle-check")} Zastosowano models.py. Nowa, pusta baza: ${r.models.filter((m) => m.kind !== "proxy").map((m) => `<code>${esc(m.table)}</code>`).join(", ") || "brak tabel"}${r.models.some((m) => m.kind === "proxy") ? " (proxy bez własnej tabeli)" : ""}`);
  for (const c of r.checks) line(c.level === "błąd" ? "err" : "warn", `${icon("triangle-alert")} <b>${esc(c.id)}</b> ${c.where ? esc(c.where) + ": " : ""}${esc(c.msg)}${c.hint ? `<br><small>Podpowiedź Django: ${esc(c.hint)}</small>` : ""}`);
  setSug(r.models);
  prompt.textContent = ">>>";
  return r;
}
async function runLine(cmd) {
  const api = await start();
  if (!applied) await applyModels(ed.get());
  const cont = prompt.textContent === "...";
  const r = api.run(cmd);
  showResult(cmd, Object.assign({cont}, r));
  prompt.textContent = r.more ? "..." : ">>>";
}
function icon(n) { return `<svg class="ic" aria-hidden="true"><use href="#i-${n}"/></svg>`; }
function openLab(focusInput) {
  lab.hidden = false; lab.classList.remove("open"); void lab.offsetWidth; lab.classList.add("open");
  document.body.classList.add("lab-on");
  start();
  if (focusInput) setTimeout(() => input.focus(), 50);
}
function closeLab() { lab.hidden = true; document.body.classList.remove("lab-on"); }
if (lab) {
  outEl = $(".lab-out", lab); input = $(".lab-in input", lab); prompt = $(".lab-in .pr", lab); sug = $(".lab-sug", lab);
  ed = editor($(".lab-ed", lab), store.console || DEFAULT, () => applyModels(ed.get()), (v) => { store.console = v; applied = false; save(); });
  const bar = $(".lab-bar", lab), st = $(".lab-st", lab);
  listeners.add((txt, p, state) => {
    st.textContent = txt; lab.dataset.state = state;
    bar.style.transform = `scaleX(${p})`;
  });
  for (const b of $$('[data-open="lab"]')) b.addEventListener("click", () => openLab(true));
  $('[data-act="lab-close"]', lab).addEventListener("click", closeLab);
  $('[data-act="lab-apply"]', lab).addEventListener("click", () => applyModels(ed.get()));
  $('[data-act="lab-clear"]', lab).addEventListener("click", () => { outEl.innerHTML = ""; });
  $('[data-act="lab-reset"]', lab).addEventListener("click", () => { ed.set(DEFAULT); store.console = DEFAULT; save(); applyModels(DEFAULT); });
  $(".lab-in", lab).addEventListener("submit", (e) => {
    e.preventDefault();
    const v = input.value; if (!v.trim() && prompt.textContent !== "...") return;
    hist.push(v); hi = hist.length; input.value = "";
    runLine(v).catch(() => {});
  });
  input.addEventListener("keydown", (e) => {
    if (e.key === "ArrowUp" && hi > 0) { e.preventDefault(); input.value = hist[--hi]; }
    if (e.key === "ArrowDown") { e.preventDefault(); hi = Math.min(hist.length, hi + 1); input.value = hist[hi] || ""; }
  });
  sug.addEventListener("click", (e) => { const b = e.target.closest(".sgc"); if (b) runLine(b.textContent).catch(() => {}); });
  addEventListener("keydown", (e) => { if (e.key === "Escape" && !lab.hidden && !document.querySelector(".menu:not([hidden])")) closeLab(); });
  line("info", `${icon("terminal")} To prawdziwa konsola Django. Kliknij <b>Zastosuj</b>, a potem wpisz polecenie albo wybierz podpowiedź. Pod każdym wynikiem zobaczysz SQL, który Django wysłało do bazy (SQLite w pamięci przeglądarki).`);
}

/* ---------- przyciski przy blokach kodu ---------- */
const blocks = $$(".code[data-run]");
for (const b of blocks) {
  const btn = document.createElement("button");
  btn.type = "button"; btn.className = "runb";
  btn.innerHTML = `${icon("play")}<span>${b.dataset.run === "models" ? "Wypróbuj" : "Uruchom"}</span>`;
  $(".bar", b).insertBefore(btn, $(".copy", b));
  btn.addEventListener("click", async () => {
    openLab(false);
    try {
      if (b.dataset.run === "models") {
        ed.set($("code", b).textContent); store.console = ed.get(); save();
        await applyModels(ed.get());
        input.focus();
      } else {
        const idx = blocks.indexOf(b);
        const src = blocks.slice(0, idx).reverse().find((x) => x.dataset.run === "models");
        if (src) { ed.set($("code", src).textContent); store.console = ed.get(); save(); }
        await applyModels(ed.get());
        const api = await start();
        for (const r of api.block($("code", b).textContent)) showResult(r.in, r);
      }
    } catch (e) {}
  });
}

/* ---------- zadania ---------- */
function confetti(box) {
  if (calm || !box.animate) return;
  const cols = ["#44b78b", "#ffd166", "#ff8f6b", "#ffffff", "#9fe3ff"];
  for (let i = 0; i < 50; i++) {
    const c = document.createElement("i"); c.className = "conf"; c.style.background = cols[i % cols.length]; box.appendChild(c);
    const a = Math.random() * Math.PI * 2, d = 160 + Math.random() * 280;
    c.animate([{transform: "translate(-50%,0) rotate(0)", opacity: 1}, {transform: `translate(calc(-50% + ${Math.cos(a) * d}px), ${Math.sin(a) * d * .7 + 120}px) rotate(${Math.random() * 720}deg)`, opacity: 0}],
      {duration: 1300 + Math.random() * 700, easing: "cubic-bezier(.2,.7,.3,1)"}).onfinish = () => c.remove();
  }
}
for (const tk of $$(".task[data-task]")) {
  const T = JSON.parse(tk.dataset.task), id = tk.id, st = store.tasks[id] || {};
  const out = $(".tk-out", tk), items = $$(".tk-c li", tk), badge = $(".tk-badge", tk), runBtn = $('[data-act="check"]', tk);
  let busy = false;
  const ted = editor($(".tk-ed", tk), st.code || T.starter, () => check(), (v) => { (store.tasks[id] = store.tasks[id] || {}).code = v; save(); });
  const mark = (done) => { tk.classList.toggle("done", !!done); badge.hidden = !done; };
  mark(st.done);
  async function check() {
    if (busy) return; busy = true;
    runBtn.disabled = true; runBtn.querySelector("span").textContent = "Sprawdzam…";
    items.forEach((li) => { li.className = "run"; $(".why", li).textContent = ""; });
    try {
      const api = await start();
      const r = api.check(ted.get(), T.setup, T.checks);
      out.innerHTML = "";
      if (r.error) out.insertAdjacentHTML("beforeend", `<p class="err">${icon("circle-x")} ${esc(r.error)}</p>`);
      for (const c of r.checks) out.insertAdjacentHTML("beforeend", `<p class="${c.level === "błąd" ? "err" : "warn"}">${icon("triangle-alert")} <b>${esc(c.id)}</b> ${esc(c.msg)}</p>`);
      for (let i = 0; i < items.length; i++) {
        const it = r.items[i] || {ok: false, why: ""};
        await new Promise((res) => setTimeout(res, calm ? 0 : 120));
        items[i].className = it.ok ? "ok" : "bad";
        $(".why", items[i]).textContent = it.ok ? "" : it.why;
      }
      const passed = r.items.length && r.items.every((x) => x.ok);
      if (passed) {
        out.insertAdjacentHTML("afterbegin", `<p class="ok">${icon("trophy")} Zaliczone! Wszystkie warunki spełnione. Możesz otworzyć kod w konsoli i dalej eksperymentować.</p>`);
        if (!(store.tasks[id] || {}).done) confetti(tk);
        (store.tasks[id] = store.tasks[id] || {}).done = true; save(); mark(true);
        document.dispatchEvent(new CustomEvent("pl:task"));
      } else if (!r.error) {
        out.insertAdjacentHTML("afterbegin", `<p class="info">${icon("list-checks")} ${r.items.filter((x) => x.ok).length} z ${r.items.length} warunków spełnione. Popraw kod i sprawdź jeszcze raz.</p>`);
      }
    } catch (e) {
      out.innerHTML = `<p class="err">${icon("circle-x")} ${esc(e.message || e)}</p>`;
      items.forEach((li) => { li.className = ""; });
    }
    runBtn.disabled = false; runBtn.querySelector("span").textContent = "Sprawdź"; busy = false;
  }
  runBtn.addEventListener("click", check);
  $('[data-act="hint"]', tk).addEventListener("click", (e) => { const h = $(".tk-hint", tk); h.hidden = !h.hidden; e.currentTarget.setAttribute("aria-expanded", String(!h.hidden)); });
  $('[data-act="solution"]', tk).addEventListener("click", () => { ted.set(T.solution); (store.tasks[id] = store.tasks[id] || {}).code = T.solution; save(); });
  $('[data-act="reset"]', tk).addEventListener("click", () => { ted.set(T.starter); (store.tasks[id] = store.tasks[id] || {}).code = T.starter; save(); out.innerHTML = ""; items.forEach((li) => { li.className = ""; }); });
  $('[data-act="to-lab"]', tk).addEventListener("click", async () => { openLab(false); ed.set(ted.get()); store.console = ted.get(); save(); try { await applyModels(ed.get()); input.focus(); } catch (e) {} });
  tk.addEventListener("focusin", () => start(), {once: true});
}
window.PL_LAB = {open: openLab, start, doneTasks: () => Object.keys(store.tasks).filter((k) => store.tasks[k].done)};
})();
