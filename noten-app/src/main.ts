import "./style.css";
import { registerSW } from "virtual:pwa-register";
import {
  BarController, BarElement, CategoryScale, Chart, Legend, LineController, LineElement, LinearScale, PointElement, Tooltip,
} from "chart.js";
import { Vault, WrongPinError, validateImport } from "./lib/vault";
import { defaultState, uid } from "./lib/defaults";
import {
  entryValue, formatGrade, overallAverage, subjectResult, worstGradeNeeded, type SubjectResult,
} from "./lib/grades";
import { checksFor, type Check } from "./lib/rules";
import type { AppState, Category, Entry, Kind, Subject, Tendency } from "./lib/types";

Chart.register(BarController, BarElement, CategoryScale, LinearScale, LineController, LineElement, PointElement, Tooltip, Legend);
Chart.defaults.color = "#8b98ad";
Chart.defaults.borderColor = "#243044";
Chart.defaults.font.family = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif";

registerSW({ immediate: true });

// ------------------------------------------------------------------ Zustand
const vault = new Vault();
let state: AppState = defaultState();
let locked = false;
let charts: Chart[] = [];
let sheet: SheetState | null = null;
let lastSubjectId = "";
let hiddenAt = 0;
const appEl = document.getElementById("app") as HTMLElement;

let saveTimer: number | undefined;
function persist(): void {
  window.clearTimeout(saveTimer);
  saveTimer = window.setTimeout(() => void vault.save(state), 150);
}
function commit(): void {
  persist();
  render();
}

// ------------------------------------------------------------------ Helfer
const esc = (s: string): string =>
  s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c] as string);
const fmt = (n: number | null, d = 2): string => (n === null ? "–" : n.toFixed(d).replace(".", ","));
const gcls = (n: number | null): string => (n === null ? "" : `g${Math.min(6, Math.max(1, Math.round(n)))}`);
const hue = (s: string): number => { let h = 0; for (const c of s) h = (h * 31 + c.charCodeAt(0)) % 360; return h; };
const color = (s: string): string => `hsl(${hue(s)} 70% 60%)`;
const gradeColor = (avg: number): string => `hsl(${Math.round(150 - ((Math.min(6, Math.max(1, avg)) - 1) / 5) * 150)} 70% 55%)`;
const today = (): string => new Date().toISOString().slice(0, 10);
const dateDE = (iso: string): string => new Date(iso + "T12:00:00").toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit", year: "2-digit" });
const kindLabel: Record<Kind, string> = { D: "Deutsch", M: "Mathematik", FS: "Fremdsprache", NW: "Naturwiss. (zählt in Gruppe I)", other: "Sonstiges Fach" };

function results(): SubjectResult[] {
  return state.subjects.map((s) => subjectResult(s, state.entries, state.settings.weightKA, state.settings.tendStep));
}
function ruleInput(rs: SubjectResult[]) {
  return rs.map((r) => ({ name: r.subject.name, kind: r.subject.kind, grade: r.final }));
}
function verdict(c: Check): { cls: string; text: string } {
  if (c.ok === true) return { cls: "good", text: "Geschafft" };
  if (c.ok === false) return { cls: "bad", text: "Nicht erfüllt" };
  return { cls: "warn", text: "Vorläufig" };
}
function toast(msg: string): void {
  document.querySelector(".toast")?.remove();
  const t = document.createElement("div");
  t.className = "toast";
  t.textContent = msg;
  document.body.appendChild(t);
  window.setTimeout(() => t.remove(), 2200);
}

