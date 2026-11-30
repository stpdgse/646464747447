export type Kind = "D" | "M" | "FS" | "NW" | "other";
export type Category = "KA" | "SO"; // Klassenarbeit | Sonstige (Tests, Mitarbeit, ...)
export type Tendency = -1 | 0 | 1; // "-" | "" | "+"

export interface Subject {
  id: string;
  name: string;
  /** D = Deutsch, M = Mathematik, FS = Fremdsprache, NW = das eine zählende naturwissenschaftliche Fach, other = Rest */
  kind: Kind;
  /** Zielnote (ganze Note 1-6) */
  target?: number;
  /** Selbst geschätzte / vom Lehrer genannte Zeugnisnote (überschreibt die Berechnung) */
  override?: number;
}

export interface Entry {
  id: string;
  subjectId: string;
  base: number; // 1..6
  tend: Tendency;
  category: Category;
  date: string; // ISO yyyy-mm-dd
  note?: string;
}

export type Regelwerk = "auto" | "alt" | "neu";

export interface Settings {
  klasse: 8 | 9 | 10;
  schuljahr: string; // "2026/27"
  regelwerk: Regelwerk;
  /** Anteil der Klassenarbeiten an der Zeugnisnote (0-1). Brandenburg: 25 % in der Sek I */
  weightKA: number;
  /** Wert, um den + / - eine Note verschiebt */
  tendStep: number;
}

export interface AppState {
  version: 1;
  subjects: Subject[];
  entries: Entry[];
  settings: Settings;
}
