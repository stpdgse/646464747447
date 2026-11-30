/**
 * Versetzungs- und Abschlussregeln für das Gymnasium in Brandenburg (Sek I).
 *
 * Quelle: Sekundarstufe I-Verordnung (Sek I-V), bravors.brandenburg.de
 *  - "alt": Sek I-V vom 2. August 2007 (§ 45, § 46). Gilt weiter für Schüler, die sich im
 *           Schuljahr 2026/27 in Jahrgangsstufe 9 oder 10 und 2027/28 in Jahrgangsstufe 10 befinden (§ 59 der neuen Sek I-V).
 *  - "neu": Sek I-V vom 6. August 2026, in Kraft seit 1. August 2026 (§ 45, § 46).
 *
 * Alle Prüfungen arbeiten auf ganzen Zeugnisnoten (1-6). Die endgültige Entscheidung trifft immer
 * die Klassenkonferenz – diese App ist eine Orientierung, keine Rechtsauskunft.
 */
import type { Kind, Settings } from "./types";

export interface RuleSubject {
  name: string;
  kind: Kind;
  /** Zeugnisnote 1-6 oder null, wenn noch keine Note da ist */
  grade: number | null;
}

export interface Line {
  ok: boolean;
  text: string;
}

export interface Check {
  id: string;
  title: string;
  paragraph: string;
  /** true = erfüllt, false = nicht erfüllt, null = noch nicht beurteilbar */
  ok: boolean | null;
  /** Wenn Daten fehlen, ist das Ergebnis nur vorläufig */
  provisional: boolean;
  lines: Line[];
  hints: string[];
}

export function effectiveRegelwerk(s: Pick<Settings, "klasse" | "schuljahr" | "regelwerk">): "alt" | "neu" {
  if (s.regelwerk !== "auto") return s.regelwerk;
  const start = Number(s.schuljahr.slice(0, 4));
  // § 59 Sek I-V (2026): Jg. 9 und 10 im Schuljahr 2026/27 sowie Jg. 10 in 2027/28 → alte Verordnung
  if (start === 2026 && (s.klasse === 9 || s.klasse === 10)) return "alt";
  if (start === 2027 && s.klasse === 10) return "alt";
  if (start < 2026) return "alt";
  return "neu";
}

type Ctx = { alt: boolean };

const nameOf = (s: RuleSubject) => `${s.name} (${s.grade})`;
const isGroupI = (s: RuleSubject, alt: boolean) =>
  s.kind === "D" || s.kind === "M" || s.kind === "FS" || (!alt && s.kind === "NW");

function graded(subjects: RuleSubject[]): (RuleSubject & { grade: number })[] {
  return subjects.filter((s): s is RuleSubject & { grade: number } => s.grade !== null);
}

function finish(
  id: string,
  title: string,
  paragraph: string,
  subjects: RuleSubject[],
  lines: Line[],
  hints: string[] = []
): Check {
  const missing = subjects.filter((s) => s.grade === null);
  const provisional = missing.length > 0;
  const ok = lines.every((l) => l.ok);
  return {
    id,
    title,
    paragraph,
    ok: !ok ? false : provisional ? null : true,
    provisional,
    lines,
    hints,
  };
}

/** Prüft, ob es für jede 5 ein eigenes Fach mit Note <= 3 gibt (Ausgleich). */
function compensation(fives: RuleSubject[], pool: RuleSubject[]): { ok: boolean; text: string } {
  const comp = pool.filter((s) => s.grade !== null && s.grade <= 3);
  const need = fives.length;
  if (need === 0) return { ok: true, text: "Kein Ausgleich nötig." };
  return {
    ok: comp.length >= need,
    text: `Ausgleich: ${need} Fach/Fächer mit mindestens „befriedigend“ (3 oder besser) nötig, vorhanden: ${comp.length}${comp.length ? " – " + comp.map(nameOf).join(", ") : ""}.`,
  };
}

function bestFS(subjects: RuleSubject[]): (RuleSubject & { grade: number }) | null {
  const fs = graded(subjects).filter((s) => s.kind === "FS");
  if (!fs.length) return null;
  return fs.reduce((a, b) => (b.grade < a.grade ? b : a));
}

// ---------------------------------------------------------------------------------------------
// Versetzung in Jg. 8 / 9 / 10 (§ 45 Abs. 3)
// ---------------------------------------------------------------------------------------------