// ------------------------------------------------------------------ Routing
function route(): { name: "home" | "fach" | "versetzung" | "settings"; id?: string } {
  const h = location.hash.replace(/^#\/?/, "");
  if (h.startsWith("fach/")) return { name: "fach", id: h.slice(5) };
  if (h === "versetzung") return { name: "versetzung" };
  if (h === "einstellungen") return { name: "settings" };
  return { name: "home" };
}

// ------------------------------------------------------------------ Views
function topbar(title: string, sub = ""): string {
  return `<div class="top"><div><h1>${esc(title)}</h1>${sub ? `<div class="sub">${esc(sub)}</div>` : ""}</div></div>`;
}
function nav(active: string): string {
  const item = (href: string, id: string, icon: string, label: string) =>
    `<a href="${href}" class="${active === id ? "on" : ""}"><span>${icon}</span>${label}</a>`;
  return `<nav class="nav"><div class="nav-inner">
    ${item("#/", "home", "📊", "Übersicht")}
    ${item("#/versetzung", "versetzung", "🎓", "Versetzung")}
    ${item("#/einstellungen", "settings", "⚙️", "Einstellungen")}
  </div></nav><button class="fab" data-action="add" aria-label="Note hinzufügen">+</button>`;
}

function viewHome(): string {
  const rs = results();
  const overall = overallAverage(rs);
  const { checks, regelwerk } = checksFor(state.settings, ruleInput(rs));
  const chips = checks
    .map((c) => {
      const v = verdict(c);
      return `<a href="#/versetzung" style="text-decoration:none"><span class="chip ${v.cls}">${esc(c.title.replace(/\s*\(.*\)/, ""))}: ${v.text}</span></a>`;
    })
    .join(" ");
  const withGrades = rs.filter((r) => r.final !== null);
  const body = withGrades.length === 0
    ? `<div class="card empty">Noch keine Noten.<br />Tippe unten rechts auf <b>+</b>, um deine erste Note einzutragen.</div>`
    : `<div class="card"><h2>Fächer im Überblick</h2><div class="chartbox" style="margin-top:10px"><canvas id="ov-chart"></canvas></div>
       <div class="small muted" style="margin-top:6px">Balken = gewichteter Durchschnitt, Linie = Zielnote. Kürzer ist besser.</div></div>`;
  return `${topbar("Noten", `Klasse ${state.settings.klasse} · ${state.settings.schuljahr} · Regelwerk ${regelwerk === "alt" ? "2007" : "2026"}`)}
  <div class="card hero">
    <div><div class="big">${fmt(overall, 1)}</div><div class="small muted">Ø Zeugnisnoten</div></div>
    <div class="stack"><div class="small muted">Stand der Versetzung (nach aktuellen Noten)</div><div>${chips}</div></div>
  </div>
  ${body}
  ${rs.map(subjectCard).join("")}`;
}

function subjectCard(r: SubjectResult): string {
  const s = r.subject;
  const warn = r.final !== null && r.final >= 5;
  const near = r.avg !== null && r.avg >= 4.3 && r.final !== null && r.final < 5;
  const target = s.target !== undefined && r.final !== null ? (r.final <= s.target ? ` · Ziel ${s.target} ✔` : ` · Ziel ${s.target}`) : s.target !== undefined ? ` · Ziel ${s.target}` : "";
  const pct = r.avg === null ? 0 : Math.max(4, Math.min(100, ((r.avg - 1) / 5) * 100));
  return `<div class="card subject" data-nav="#/fach/${s.id}">
    <div class="bar" style="background:${color(s.name)}"></div>
    <div><div class="name">${esc(s.name)}</div>
      <div class="small muted">${r.count} Note${r.count === 1 ? "" : "n"} · Ø ${fmt(r.avg)}${r.overridden ? " · manuell" : ""}${target}</div>
      ${r.avg !== null ? `<div class="meter"><i style="width:${pct}%;background-size:${(100 / pct) * 100}% 100%"></i></div>` : ""}
      ${warn ? `<div class="small bad" style="margin-top:6px">⚠ mangelhaft/ungenügend</div>` : near ? `<div class="small warn" style="margin-top:6px">Achtung: nah an einer 5</div>` : ""}
    </div>
    <div class="num ${gcls(r.final)}">${r.final ?? "–"}</div>
  </div>`;
}

function viewFach(id: string): string {
  const s = state.subjects.find((x) => x.id === id);
  if (!s) return `${topbar("Fach nicht gefunden")}<a href="#/">Zurück</a>`;
  const r = subjectResult(s, state.entries, state.settings.weightKA, state.settings.tendStep);
  const entries = state.entries.filter((e) => e.subjectId === id).sort((a, b) => b.date.localeCompare(a.date));
  const wKA = Math.round(state.settings.weightKA * 100);
  const targetOpts = `<option value="">kein Ziel</option>${[1, 2, 3, 4, 5, 6].map((n) => `<option value="${n}" ${s.target === n ? "selected" : ""}>${n}</option>`).join("")}`;
  const overOpts = `<option value="">automatisch</option>${[1, 2, 3, 4, 5, 6].map((n) => `<option value="${n}" ${s.override === n ? "selected" : ""}>${n}</option>`).join("")}`;
  let targetInfo = "";
  if (s.target !== undefined && r.avg !== null) {
    const limit = s.target + 0.5;
    targetInfo = r.final !== null && r.final <= s.target
      ? `<p class="good small">Ziel erreicht – dein Ø ${fmt(r.avg)} liegt unter ${fmt(limit, 1)}.</p>`
      : `<p class="small muted">Für eine ${s.target} brauchst du einen Ø unter ${fmt(limit, 1)} – du hast ${fmt(r.avg)} (noch ${fmt(r.avg - limit + 0.01)} entfernt).</p>`;
  }
  const rows = entries.length === 0
    ? `<div class="empty">Noch keine Noten in diesem Fach.</div>`
    : `<table class="entries">${entries.map((e) => `<tr>
        <td class="g ${gcls(entryValue(e, state.settings.tendStep))}">${formatGrade(e.base, e.tend)}</td>
        <td>${e.category === "KA" ? "Klassenarbeit" : "Sonstige"}<div class="small muted">${dateDE(e.date)}${e.note ? " · " + esc(e.note) : ""}</div></td>
        <td style="text-align:right;white-space:nowrap"><button class="btn small" data-action="edit" data-id="${e.id}">✎</button> <button class="btn small danger" data-action="del" data-id="${e.id}">🗑</button></td></tr>`).join("")}</table>`;
  return `<button class="back" data-nav="#/">← Zurück</button>
  ${topbar(s.name, `${r.count} Noten · Klassenarbeiten Ø ${fmt(r.ka)} (${wKA} %) · Sonstige Ø ${fmt(r.so)} (${100 - wKA} %)`)}
  <div class="card hero"><div><div class="big">${r.final ?? "–"}</div><div class="small muted">Zeugnisnote${r.overridden ? " (manuell)" : ""}</div></div>
    <div><div class="small muted">Gewichteter Durchschnitt</div><div style="font-size:1.6rem;font-weight:800">${fmt(r.avg)}</div></div></div>
  ${entries.length > 1 ? `<div class="card"><h2>Verlauf</h2><div class="chartbox" style="margin-top:10px"><canvas id="subj-chart"></canvas></div></div>` : ""}
  <div class="card stack"><h2>Ziel &amp; Zeugnisnote</h2>
    <div class="grid2"><div><label>Zielnote</label><select data-field="target">${targetOpts}</select></div>
    <div><label>Zeugnisnote</label><select data-field="override">${overOpts}</select></div></div>
    ${targetInfo}
    <div class="small muted">„Automatisch“ rundet den Durchschnitt (x,5 zur schlechteren Note). Wenn dir deine Lehrkraft die Zeugnisnote schon genannt hat, stell sie hier fest ein.</div>
  </div>
  ${whatIfCard(s)}
  <div class="card"><div class="row"><h2>Noten</h2><button class="btn small primary" data-action="add-for" data-id="${s.id}">+ Note</button></div>${rows}</div>`;
}

let wi = { category: "KA" as Category, count: 1, target: 3 };
function whatIfCard(s: Subject): string {
  const mine = state.entries.filter((e) => e.subjectId === s.id);
  const need = worstGradeNeeded(mine, wi.category, wi.count, wi.target, state.settings.weightKA, state.settings.tendStep);
  let out: string;
  const label = wi.category === "KA" ? "Klassenarbeit" : "Sonstige Note";
  const plural = wi.count > 1 ? `${wi.count} ${label === "Klassenarbeit" ? "Klassenarbeiten" : "Sonstige Noten"} jeweils` : `eine ${label}`;
  const dativ = wi.count > 1 ? `${wi.count} ${wi.category === "KA" ? "Klassenarbeiten" : "sonstigen Noten"}` : `einer ${wi.category === "KA" ? "Klassenarbeit" : "sonstigen Note"}`;
  if (need === null) out = `<span class="bad">Mit ${dativ} ist eine ${wi.target} nicht mehr zu erreichen – auch nicht mit 1+.</span>`;
  else if (need === "any") out = `<span class="good">Eine ${wi.target} oder besser bekommst du in jedem Fall – egal was kommt.</span>`;
  else out = `Schreibst du ${plural} mindestens <b>${formatGrade(need.base, need.tend)}</b>, bekommst du voraussichtlich eine <b>${wi.target}</b> oder besser.`;
  const sel = (vals: (string | number)[], cur: string | number, labels?: string[]) =>
    vals.map((v, i) => `<option value="${v}" ${v === cur ? "selected" : ""}>${labels ? labels[i] : v}</option>`).join("");
  return `<div class="card stack"><h2>Was-wäre-wenn</h2>
    <div class="grid2"><div><label>Nächste Note ist eine</label><select data-wi="category">${sel(["KA", "SO"], wi.category, ["Klassenarbeit", "Sonstige"])}</select></div>
    <div><label>Anzahl</label><select data-wi="count">${sel([1, 2, 3], wi.count)}</select></div></div>
    <div><label>Ich will am Ende mindestens eine</label><select data-wi="target">${sel([1, 2, 3, 4], wi.target)}</select></div>
    <div class="hint">${out}</div></div>`;
}

function viewVersetzung(): string {
  const rs = results();
  const { checks, regelwerk } = checksFor(state.settings, ruleInput(rs));
  const missing = rs.filter((r) => r.final === null).map((r) => r.subject.name);
  const rwText = regelwerk === "alt"
    ? "Für dich gilt noch die <b>alte Sek I-V von 2007</b> (Übergangsregel § 59: Jahrgangsstufe 9 und 10 im Schuljahr 2026/27). Sie erlaubt <b>Ausgleich</b> – eine 5 darf durch eine 3 oder besser ausgeglichen werden."
    : "Für dich gilt die <b>neue Sek I-V vom 6. August 2026</b>. Sie kennt <b>keinen Ausgleich</b> mehr, dafür sind zwei 5er erlaubt – aber nicht in Deutsch, Mathe oder allen Fremdsprachen.";
  const cards = checks.map((c) => {
    const v = verdict(c);
    return `<div class="card check"><h3>${esc(c.title)} <span class="chip ${v.cls}">${v.text}</span></h3>
      <div class="small muted">${esc(c.paragraph)}</div>
      <ul class="lines">${c.lines.map((l) => `<li><span>${l.ok ? "✅" : "❌"}</span><span>${esc(l.text)}</span></li>`).join("")}</ul>
      ${c.hints.length ? `<div class="hint"><b>Was helfen würde</b> (jeweils eine einzelne Verbesserung):<br />${c.hints.map(esc).join("<br />")}</div>` : ""}
    </div>`;
  }).join("");
  const rows = rs.map((r) => {
    const opts = `<option value="">auto (${r.computed ?? "–"})</option>${[1, 2, 3, 4, 5, 6].map((n) => `<option value="${n}" ${r.subject.override === n ? "selected" : ""}>${n}</option>`).join("")}`;
    return `<div class="row" style="padding:6px 0;border-top:1px solid var(--line)"><span>${esc(r.subject.name)} <span class="small muted">Ø ${fmt(r.avg)}</span></span>
      <select style="width:130px" data-ov="${r.subject.id}">${opts}</select></div>`;
  }).join("");
  return `${topbar("Versetzung", `Klasse ${state.settings.klasse} · Regelwerk ${regelwerk === "alt" ? "2007" : "2026"}`)}
  <div class="card"><p>${rwText}</p>
    ${missing.length ? `<p class="small warn">Noch keine Note in: ${esc(missing.join(", "))}. Das Ergebnis ist vorläufig – diese Fächer werden nicht mitgerechnet.</p>` : ""}</div>
  ${cards}
  <div class="card"><h2>Zeugnisnoten durchspielen</h2>
    <p class="small muted">Hier kannst du die erwartete Zeugnisnote pro Fach selbst setzen und sofort sehen, was das für die Versetzung bedeutet. Gilt auch auf den Fächerseiten.</p>${rows}</div>
  <div class="card small muted">Das ist eine Orientierung, keine verbindliche Auskunft. Über die Versetzung entscheidet die Klassenkonferenz. Bei einer einzigen fehlenden Notenstufe ist nach den Jahrgangsstufen 7–9 und 10 am Gymnasium eine <b>Nachprüfung</b> möglich (§ 16 Sek I-V). Die Gewichtung (Klassenarbeiten 25 %) folgt der VV-Leistungsbewertung; deine Schule kann Details abweichend festlegen.<br />
    Quellen: <a href="https://bravors.brandenburg.de/verordnungen/sek_i_v" target="_blank" rel="noopener">Sek I-V (2026)</a> ·
    <a href="https://bravors.brandenburg.de/verordnungen/sek_i_v_2007" target="_blank" rel="noopener">Sek I-V (2007)</a> ·
    <a href="https://bravors.brandenburg.de/verwaltungsvorschriften/vv_leistungsbewertung" target="_blank" rel="noopener">VV Leistungsbewertung</a></div>`;
}

function viewSettings(): string {
  const st = state.settings;
  const opt = (v: string | number, cur: string | number, label: string) => `<option value="${v}" ${v === cur ? "selected" : ""}>${label}</option>`;
  const subjects = state.subjects.map((s) => `<div class="row" style="gap:8px;align-items:flex-end;padding:6px 0;border-top:1px solid var(--line)">
      <div style="flex:1.4"><input data-sname="${s.id}" value="${esc(s.name)}" aria-label="Name" /></div>
      <div style="flex:1"><select data-skind="${s.id}">${(Object.keys(kindLabel) as Kind[]).map((k) => opt(k, s.kind, kindLabel[k])).join("")}</select></div>
      <button class="btn small danger" data-action="del-subject" data-id="${s.id}" aria-label="Fach löschen">🗑</button></div>`).join("");
  return `${topbar("Einstellungen")}
  <div class="card stack"><h2>Schule</h2>
    <div class="grid2"><div><label>Klasse</label><select data-set="klasse">${[8, 9, 10].map((k) => opt(k, st.klasse, `Klasse ${k}`)).join("")}</select></div>
    <div><label>Schuljahr</label><select data-set="schuljahr">${["2026/27", "2027/28", "2028/29"].map((y) => opt(y, st.schuljahr, y)).join("")}</select></div></div>
    <div><label>Regelwerk</label><select data-set="regelwerk">${opt("auto", st.regelwerk, "Automatisch (nach Klasse &amp; Schuljahr)")}${opt("alt", st.regelwerk, "Sek I-V 2007 (mit Ausgleich)")}${opt("neu", st.regelwerk, "Sek I-V 2026 (ohne Ausgleich)")}</select></div>
  </div>
  <div class="card stack"><h2>Berechnung</h2>
    <div class="grid2"><div><label>Anteil Klassenarbeiten (%)</label><input type="number" min="0" max="100" step="5" data-set="weightKA" value="${Math.round(st.weightKA * 100)}" /></div>
    <div><label>Wert von + / − (Notenpunkte)</label><input type="number" min="0" max="0.5" step="0.05" data-set="tendStep" value="${st.tendStep}" /></div></div>
    <div class="small muted">In Brandenburg gehen Klassenarbeiten in der Sekundarstufe I mit 25 % in die Zeugnisnote ein (VV Leistungsbewertung § 5). Die übrigen 75 % bestehen aus Tests, Mitarbeit usw. – das Verhältnis legt deine Schule fest. Standard für +/−: 0,3.</div></div>
  <div class="card"><h2>Fächer</h2><p class="small muted">„Deutsch“, „Mathematik“ und Fremdsprachen zählen zur Fächergruppe I. Bei der Regelung 2026 zählt dazu auch <b>ein</b> Naturwissenschaftsfach – markiere es als „Naturwiss.“.</p>
    ${subjects}<div style="margin-top:12px"><button class="btn" data-action="add-subject">+ Fach hinzufügen</button></div></div>
  <div class="card stack"><h2>Sicherheit</h2>
    <p class="small muted">Alle Daten bleiben nur auf diesem Gerät (im Browser). ${vault.hasPin ? "Sie sind mit deiner PIN <b>verschlüsselt</b> (AES-256)." : "Aktuell ohne Sperre."}</p>
    ${vault.hasPin ? `<button class="btn" data-action="remove-pin">PIN entfernen</button>` : `<button class="btn primary" data-action="set-pin">PIN festlegen</button>`}
    <div class="small muted">Vergisst du die PIN, sind die Daten nicht wiederherstellbar – mach vorher eine Sicherung. Empfehlung: 6 Ziffern.</div></div>
  <div class="card stack"><h2>Sicherung</h2>
    <div class="grid2"><button class="btn" data-action="export">Exportieren</button><button class="btn" data-action="import">Importieren</button></div>
    <input type="file" id="import-file" accept="application/json" hidden />
    <div class="small muted">Die Sicherungsdatei ist <b>nicht</b> verschlüsselt. Praktisch fürs neue Handy und als Backup.</div></div>
  <div class="card stack"><h2>Gefahrenzone</h2><button class="btn danger" data-action="wipe">Alle Daten löschen</button>
    <button class="btn danger" data-action="del-all-entries">Nur alle Noten löschen (neues Schuljahr)</button></div>
  <p class="small muted" style="text-align:center">Regeln: Sek I-V Brandenburg (Stand 6. August 2026) · Daten nur lokal</p>`;
}

// ------------------------------------------------------------------ Sheets (Dialoge)
interface SheetState {
  type: "grade" | "pin";
  editId?: string;
  subjectId: string;
  base: number;
  tend: Tendency;
  category: Category;
  date: string;
  note: string;
  pinErr?: string;
}

function openGradeSheet(subjectId?: string, edit?: Entry): void {
  const sid = subjectId ?? edit?.subjectId ?? lastSubjectId ?? state.subjects[0]?.id ?? "";
  sheet = edit
    ? { type: "grade", editId: edit.id, subjectId: edit.subjectId, base: edit.base, tend: edit.tend, category: edit.category, date: edit.date, note: edit.note ?? "" }
    : { type: "grade", subjectId: sid || state.subjects[0]?.id || "", base: 0, tend: 0, category: "KA", date: today(), note: "" };
  renderSheet();
}

function renderSheet(): void {
  document.querySelector(".sheet-bg")?.remove();
  if (!sheet) return;
  const bg = document.createElement("div");
  bg.className = "sheet-bg";
  if (sheet.type === "pin") {
    bg.innerHTML = `<div class="sheet stack"><h2>PIN festlegen</h2>
      <div><label>PIN (4–8 Ziffern, empfohlen 6)</label><input id="pin1" inputmode="numeric" autocomplete="off" maxlength="8" type="password" /></div>
      <div><label>PIN wiederholen</label><input id="pin2" inputmode="numeric" autocomplete="off" maxlength="8" type="password" /></div>
      <div class="err">${esc(sheet.pinErr ?? "")}</div>
      <div class="small muted">Ohne PIN kommst du nicht mehr an deine Noten. Mach vorher eine Sicherung.</div>
      <div class="grid2"><button class="btn" data-action="sheet-close">Abbrechen</button><button class="btn primary" data-action="pin-save">Speichern</button></div></div>`;
  } else {
    const s = sheet;
    const subjOpts = state.subjects.map((x) => `<option value="${x.id}" ${x.id === s.subjectId ? "selected" : ""}>${esc(x.name)}</option>`).join("");
    const pad = [1, 2, 3, 4, 5, 6].map((n) => `<button data-grade="${n}" class="${s.base === n ? "on" : ""}">${n}</button>`).join("");
    bg.innerHTML = `<div class="sheet stack"><div class="row"><h2>${s.editId ? "Note bearbeiten" : "Neue Note"}</h2><button class="btn small" data-action="sheet-close">✕</button></div>
      <div><label>Fach</label><select id="sh-subject">${subjOpts}</select></div>
      <div><label>Note</label><div class="gradepad">${pad}</div></div>
      <div class="seg"><button data-tend="1" class="${s.tend === 1 ? "on" : ""}">+</button><button data-tend="0" class="${s.tend === 0 ? "on" : ""}">glatt</button><button data-tend="-1" class="${s.tend === -1 ? "on" : ""}">−</button></div>
      <div class="seg"><button data-cat="KA" class="${s.category === "KA" ? "on" : ""}">Klassenarbeit</button><button data-cat="SO" class="${s.category === "SO" ? "on" : ""}">Test / Mitarbeit / Sonstige</button></div>
      <div class="grid2"><div><label>Datum</label><input type="date" id="sh-date" value="${s.date}" /></div><div><label>Notiz (optional)</label><input id="sh-note" value="${esc(s.note)}" maxlength="60" placeholder="z. B. Vokabeltest" /></div></div>
      <button class="btn primary" data-action="grade-save" ${s.base ? "" : "disabled"}>${s.base ? `Speichern: ${esc(state.subjects.find((x) => x.id === s.subjectId)?.name ?? "")} ${formatGrade(s.base, s.tend)}` : "Erst eine Note wählen"}</button></div>`;
  }
  bg.addEventListener("click", (ev) => { if (ev.target === bg) { sheet = null; renderSheet(); } });
  document.body.appendChild(bg);
}

// ------------------------------------------------------------------ Lock-Screen
function renderLock(err = ""): void {
  document.querySelector(".sheet-bg")?.remove();
  appEl.innerHTML = `<div class="lock"><div class="card stack"><div style="font-size:2.4rem">🔒</div><h2>Noten</h2>
    <input id="lock-pin" type="password" inputmode="numeric" autocomplete="off" maxlength="8" aria-label="PIN" autofocus />
    <div class="err" id="lock-err">${esc(err)}</div>
    <button class="btn primary" data-action="unlock">Entsperren</button>
    <div class="small muted"><a href="#" data-action="forgot">PIN vergessen?</a></div></div></div>`;
  (document.getElementById("lock-pin") as HTMLInputElement | null)?.focus();
}

// ------------------------------------------------------------------ Render
function render(): void {
  if (locked) return renderLock();
  charts.forEach((c) => c.destroy());
  charts = [];
  const r = route();
  let html = "";
  let active = "home";
  if (r.name === "fach") { html = viewFach(r.id ?? ""); active = "home"; }
  else if (r.name === "versetzung") { html = viewVersetzung(); active = "versetzung"; }
  else if (r.name === "settings") { html = viewSettings(); active = "settings"; }
  else html = viewHome();
  appEl.innerHTML = html + nav(active);
  drawCharts(r);
}

function drawCharts(r: ReturnType<typeof route>): void {
  const ov = document.getElementById("ov-chart") as HTMLCanvasElement | null;
  if (ov) {
    const rs = results().filter((x) => x.avg !== null);
    ov.parentElement!.style.height = `${Math.max(180, rs.length * 30 + 40)}px`;
    charts.push(new Chart(ov, {
      type: "bar",
      data: {
        labels: rs.map((x) => x.subject.name),
        datasets: [
          { label: "Ø", data: rs.map((x) => x.avg), backgroundColor: rs.map((x) => gradeColor(x.avg as number)), borderRadius: 6, barThickness: 16 },
          { type: "line", label: "Ziel", data: rs.map((x) => (x.subject.target !== undefined ? x.subject.target + 0.5 : null)), borderColor: "#fbbf24", pointStyle: "rectRot", pointRadius: 5, showLine: false, } as never,
        ],
      },
      options: {
        indexAxis: "y", responsive: true, maintainAspectRatio: false,
        scales: { x: { min: 1, max: 6, reverse: false, grid: { color: "#243044" } }, y: { grid: { display: false } } },
        plugins: { legend: { display: false }, tooltip: { callbacks: { label: (c) => (c.dataset.label === "Ziel" ? `Ziel: Ø unter ${Number(c.parsed.x).toFixed(1)}` : `Ø ${Number(c.parsed.x).toFixed(2).replace(".", ",")}`) } } },
      },
    }));
  }
  const sc = document.getElementById("subj-chart") as HTMLCanvasElement | null;
  if (sc && r.id) {
    const es = state.entries.filter((e) => e.subjectId === r.id).sort((a, b) => a.date.localeCompare(b.date));
    const subj = state.subjects.find((s) => s.id === r.id);
    // laufender Durchschnitt
    const running: number[] = [];
    es.forEach((_, i) => {
      const slice = es.slice(0, i + 1);
      const rr = subjectResult({ ...subj!, override: undefined }, slice, state.settings.weightKA, state.settings.tendStep);
      running.push(rr.avg as number);
    });
    charts.push(new Chart(sc, {
      type: "line",
      data: {
        labels: es.map((e) => dateDE(e.date)),
        datasets: [
          { label: "Note", data: es.map((e) => entryValue(e, state.settings.tendStep)), borderColor: "#6ea8ff", backgroundColor: "#6ea8ff", pointRadius: 5, tension: 0.25 },
          { label: "Ø bisher", data: running, borderColor: "#8b5cf6", borderDash: [6, 4], pointRadius: 0, tension: 0.25 },
        ],
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        scales: { y: { reverse: true, min: 1, max: 6, ticks: { stepSize: 1 } } },
        plugins: { legend: { position: "bottom" } },
      },
    }));
  }
}

// ------------------------------------------------------------------ Events
function download(name: string, text: string): void {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], { type: "application/json" }));
  a.download = name;
  a.click();
  URL.revokeObjectURL(a.href);
}

