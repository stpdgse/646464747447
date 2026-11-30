import type { AppState, Subject } from "./types";

let counter = 0;
export const uid = (): string =>
  (globalThis.crypto?.randomUUID?.() ?? `id-${Date.now().toString(36)}-${(counter++).toString(36)}-${Math.random().toString(36).slice(2, 8)}`);

const S = (name: string, kind: Subject["kind"]): Subject => ({ id: uid(), name, kind });

/** Typische Fächer am Brandenburger Gymnasium, Jahrgangsstufe 8-10. Alles lässt sich in der App ändern. */
export function defaultSubjects(): Subject[] {
  return [
    S("Deutsch", "D"),
    S("Mathematik", "M"),
    S("Englisch", "FS"),
    S("2. Fremdsprache", "FS"),
    S("Biologie", "NW"),
    S("Physik", "other"),
    S("Chemie", "other"),
    S("Geschichte", "other"),
    S("Geografie", "other"),
    S("Politische Bildung", "other"),
    S("Kunst", "other"),
    S("Musik", "other"),
    S("Sport", "other"),
    S("Ethik / Religion", "other"),
    S("Informatik", "other"),
  ];
}

export function defaultState(): AppState {
  return {
    version: 1,
    subjects: defaultSubjects(),
    entries: [],
    settings: { klasse: 9, schuljahr: "2026/27", regelwerk: "auto", weightKA: 0.25, tendStep: 0.3 },
  };
}