export function versetzung(subjects: RuleSubject[], ctx: Ctx, target: number): Check {
  const g = graded(subjects);
  const sixes = g.filter((s) => s.grade === 6);
  const fives = g.filter((s) => s.grade === 5);
  const title = `Versetzung in Jahrgangsstufe ${target}`;
  const lines: Line[] = [];
  const hints: string[] = [];

  lines.push({
    ok: sixes.length === 0,
    text: sixes.length === 0 ? "Keine 6 (ungenügend)." : `Nicht möglich mit 6 in: ${sixes.map(nameOf).join(", ")}.`,
  });

  if (ctx.alt) {
    // § 45 Abs. 3 (2007): alle >= 4, ODER höchstens eine 5, ODER zwei 5 in Gruppe II, jeweils mit einer 3 oder besser ausgeglichen
    const fiveInI = fives.filter((s) => isGroupI(s, true));
    let rule: Line;
    if (fives.length === 0) {
      rule = { ok: true, text: "Alle Fächer mindestens ausreichend (4 oder besser)." };
    } else if (fives.length === 1) {
      rule = { ok: true, text: `Eine mangelhafte Leistung (5) ist erlaubt: ${nameOf(fives[0])}.` };
    } else if (fives.length === 2) {
      if (fiveInI.length > 0) {
        rule = {
          ok: false,
          text: `Zwei 5er sind nur erlaubt, wenn beide in Fächergruppe II liegen (nicht Deutsch, Mathe, Fremdsprachen). Problem: ${fiveInI.map(nameOf).join(", ")}.`,
        };
      } else {
        const c = compensation(fives, g.filter((s) => !fives.includes(s)));
        rule = { ok: c.ok, text: `Zwei 5er in Fächergruppe II (${fives.map(nameOf).join(", ")}). ${c.text}` };
      }
    } else {
      rule = { ok: false, text: `Zu viele mangelhafte Leistungen: ${fives.length} (${fives.map(nameOf).join(", ")}). Erlaubt sind höchstens zwei.` };
    }
    lines.push(rule);
  } else {
    // § 45 Abs. 3 (2026): alle >= 4 ODER höchstens zwei 5er; kein Ausgleich vorgesehen; D, M und eine Fremdsprache mindestens 4
    lines.push({
      ok: fives.length <= 2,
      text:
        fives.length === 0
          ? "Alle Fächer mindestens ausreichend (4 oder besser)."
          : `${fives.length} mangelhafte Leistung(en): ${fives.map(nameOf).join(", ")}. Erlaubt sind höchstens zwei (ein Ausgleich durch gute Noten ist in der neuen Verordnung nicht vorgesehen).`,
    });
    const d = g.find((s) => s.kind === "D");
    const m = g.find((s) => s.kind === "M");
    const fs = bestFS(subjects);
    const anyFS = subjects.some((s) => s.kind === "FS");
    lines.push({
      ok: (!d || d.grade <= 4) && (!m || m.grade <= 4) && (!anyFS || !fs || fs.grade <= 4),
      text: `Deutsch, Mathematik und mindestens eine Fremdsprache müssen mindestens 4 sein${
        d && d.grade > 4 ? " – Deutsch ist schlechter." : ""
      }${m && m.grade > 4 ? " – Mathematik ist schlechter." : ""}${fs && fs.grade > 4 ? " – keine Fremdsprache ist 4 oder besser." : ""}`,
    });
  }

  return finish(`vers-${target}`, title, "§ 45 Abs. 3 Sek I-V", subjects, lines, hints);
}

// ---------------------------------------------------------------------------------------------
// Ende Jg. 9: erster Schulabschluss (Berufsbildungsreife)
// ---------------------------------------------------------------------------------------------

export function berufsbildungsreife(subjects: RuleSubject[], ctx: Ctx): Check {
  const g = graded(subjects);
  if (ctx.alt) {
    const v = versetzung(subjects, ctx, 10);
    return {
      ...v,
      id: "bbr",
      title: "Berufsbildungsreife (Hauptschulabschluss)",
      paragraph: "§ 46 Abs. 5 Sek I-V (2007)",
      lines: [{ ok: v.ok !== false, text: "Wird mit der Versetzung in Jahrgangsstufe 10 erworben." }],
    };
  }
  const sixes = g.filter((s) => s.grade === 6);
  const groupI5 = g.filter((s) => isGroupI(s, false) && s.grade > 4);
  const groupII5 = g.filter((s) => !isGroupI(s, false) && s.grade === 5);
  const lines: Line[] = [
    { ok: groupI5.length === 0, text: groupI5.length ? `Fächergruppe I (Deutsch, Mathe, Fremdsprachen, ein Naturwissenschaftsfach) muss mindestens 4 sein: ${groupI5.map(nameOf).join(", ")}.` : "Fächergruppe I: alle mindestens 4." },
    { ok: groupII5.length <= 2 && sixes.filter((s) => !isGroupI(s, false)).length === 0, text: `Fächergruppe II: höchstens zwei 5er und keine 6 (vorhanden: ${groupII5.length} × 5).` },
  ];
  return finish("bbr", "Berufsbildungsreife (Hauptschulabschluss)", "§ 46 Abs. 2 Sek I-V", subjects, lines);
}