document.addEventListener("click", async (ev) => {
  const t = ev.target as HTMLElement;
  const navEl = t.closest<HTMLElement>("[data-nav]");
  const actEl = t.closest<HTMLElement>("[data-action]");
  const gradeBtn = t.closest<HTMLElement>("[data-grade]");
  const tendBtn = t.closest<HTMLElement>("[data-tend]");
  const catBtn = t.closest<HTMLElement>("[data-cat]");

  if (sheet?.type === "grade") {
    if (gradeBtn) { sheet.base = Number(gradeBtn.dataset.grade); if (sheet.base === 6 && sheet.tend === -1) sheet.tend = 0; syncGradeSheet(); renderSheet(); return; }
    if (tendBtn) { sheet.tend = Number(tendBtn.dataset.tend) as Tendency; if (sheet.base === 6 && sheet.tend === -1) sheet.tend = 0; syncGradeSheet(); renderSheet(); return; }
    if (catBtn) { sheet.category = catBtn.dataset.cat as Category; syncGradeSheet(); renderSheet(); return; }
  }
  if (actEl) {
    const a = actEl.dataset.action;
    const id = actEl.dataset.id ?? "";
    switch (a) {
      case "add": openGradeSheet(route().name === "fach" ? route().id : undefined); break;
      case "add-for": openGradeSheet(id); break;
      case "sheet-close": sheet = null; renderSheet(); break;
      case "edit": { const e = state.entries.find((x) => x.id === id); if (e) openGradeSheet(undefined, e); break; }
      case "del": if (confirm("Diese Note löschen?")) { state.entries = state.entries.filter((e) => e.id !== id); commit(); } break;
      case "grade-save": {
        if (!sheet || !sheet.base) break;
        syncGradeSheet();
        const s = sheet;
        if (s.editId) {
          const e = state.entries.find((x) => x.id === s.editId);
          if (e) Object.assign(e, { subjectId: s.subjectId, base: s.base, tend: s.tend, category: s.category, date: s.date, note: s.note || undefined });
        } else {
          state.entries.push({ id: uid(), subjectId: s.subjectId, base: s.base, tend: s.tend, category: s.category, date: s.date, note: s.note || undefined });
        }
        lastSubjectId = s.subjectId;
        toast(`Gespeichert: ${formatGrade(s.base, s.tend)}`);
        sheet = null; renderSheet(); commit();
        break;
      }
      case "add-subject": { const name = prompt("Name des Fachs?"); if (name?.trim()) { state.subjects.push({ id: uid(), name: name.trim(), kind: "other" }); commit(); } break; }
      case "del-subject": {
        const s = state.subjects.find((x) => x.id === id);
        if (s && confirm(`„${s.name}“ und alle zugehörigen Noten löschen?`)) {
          state.subjects = state.subjects.filter((x) => x.id !== id);
          state.entries = state.entries.filter((e) => e.subjectId !== id);
          commit();
        }
        break;
      }
      case "set-pin": sheet = { type: "pin", subjectId: "", base: 0, tend: 0, category: "KA", date: "", note: "" }; renderSheet(); break;
      case "pin-save": {
        const p1 = (document.getElementById("pin1") as HTMLInputElement).value;
        const p2 = (document.getElementById("pin2") as HTMLInputElement).value;
        if (!/^\d{4,8}$/.test(p1)) { sheet!.pinErr = "Die PIN muss aus 4 bis 8 Ziffern bestehen."; renderSheet(); break; }
        if (p1 !== p2) { sheet!.pinErr = "Die beiden PINs sind verschieden."; renderSheet(); break; }
        await vault.setPin(p1, state);
        sheet = null; renderSheet(); toast("PIN gesetzt – Daten sind verschlüsselt"); render();
        break;
      }
      case "remove-pin": if (confirm("PIN entfernen? Die Daten werden dann unverschlüsselt gespeichert.")) { await vault.removePin(state); toast("PIN entfernt"); render(); } break;
      case "unlock": await doUnlock(); break;
      case "forgot":
        ev.preventDefault();
        if (confirm("Ohne die PIN lassen sich die Daten nicht entschlüsseln. Alle gespeicherten Noten löschen und neu anfangen?")) {
          await vault.wipe(); state = defaultState(); locked = false; location.hash = "#/"; render();
        }
        break;
      case "export": download(`noten-sicherung-${today()}.json`, JSON.stringify(state, null, 2)); break;
      case "import": (document.getElementById("import-file") as HTMLInputElement).click(); break;
      case "wipe": if (confirm("Wirklich ALLE Daten löschen, inkl. PIN?")) { await vault.wipe(); state = defaultState(); locked = false; commit(); toast("Alles gelöscht"); } break;
      case "del-all-entries": if (confirm("Alle Noten löschen? Fächer und Einstellungen bleiben.")) { state.entries = []; state.subjects.forEach((s) => { delete s.override; }); commit(); } break;
    }
    return;
  }
  if (navEl) location.hash = navEl.dataset.nav ?? "#/";
});

