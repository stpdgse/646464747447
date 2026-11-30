import type { Category, Entry, Subject, Tendency } from "./types";

export const MIN_GRADE = 1;
export const MAX_GRADE = 6;

export function gradeValue(base: number, tend: Tendency, step: number): number {
  // "+" = besser = kleinerer Wert, "-" = schlechter
  const v = base - tend * step;
  return Math.min(MAX_GRADE, Math.max(MIN_GRADE, v));
}

export function entryValue(e: Pick<Entry, "base" | "tend">, step: number): number {
  return gradeValue(e.base, e.tend, step);
}

export function formatGrade(base: number, tend: Tendency): string {
  return `${base}${tend === 1 ? "+" : tend === -1 ? "−" : ""}`;
}

/** "2+", "3-", "3−", "4" -> {base, tend}; sonst null */
export function parseGrade(input: string): { base: number; tend: Tendency } | null {
  const m = /^\s*([1-6])\s*([+\-−–]?)\s*$/.exec(input);
  if (!m) return null;
  const tend: Tendency = m[2] === "+" ? 1 : m[2] === "" ? 0 : -1;
  return { base: Number(m[1]), tend };
}

/** Alle wählbaren Noten von 1+ bis 6, in dieser Reihenfolge (gut → schlecht). */
export function allGrades(): { base: number; tend: Tendency }[] {
  const out: { base: number; tend: Tendency }[] = [];
  for (let b = 1; b <= 6; b++) {
    for (const t of [1, 0, -1] as Tendency[]) {
      if (b === 1 && t === 1) { out.push({ base: 1, tend: 1 }); continue; }
      if (b === 6 && t === -1) continue;
      out.push({ base: b, tend: t });
    }
  }
  return out;
}

/** Notenrundung zur Zeugnisnote: x,5 wird zur schlechteren Note gerundet (vorsichtig). */
export function roundGrade(avg: number): number {
  return Math.min(MAX_GRADE, Math.max(MIN_GRADE, Math.floor(avg + 0.5 + 1e-9)));
}

export function mean(xs: number[]): number | null {
  if (xs.length === 0) return null;
  return xs.reduce((a, b) => a + b, 0) / xs.length;
}

export interface SubjectResult {
  subject: Subject;
  count: number;
  ka: number | null;
  so: number | null;
  /** Gewichteter Durchschnitt (ungerundet) */
  avg: number | null;
  /** Vom Notensystem berechnete Zeugnisnote */
  computed: number | null;
  /** Wirksame Zeugnisnote: Override, sonst berechnet */
  final: number | null;
  overridden: boolean;
}

export function averageOf(
  entries: Pick<Entry, "base" | "tend" | "category">[],
  weightKA: number,
  step: number
): { ka: number | null; so: number | null; avg: number | null } {
  const ka = mean(entries.filter((e) => e.category === "KA").map((e) => entryValue(e, step)));
  const so = mean(entries.filter((e) => e.category === "SO").map((e) => entryValue(e, step)));
  let avg: number | null;
  if (ka !== null && so !== null) avg = weightKA * ka + (1 - weightKA) * so;
  else avg = ka ?? so;
  return { ka, so, avg };
}

export function subjectResult(
  subject: Subject,
  entries: Entry[],
  weightKA: number,
  step: number
): SubjectResult {
  const mine = entries.filter((e) => e.subjectId === subject.id);
  const { ka, so, avg } = averageOf(mine, weightKA, step);
  const computed = avg === null ? null : roundGrade(avg);
  const final = subject.override ?? computed;
  return { subject, count: mine.length, ka, so, avg, computed, final, overridden: subject.override !== undefined };
}

export function overallAverage(results: SubjectResult[]): number | null {
  return mean(results.filter((r) => r.final !== null).map((r) => r.final as number));
}

/**
 * Welche Note im nächsten Leistungsnachweis (n gleiche Noten) ist die SCHLECHTESTE, mit der die
 * Zeugnisnote noch höchstens `targetFinal` ist? null = auch mit 1+ nicht erreichbar.
 */
export function worstGradeNeeded(
  existing: Pick<Entry, "base" | "tend" | "category">[],
  category: Category,
  count: number,
  targetFinal: number,
  weightKA: number,
  step: number
): { base: number; tend: Tendency } | "any" | null {
  const grades = allGrades();
  let best: { base: number; tend: Tendency } | null = null;
  for (const g of grades) {
    const extra = Array.from({ length: count }, () => ({ base: g.base, tend: g.tend, category }));
    const { avg } = averageOf([...existing, ...extra], weightKA, step);
    if (avg !== null && roundGrade(avg) <= targetFinal) best = g; // grades sind gut → schlecht sortiert
  }
  if (!best) return null;
  const worst = grades[grades.length - 1];
  if (best.base === worst.base && best.tend === worst.tend) return "any";
  return best;
}