// ---------------------------------------------------------------------------------------------
// Ende Jg. 10
// ---------------------------------------------------------------------------------------------

export function qualifikationsphase(subjects: RuleSubject[], ctx: Ctx): Check {
  const g = graded(subjects);
  const title = "Versetzung in die Qualifikationsphase (Oberstufe)";
  if (ctx.alt) {
    // § 46 Abs. 2 (2007)
    const sixes = g.filter((s) => s.grade === 6);
    const fives = g.filter((s) => s.grade === 5);
    const lines: Line[] = [{ ok: sixes.length === 0, text: sixes.length ? `Mit einer 6 nicht möglich: ${sixes.map(nameOf).join(", ")}.` : "Keine 6." }];
    if (fives.length === 0) lines.push({ ok: true, text: "Alle Fächer mindestens ausreichend." });
    else if (fives.length === 1) {
      const five = fives[0];
      const pool = isGroupI(five, true) ? g.filter((s) => isGroupI(s, true) && s !== five) : g.filter((s) => s !== five);
      const comp = pool.filter((s) => s.grade <= 3);
      lines.push({
        ok: comp.length >= 1,
        text: `Eine 5 (${nameOf(five)}) braucht Ausgleich durch mindestens eine 3 oder besser${
          isGroupI(five, true) ? " in einem anderen Fach der Fächergruppe I (Deutsch, Mathe, 1./2. Fremdsprache)" : ""
        }. Vorhanden: ${comp.length ? comp.map(nameOf).join(", ") : "keins"}.`,
      });
    } else lines.push({ ok: false, text: `${fives.length} mangelhafte Leistungen – erlaubt ist höchstens eine (mit Ausgleich).` });
    return finish("quali", title, "§ 46 Abs. 2 Sek I-V (2007)", subjects, lines);
  }
  // § 46 Abs. 5 (2026)
  const gI = g.filter((s) => isGroupI(s, false));
  const gI3 = gI.filter((s) => s.grade <= 3);
  const d = g.find((s) => s.kind === "D");
  const m = g.find((s) => s.kind === "M");
  const fs = bestFS(subjects);
  const core3 = [d, m, fs].filter((s) => s && s.grade <= 3).length;
  const below4 = g.filter((s) => s.grade > 4);
  const lines: Line[] = [
    {
      ok: gI3.length >= 3,
      text: `Mindestens drei Fächer der Fächergruppe I mit 3 oder besser: ${gI3.length} (${gI3.map(nameOf).join(", ") || "keins"}).`,
    },
    {
      ok: core3 >= 2,
      text: `Darunter mindestens zwei aus Deutsch, Mathematik und einer Fremdsprache mit 3 oder besser: ${core3}.`,
    },
    {
      ok: below4.length === 0,
      text: below4.length ? `Alle weiteren Fächer mindestens 4: ${below4.map(nameOf).join(", ")} nicht.` : "Alle weiteren Fächer mindestens 4.",
    },
  ];
  return finish("quali", title, "§ 46 Abs. 5 Sek I-V (2026)", subjects, lines);
}