function syncGradeSheet(): void {
  if (!sheet || sheet.type !== "grade") return;
  const subj = document.getElementById("sh-subject") as HTMLSelectElement | null;
  const date = document.getElementById("sh-date") as HTMLInputElement | null;
  const note = document.getElementById("sh-note") as HTMLInputElement | null;
  if (subj) sheet.subjectId = subj.value;
  if (date?.value) sheet.date = date.value;
  if (note) sheet.note = note.value;
}

document.addEventListener("change", async (ev) => {
  const t = ev.target as HTMLInputElement | HTMLSelectElement;
  if (t.id === "sh-subject" || t.id === "sh-date") { syncGradeSheet(); renderSheet(); return; }
  if (t.id === "import-file") {
    const f = (t as HTMLInputElement).files?.[0];
    if (!f) return;
    try {
      const next = validateImport(JSON.parse(await f.text()));
      if (confirm(`Sicherung laden? ${next.entries.length} Noten in ${next.subjects.length} Fächern ersetzen deine aktuellen Daten.`)) { state = next; commit(); toast("Sicherung geladen"); }
    } catch (e) { alert((e as Error).message || "Datei konnte nicht gelesen werden."); }
    (t as HTMLInputElement).value = "";
    return;
  }
  const field = t.dataset.field;
  if (field) {
    const s = state.subjects.find((x) => x.id === route().id);
    if (!s) return;
    const v = t.value === "" ? undefined : Number(t.value);
    if (field === "target") s.target = v; else s.override = v;
    commit();
    return;
  }
  const ov = t.dataset.ov;
  if (ov) { const s = state.subjects.find((x) => x.id === ov); if (s) { s.override = t.value === "" ? undefined : Number(t.value); commit(); } return; }
  const wiKey = t.dataset.wi;
  if (wiKey) { (wi as unknown as Record<string, unknown>)[wiKey] = wiKey === "category" ? t.value : Number(t.value); render(); return; }
  const sname = t.dataset.sname;
  if (sname) { const s = state.subjects.find((x) => x.id === sname); if (s && t.value.trim()) { s.name = t.value.trim(); commit(); } return; }
  const skind = t.dataset.skind;
  if (skind) { const s = state.subjects.find((x) => x.id === skind); if (s) { s.kind = t.value as Kind; commit(); } return; }
  const set = t.dataset.set;
  if (set) {
    const st = state.settings as unknown as Record<string, unknown>;
    if (set === "klasse") st.klasse = Number(t.value);
    else if (set === "weightKA") st.weightKA = Math.min(1, Math.max(0, Number(t.value) / 100));
    else if (set === "tendStep") st.tendStep = Math.min(0.5, Math.max(0, Number(t.value)));
    else st[set] = t.value;
    commit();
  }
});

