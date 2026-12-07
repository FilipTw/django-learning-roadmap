/* Wspólny silnik stron: przykłady, quizy, postęp, nawigacja i animacje.
   Tematy dokładają własne przykłady w widgets.js:  PL_WIDGETS.nazwa = (root, kit) => {...} */
(() => {
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
const fine = matchMedia("(pointer: fine)").matches;
const kit = {$, $$, esc, wait, calm};
const slug = document.body.dataset.slug || "";
const KEY = "pl:" + slug;
const load = (k) => { try { const s = JSON.parse(localStorage.getItem(k) || "null"); if (s && Array.isArray(s.read)) return {read: s.read, quiz: s.quiz || {}}; } catch (e) {} return {read: [], quiz: {}}; };
let store = load(KEY);
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };

/* ---------- wbudowane przykłady ---------- */
const BUILT = {};
BUILT.flow = (root) => {
  const lis = $$(".route li", root), lines = $$(".tl", root);
  const plan = (root.dataset.plan || "").split(",").filter(Boolean).map((p) => p.split(":").map(Number));
  let busy = false;
  $('[data-act="run"]', root).addEventListener("click", async () => {
    if (busy) return; busy = true;
    lis.forEach((l) => l.classList.remove("hl", "go"));
    lines.forEach((l) => { l.classList.add("hide"); l.classList.remove("show"); });
    let li = 0;
    for (const [st, n] of plan) {
      if (lis[st]) lis[st].classList.add("go");
      for (let k = 0; k < n && li < lines.length; k++, li++) { lines[li].classList.remove("hide"); lines[li].classList.add("show"); await wait(250); }
      await wait(320);
    }
    lines.forEach((l) => l.classList.remove("hide"));
    lis[lis.length - 1].classList.add("hl"); busy = false;
  });
};
BUILT.pick = (root) => {
  const rows = $$("tr.pick", root), q = $(".cq", root), r = $(".cr", root);
  const refs = (x) => (x.dataset.ref || "").split(" ").filter(Boolean);
  const pick = (row) => {
    const id = row.dataset.id, tok = new Set([id, ...refs(row)]);
    for (const x of rows) if (refs(x).includes(id)) { tok.add(x.dataset.id); refs(x).forEach((t) => tok.add(t)); }
    for (const x of rows) { x.classList.toggle("lit", tok.has(x.dataset.id)); x.classList.toggle("self", x === row); }
    if (q) q.textContent = row.dataset.q || "";
    if (r) r.textContent = row.dataset.r || "";
  };
  for (const row of rows) {
    row.addEventListener("click", () => pick(row));
    row.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(row); } });
  }
  if (rows[0]) pick(rows[0]);
};
BUILT.steps = (root) => {
  const data = JSON.parse(root.dataset.steps), tb = $('[data-o="rows"]', root), btns = $$(".stp", root), next = $('[data-act="next"]', root);
  let step = 0;
  const show = (i) => {
    step = i;
    btns.forEach((b, k) => { b.classList.toggle("on", k === i); b.classList.toggle("done", k < i); });
    tb.innerHTML = data.states[i].map((row) => {
      const st = row[row.length - 1];
      return `<tr class="${esc(st)}">` + row.slice(0, -1).map((c, ci) => `<td class="${data.hl.includes(ci) ? "h" : ""}">${esc(c)}</td>`).join("") + "</tr>";
    }).join("");
    next.disabled = i === data.states.length - 1;
  };
  btns.forEach((b, k) => b.addEventListener("click", () => show(k)));
  next.addEventListener("click", () => show(Math.min(step + 1, data.states.length - 1)));
  $('[data-act="reset"]', root).addEventListener("click", () => show(0));
  show(0);
};
BUILT.tree = (root) => {
  const paths = JSON.parse(root.dataset.paths || "{}");
  for (const b of $$(".ans", root)) b.addEventListener("click", () => {
    const on = paths[b.dataset.go] || [];
    for (const x of $$(".b", root)) x.classList.toggle("on", on.includes(x.dataset.path));
  });
};
BUILT.seq = (root) => {
  const strips = $$(".ord", root);
  let busy = false;
  $('[data-act="play"]', root).addEventListener("click", async () => {
    if (busy) return; busy = true;
    for (const s of strips) { s.classList.add("run"); $$("li", s).forEach((l) => l.classList.remove("win", "visit")); }
    const max = Math.max(...strips.map((s) => $$("li", s).length));
    for (let i = 0; i < max; i++) {
      for (const s of strips) {
        const li = $$("li", s)[i];
        if (!li || s.dataset.done) continue;
        li.classList.add("visit");
        if (li.textContent === s.dataset.win) { li.classList.add("win"); s.dataset.done = "1"; s.classList.remove("run"); }
      }
      await wait(650);
    }
    for (const s of strips) delete s.dataset.done;
    busy = false;
  });
};
const WIDGETS = Object.assign({}, BUILT, window.PL_WIDGETS || {});
for (const el of $$("[data-play]")) {
  const fn = WIDGETS[el.dataset.play];
  if (!fn) { console.warn("Brak przykładu:", el.dataset.play); continue; }
  try { fn(el, kit); } catch (e) { console.error(e); }
}