export function mittlererSchulabschluss(subjects: RuleSubject[], ctx: Ctx): Check {
  const g = graded(subjects);
  const title = "Mittlerer Schulabschluss (Fachoberschulreife)";
  const sixes = g.filter((s) => s.grade === 6);
  const fives = g.filter((s) => s.grade === 5);
  if (ctx.alt) {
    // § 46 Abs. 3 (2007): höchstens zwei 5er, jeweils durch eine 3 oder besser ausgeglichen
    const c = compensation(fives, g.filter((s) => !fives.includes(s)));
    const lines: Line[] = [
      { ok: sixes.length === 0, text: sixes.length ? `Mit einer 6 nicht möglich: ${sixes.map(nameOf).join(", ")}.` : "Keine 6." },
      { ok: fives.length <= 2, text: `${fives.length} mangelhafte Leistung(en) – erlaubt sind höchstens zwei.` },
      { ok: c.ok, text: c.text },
    ];
    return finish("msa", title, "§ 46 Abs. 3 Sek I-V (2007)", subjects, lines);
  }
  // § 46 Abs. 4 (2026): in allen Fächern mindestens ausreichend
  const bad = g.filter((s) => s.grade > 4);
  const lines: Line[] = [{ ok: bad.length === 0, text: bad.length ? `Alle Fächer müssen mindestens 4 sein: ${bad.map(nameOf).join(", ")}.` : "Alle Fächer mindestens 4." }];
  return finish("msa", title, "§ 46 Abs. 4 Sek I-V (2026)", subjects, lines);
}

export function erweiterteBBR(subjects: RuleSubject[], ctx: Ctx): Check {
  const g = graded(subjects);
  const sixes = g.filter((s) => s.grade === 6);
  const fives = g.filter((s) => s.grade === 5);
  if (ctx.alt) {
    const lines: Line[] = [
      { ok: sixes.length === 0, text: sixes.length ? `Mit einer 6 nicht möglich: ${sixes.map(nameOf).join(", ")}.` : "Keine 6." },
      { ok: fives.length <= 2, text: `${fives.length} mangelhafte Leistung(en) – erlaubt sind höchstens zwei.` },
    ];
    return finish("ebr", "Erweiterte Berufsbildungsreife", "§ 46 Abs. 4 Sek I-V (2007)", subjects, lines);
  }
  return { ...berufsbildungsreife(subjects, ctx), id: "ebr", title: "Erweiterte Berufsbildungsreife", paragraph: "§ 46 Abs. 3 Sek I-V (2026)" };
}

// ---------------------------------------------------------------------------------------------

export function checksFor(
  settings: Pick<Settings, "klasse" | "schuljahr" | "regelwerk">,
  subjects: RuleSubject[]
): { regelwerk: "alt" | "neu"; checks: Check[] } {
  const regelwerk = effectiveRegelwerk(settings);
  const ctx: Ctx = { alt: regelwerk === "alt" };
  let checks: Check[];
  if (settings.klasse === 8) checks = [versetzung(subjects, ctx, 9)];
  else if (settings.klasse === 9) checks = [versetzung(subjects, ctx, 10), berufsbildungsreife(subjects, ctx)];
  else checks = [qualifikationsphase(subjects, ctx), mittlererSchulabschluss(subjects, ctx), erweiterteBBR(subjects, ctx)];
  // Hinweise: welche einzelne Verbesserung würde den Check bestehen lassen?
  for (const c of checks) if (c.ok === false) c.hints = fixHints(settings, subjects, c.id);
  return { regelwerk, checks };
}

/** Probiert für jedes Fach einzeln aus, ob eine bessere Zeugnisnote den Check bestehen lässt. */
function fixHints(settings: Pick<Settings, "klasse" | "schuljahr" | "regelwerk">, subjects: RuleSubject[], id: string): string[] {
  const hints: string[] = [];
  for (let i = 0; i < subjects.length; i++) {
    const s = subjects[i];
    if (s.grade === null || s.grade <= 1) continue;
    for (let better = s.grade - 1; better >= 1; better--) {
      const copy = subjects.map((x, j) => (j === i ? { ...x, grade: better } : x));
      const ctx: Ctx = { alt: effectiveRegelwerk(settings) === "alt" };
      const check = singleCheck(id, copy, ctx);
      if (check === true) {
        hints.push(`${s.name}: Zeugnisnote ${s.grade} → ${better} würde reichen.`);
        break;
      }
    }
  }
  return hints;
}

function singleCheck(id: string, subjects: RuleSubject[], ctx: Ctx): boolean | null {
  switch (id) {
    case "vers-9": return versetzung(subjects, ctx, 9).ok;
    case "vers-10": return versetzung(subjects, ctx, 10).ok;
    case "bbr": return berufsbildungsreife(subjects, ctx).ok;
    case "quali": return qualifikationsphase(subjects, ctx).ok;
    case "msa": return mittlererSchulabschluss(subjects, ctx).ok;
    case "ebr": return erweiterteBBR(subjects, ctx).ok;
    default: return null;
  }
}