document.addEventListener("keydown", (ev) => {
  if (ev.key === "Enter" && locked && (ev.target as HTMLElement).id === "lock-pin") void doUnlock();
  if (ev.key === "Escape" && sheet) { sheet = null; renderSheet(); }
});

document.addEventListener("visibilitychange", () => {
  if (document.hidden) hiddenAt = Date.now();
  else if (vault.hasPin && !locked && hiddenAt && Date.now() - hiddenAt > 60_000) { vault.lock(); locked = true; sheet = null; render(); }
});

async function doUnlock(): Promise<void> {
  const input = document.getElementById("lock-pin") as HTMLInputElement | null;
  const btn = document.querySelector<HTMLButtonElement>('[data-action="unlock"]');
  if (!input) return;
  if (btn) btn.disabled = true;
  try {
    state = await vault.unlock(input.value);
    locked = false;
    render();
  } catch (e) {
    renderLock(e instanceof WrongPinError ? "Falsche PIN." : "Fehler beim Entsperren.");
  }
}

window.addEventListener("hashchange", () => { window.scrollTo(0, 0); render(); });

// ------------------------------------------------------------------ Start
(async () => {
  const init = await vault.init();
  if (init.locked) { locked = true; render(); return; }
  state = init.state ?? defaultState();
  if (!init.state) persist();
  render();
})();