/* ---------- kopiowanie kodu, etykiety tabel na telefonie ---------- */
for (const btn of $$(".copy")) btn.addEventListener("click", () => {
  const code = btn.closest(".code").querySelector("code").textContent;
  const done = (t, ok) => { btn.textContent = t; btn.classList.toggle("done", ok); setTimeout(() => { btn.textContent = "Kopiuj"; btn.classList.remove("done"); }, 1600); };
  try { navigator.clipboard.writeText(code).then(() => done("Skopiowano", true), () => done("Nie udało się", false)); } catch (e) { done("Nie udało się", false); }
});
for (const t of $$("table.stack")) {
  const heads = [...t.rows[0].cells].map((c) => c.textContent.trim());
  for (const r of [...t.rows].slice(1)) [...r.cells].forEach((c, i) => { c.dataset.l = heads[i] || ""; });
}

/* ---------- liczniki w nagłówku ---------- */
if (!calm) for (const b of $$("[data-count]")) {
  const end = +b.dataset.count, t0 = performance.now() + 500;
  const tick = (t) => { const p = Math.min(1, Math.max(0, (t - t0) / 1100)); b.textContent = Math.round(end * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(tick); };
  b.textContent = "0"; requestAnimationFrame(tick);
}

/* ---------- quizy ---------- */
const VERD = {ok: ["Dobrze!", "Brawo!", "Zgadza się!"], bad: ["Nie tym razem.", "Prawie.", "Jeszcze nie."]};
const quizScore = (qz) => $$(".qz-i", qz).filter((it) => store.quiz[it.dataset.qid] === +it.dataset.ans).length;
function confetti(box) {
  if (calm || !box.animate) return;
  const cols = ["#44b78b", "#ffd166", "#ff8f6b", "#ffffff", "#9fe3ff"];
  for (let i = 0; i < 46; i++) {
    const c = document.createElement("i"); c.className = "conf"; c.style.background = cols[i % cols.length];
    box.appendChild(c);
    const a = Math.random() * Math.PI * 2, d = 140 + Math.random() * 260;
    c.animate([{transform: "translate(-50%,0) rotate(0)", opacity: 1},
      {transform: `translate(calc(-50% + ${Math.cos(a) * d}px), ${Math.sin(a) * d * .7 + 120}px) rotate(${Math.random() * 720}deg)`, opacity: 0}],
      {duration: 1200 + Math.random() * 700, easing: "cubic-bezier(.2,.7,.3,1)"}).onfinish = () => c.remove();
  }
}
function drawQuiz(qz, fresh) {
  let answered = 0;
  const items = $$(".qz-i", qz);
  for (const it of items) {
    const a = store.quiz[it.dataset.qid], right = +it.dataset.ans;
    for (const b of $$(".opt", it)) {
      const i = +b.dataset.i;
      b.classList.toggle("ok", a !== undefined && i === right);
      b.classList.toggle("bad", a !== undefined && i === a && a !== right);
      b.disabled = a !== undefined;
    }
    $(".qz-ex", it).hidden = a === undefined;
    if (a !== undefined) { answered++; $(".qz-v", it).textContent = a === right ? VERD.ok[right % 3] : VERD.bad[right % 3]; }
  }
  const sc = quizScore(qz), el = $('[data-o="score"]', qz);
  if (fresh && String(sc) !== el.textContent) { el.classList.remove("pop"); void el.offsetWidth; el.classList.add("pop"); }
  el.textContent = sc;
  $('[data-o="msg"]', qz).textContent = answered < items.length ? "Wybierz odpowiedź. Wyjaśnienie pojawi się od razu."
    : sc === items.length ? "Komplet! Możesz śmiało iść dalej." : "Przejrzyj wyjaśnienia i spróbuj jeszcze raz, kiedy zechcesz.";
  if (fresh && answered === items.length && sc === items.length) confetti($(".qz-in", qz));
}
for (const qz of $$(".quiz")) {
  qz.addEventListener("click", (e) => {
    const b = e.target.closest(".opt");
    if (b && !b.disabled) { store.quiz[b.closest(".qz-i").dataset.qid] = +b.dataset.i; save(); drawQuiz(qz, true); drawMenu(); }
    if (e.target.closest('[data-act="retry"]')) { for (const it of $$(".qz-i", qz)) delete store.quiz[it.dataset.qid]; save(); drawQuiz(qz); drawMenu(); }
  });
  drawQuiz(qz);
}

/* ---------- dok, menu, postęp czytania ---------- */
const secs = $$(".sec[data-sec]"), menu = $("#menu"), dock = $(".dock"), ring = $(".dk-r .fg");
function drawMenu() {
  if (!menu) return;
  for (const a of $$(".mp a[data-id]")) a.classList.toggle("done", store.read.includes(a.dataset.id));
  let lab = {};
  try { lab = JSON.parse(localStorage.getItem(KEY + ":lab") || "{}") || {}; } catch (e) {}
  for (const a of $$(".mp a[data-task]")) a.classList.toggle("done", !!(lab.tasks && lab.tasks[a.dataset.task] && lab.tasks[a.dataset.task].done));
  for (const b of $$("[data-qscore]")) { const qz = $("#quiz-" + b.dataset.qscore); if (qz) b.textContent = quizScore(qz) + "/" + $$(".qz-i", qz).length; }
  const set = (k, v) => { const el = $(`[data-o="${k}"]`); if (el) el.textContent = v; };
  set("mread", store.read.length); set("read", store.read.length + "/" + secs.length);
  set("mquiz", $$(".quiz").reduce((s, q) => s + quizScore(q), 0));
}
let opener = null;
const openMenu = (btn) => { opener = btn; drawMenu(); menu.hidden = false; menu.classList.remove("open"); void menu.offsetWidth; menu.classList.add("open"); document.body.style.overflow = "hidden"; $(".mn-x", menu).focus(); };
const closeMenu = () => { menu.hidden = true; document.body.style.overflow = ""; if (opener) opener.focus(); };
if (menu) {
  for (const b of $$('[data-open="menu"]')) b.addEventListener("click", () => openMenu(b));
  menu.addEventListener("click", (e) => {
    if (e.target.closest("[data-close]") || e.target.closest("a")) closeMenu();
    if (e.target.closest('[data-act="clear"]')) { store = {read: [], quiz: {}}; save(); $$(".quiz").forEach((q) => drawQuiz(q)); drawMenu(); }
  });
  addEventListener("keydown", (e) => { if (e.key === "Escape" && !menu.hidden) closeMenu(); });
}
let lastId = null, current = null;
function onScroll() {
  if (!dock) return;
  const h = document.documentElement, max = h.scrollHeight - h.clientHeight, p = max > 0 ? h.scrollTop / max : 0;
  ring.style.strokeDashoffset = String(100 - p * 100);
  $('[data-o="pct"]').textContent = Math.round(p * 100) + "%";
  dock.classList.toggle("away", h.scrollTop < innerHeight * .55);
  let cur = null;
  for (const s of secs) if (s.getBoundingClientRect().top < innerHeight * .4) cur = s;
  current = cur;
  const id = cur ? cur.dataset.sec : "";
  if (id !== lastId) {
    lastId = id;
    $('[data-o="part"]').textContent = cur ? cur.dataset.part : "Start";
    $('[data-o="chap"]').textContent = cur ? (cur.dataset.num ? cur.dataset.num + ". " : "") + cur.dataset.label : document.title;
  }
}
const dwell = {};
if (dock) setInterval(() => {
  if (document.hidden || !current || !menu.hidden) return;
  const id = current.dataset.sec;
  dwell[id] = (dwell[id] || 0) + 1;
  if (dwell[id] >= 6 && !store.read.includes(id)) { store.read.push(id); save(); drawMenu(); }
}, 1000);

document.addEventListener("pl:task", drawMenu);

/* ---------- przyklejone okładki: wysoka okładka przykleja się dołem, przyciemnia pod kartką ---------- */
const sticks = $$(".stick");
const dimCovers = () => {
  for (const c of sticks) {
    const next = c.nextElementSibling;
    if (!next) continue;
    const cr = c.getBoundingClientRect(), nt = next.getBoundingClientRect().top;
    const p = Math.max(0, Math.min(1, (cr.bottom - nt) / Math.max(1, cr.height)));
    c.style.setProperty("--dim", p.toFixed(3));
  }
};
const placeSticks = () => { for (const s of sticks) s.style.setProperty("--stick", Math.min(0, innerHeight - s.offsetHeight) + "px"); };
placeSticks();
addEventListener("resize", placeSticks);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(placeSticks);

/* ---------- przesuwane hasła reagują na prędkość przewijania ---------- */
const mqs = calm ? [] : $$(".mq").map((el) => el.getAnimations ? el.getAnimations()[0] : null).filter(Boolean);
let lastY = scrollY, vel = 0, raf = 0;
const spin = () => {
  vel *= 0.9;
  const rate = 1 + Math.max(-7, Math.min(7, vel / 6));
  for (const a of mqs) a.playbackRate = Math.abs(rate) < 0.2 ? 0.2 * Math.sign(rate || 1) : rate;
  raf = Math.abs(vel) > 0.05 ? requestAnimationFrame(spin) : 0;
  if (!raf) for (const a of mqs) a.playbackRate = 1;
};
addEventListener("scroll", () => {
  const y = scrollY; vel = vel * 0.6 + (y - lastY) * 0.4; lastY = y;
  if (mqs.length && !raf) raf = requestAnimationFrame(spin);
  onScroll();
  if (!calm) dimCovers();
}, {passive: true});
drawMenu(); onScroll();

/* ---------- światło za kursorem w nagłówku, kursor, przechylane karty ---------- */
if (fine && !calm) {
  const hero = $(".hero");
  if (hero) hero.addEventListener("pointermove", (e) => {
    const r = hero.getBoundingClientRect();
    hero.style.setProperty("--mx", (e.clientX - r.left) + "px"); hero.style.setProperty("--my", (e.clientY - r.top) + "px");
  });
  const cur = $(".cur");
  if (cur) {
    let x = -100, y = -100, tx = -100, ty = -100, on = false;
    addEventListener("pointermove", (e) => { tx = e.clientX; ty = e.clientY; if (!on) { on = true; cur.classList.add("on"); } });
    document.addEventListener("pointerleave", () => { on = false; cur.classList.remove("on"); });
    addEventListener("pointerover", (e) => cur.classList.toggle("big", !!e.target.closest("a,button,select,input,label,.pick,[role=tab]")));
    const loop = () => { x += (tx - x) * 0.22; y += (ty - y) * 0.22; cur.style.transform = `translate3d(${x}px,${y}px,0)`; requestAnimationFrame(loop); };
    loop();
  }
  for (const c of $$(".tilt")) {
    c.addEventListener("pointermove", (e) => {
      const r = c.getBoundingClientRect(), px = (e.clientX - r.left) / r.width - .5, py = (e.clientY - r.top) / r.height - .5;
      c.style.transform = `perspective(900px) rotateX(${-py * 6}deg) rotateY(${px * 7}deg) translateY(-4px)`;
    });
    c.addEventListener("pointerleave", () => { c.style.transform = ""; });
  }
}

/* ---------- słowniczek: dymek z definicją przy podkreślonych pojęciach ---------- */
const GL = (() => { try { return JSON.parse($("#gl-data")?.textContent || "{}"); } catch (e) { return {}; } })();
if (Object.keys(GL).length) {
  const pop = document.createElement("div");
  pop.className = "gpop"; pop.id = "gpop"; pop.setAttribute("role", "tooltip"); pop.hidden = true;
  document.body.append(pop);
  const ico = (n) => `<svg class="ic" aria-hidden="true"><use href="#i-${n}"/></svg>`;
  let cur = null, tShow = 0, tHide = 0, pinned = false;
  const place = () => {
    if (!cur || pop.hidden) return;
    const rs = [...cur.getClientRects()], r = rs.find((x) => x.width > 2) || cur.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) { hide(true); return; }
    const pw = pop.offsetWidth, ph = pop.offsetHeight, m = 12, cx = r.left + r.width / 2;
    const x = Math.max(m, Math.min(innerWidth - pw - m, cx - pw / 2));
    const top = r.top - ph - 14 > m;
    pop.style.left = x + "px";
    pop.style.top = (top ? r.top - ph - 12 : r.bottom + 12) + "px";
    pop.dataset.side = top ? "top" : "bottom";
    pop.style.setProperty("--ax", Math.max(20, Math.min(pw - 20, cx - x)) + "px");
  };
  const show = (a, pin) => {
    clearTimeout(tHide); clearTimeout(tShow);
    const g = GL[a.dataset.g]; if (!g) return;
    if (cur !== a) {
      cur?.classList.remove("on"); cur?.removeAttribute("aria-describedby");
      cur = a; pinned = false;
      pop.innerHTML = `<p class="gp-k">${ico("book-a")}Słowniczek</p><p class="gp-t">${g.t}</p><p class="gp-d">${g.d}</p>` +
        (g.x ? `<pre class="gp-x"><code>${g.x}</code></pre>` : "") +
        `<a class="gp-go" href="#${g.s}"><span>${esc(g.l)}</span>${ico("arrow-right")}</a>`;
      pop.hidden = false; pop.classList.remove("in"); void pop.offsetWidth; if (!calm) pop.classList.add("in");
    }
    pop.hidden = false; a.classList.add("on"); a.setAttribute("aria-describedby", "gpop");
    pinned = pinned || !!pin; place();
  };
  function hide(now) {
    clearTimeout(tShow); clearTimeout(tHide);
    const go = () => { pop.hidden = true; pinned = false; cur?.classList.remove("on"); cur?.removeAttribute("aria-describedby"); cur = null; };
    if (now) go(); else tHide = setTimeout(go, 220);
  }
  const inside = (el) => el && el.closest && el.closest(".gl, .gpop");
  document.addEventListener("pointerover", (e) => {
    if (e.pointerType === "touch") return;
    const a = e.target.closest?.(".gl");
    if (a) { clearTimeout(tHide); clearTimeout(tShow); tShow = setTimeout(() => show(a), cur && !pop.hidden ? 60 : 180); }
    else if (e.target.closest?.(".gpop")) clearTimeout(tHide);
  });
  document.addEventListener("pointerout", (e) => {
    if (e.pointerType === "touch" || pinned) return;
    if (inside(e.target) && !inside(e.relatedTarget)) { clearTimeout(tShow); hide(); }
  });
  document.addEventListener("focusin", (e) => { const a = e.target.closest?.(".gl"); if (a) show(a); });
  document.addEventListener("focusout", (e) => { if (e.target.closest?.(".gl") && !pop.contains(e.relatedTarget) && !pinned) hide(); });
  document.addEventListener("click", (e) => {
    const a = e.target.closest(".gl");
    if (a) { e.preventDefault(); if (cur === a && pinned) hide(true); else show(a, true); return; }
    if (e.target.closest(".gp-go")) { hide(true); return; }
    if (!pop.contains(e.target)) hide(true);
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !pop.hidden) { const a = cur; hide(true); a?.focus({preventScroll: true}); } });
  addEventListener("scroll", () => { if (!pop.hidden) requestAnimationFrame(place); }, {passive: true});
  addEventListener("resize", () => { if (!pop.hidden) place(); });
}

/* ---------- światło pod kursorem na kartach ---------- */
if (fine && !calm) for (const c of $$(".tg li, .gs li")) {
  c.addEventListener("pointermove", (e) => { const r = c.getBoundingClientRect(); c.style.setProperty("--mx", (e.clientX - r.left) + "px"); c.style.setProperty("--my", (e.clientY - r.top) + "px"); });
}

/* ---------- strona główna: postęp w tematach ---------- */
for (const p of $$(".tc-p[data-slug]")) {
  const s = load("pl:" + p.dataset.slug), n = +p.dataset.nsec, nq = +p.dataset.nq;
  if (!s.read.length && !Object.keys(s.quiz).length) continue;
  const pct = Math.round(100 * Math.min(1, s.read.length / Math.max(1, n)));
  requestAnimationFrame(() => { $("i", p).style.width = pct + "%"; });
  $("small", p).textContent = `Przeczytane ${pct}%, odpowiedzi w quizach: ${Object.keys(s.quiz).length}/${nq}`;
}
})();
