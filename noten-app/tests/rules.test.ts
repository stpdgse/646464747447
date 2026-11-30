import { describe, expect, it } from "vitest";
import { checksFor, effectiveRegelwerk, type RuleSubject } from "../src/lib/rules";

const subj = (grades: Record<string, number | null>): RuleSubject[] => {
  const kinds: Record<string, RuleSubject["kind"]> = { Deutsch: "D", Mathe: "M", Englisch: "FS", Franz: "FS", Bio: "NW" };
  return Object.entries(grades).map(([name, grade]) => ({ name, kind: kinds[name] ?? "other", grade }));
};
const s = (klasse: 8 | 9 | 10, schuljahr = "2026/27", regelwerk: "auto" | "alt" | "neu" = "auto") => ({ klasse, schuljahr, regelwerk });

describe("Regelwerk-Auswahl (§ 59 Sek I-V 2026)", () => {
  it("Klasse 8 in 2026/27 → neu", () => expect(effectiveRegelwerk(s(8))).toBe("neu"));
  it("Klasse 9 und 10 in 2026/27 → alt", () => {
    expect(effectiveRegelwerk(s(9))).toBe("alt");
    expect(effectiveRegelwerk(s(10))).toBe("alt");
  });
  it("Klasse 9 in 2027/28 → neu, Klasse 10 in 2027/28 → alt", () => {
    expect(effectiveRegelwerk(s(9, "2027/28"))).toBe("neu");
    expect(effectiveRegelwerk(s(10, "2027/28"))).toBe("alt");
  });
  it("manuelle Auswahl gewinnt", () => expect(effectiveRegelwerk(s(8, "2026/27", "alt"))).toBe("alt"));
});

describe("Versetzung alt (2007), § 45 Abs. 3", () => {
  const v = (g: Record<string, number | null>) => checksFor(s(9), subj(g)).checks[0].ok;
  it("alles 4 oder besser", () => expect(v({ Deutsch: 4, Mathe: 3, Englisch: 2, Kunst: 4 })).toBe(true));
  it("eine 5 in Deutsch ist erlaubt", () => expect(v({ Deutsch: 5, Mathe: 3, Englisch: 2, Kunst: 4 })).toBe(true));
  it("zwei 5er in Gruppe II mit zwei Ausgleichen", () =>
    expect(v({ Deutsch: 3, Mathe: 3, Englisch: 4, Kunst: 5, Musik: 5 })).toBe(true));
  it("zwei 5er in Gruppe II ohne genug Ausgleich", () =>
    expect(v({ Deutsch: 3, Mathe: 4, Englisch: 4, Kunst: 5, Musik: 5 })).toBe(false));
  it("zwei 5er, einer in Gruppe I → nicht versetzt", () =>
    expect(v({ Deutsch: 5, Mathe: 2, Englisch: 2, Kunst: 5 })).toBe(false));
  it("drei 5er → nicht versetzt", () => expect(v({ Deutsch: 2, Mathe: 2, Kunst: 5, Musik: 5, Sport: 5 })).toBe(false));
  it("eine 6 → nicht versetzt", () => expect(v({ Deutsch: 2, Mathe: 2, Kunst: 6 })).toBe(false));
  it("fehlende Note → nur vorläufig (null)", () => expect(v({ Deutsch: 2, Mathe: null })).toBe(null));
  it("fehlende Note, aber schon sicher durchgefallen → false", () => expect(v({ Deutsch: 6, Mathe: null })).toBe(false));
});

describe("Versetzung neu (2026), § 45 Abs. 3", () => {
  const v = (g: Record<string, number | null>) => checksFor(s(8), subj(g)).checks[0].ok;
  it("zwei 5er sind erlaubt, auch ohne Ausgleich", () => expect(v({ Deutsch: 4, Mathe: 4, Englisch: 4, Kunst: 5, Musik: 5 })).toBe(true));
  it("drei 5er nicht", () => expect(v({ Deutsch: 4, Mathe: 4, Englisch: 4, Kunst: 5, Musik: 5, Sport: 5 })).toBe(false));
  it("5 in Deutsch nicht erlaubt", () => expect(v({ Deutsch: 5, Mathe: 1, Englisch: 1, Kunst: 4 })).toBe(false));
  it("5 in Mathe nicht erlaubt", () => expect(v({ Deutsch: 1, Mathe: 5, Englisch: 1 })).toBe(false));
  it("keine Fremdsprache >= 4 nicht erlaubt", () => expect(v({ Deutsch: 2, Mathe: 2, Englisch: 5, Franz: 5 })).toBe(false));
  it("eine Fremdsprache 5, die andere 3 reicht", () => expect(v({ Deutsch: 2, Mathe: 2, Englisch: 5, Franz: 3 })).toBe(true));
  it("6 nicht erlaubt", () => expect(v({ Deutsch: 2, Mathe: 2, Kunst: 6 })).toBe(false));
  it("liefert Verbesserungshinweise", () => {
    const c = checksFor(s(8), subj({ Deutsch: 4, Mathe: 5, Englisch: 4 })).checks[0];
    expect(c.ok).toBe(false);
    expect(c.hints.join(" ")).toContain("Mathe");
  });
});

describe("Ende Klasse 10 alt (2007)", () => {
  const c = (g: Record<string, number | null>) => checksFor(s(10), subj(g)).checks;
  it("Oberstufe: eine 5 in Kunst mit einer 3 ausgeglichen", () =>
    expect(c({ Deutsch: 3, Mathe: 4, Englisch: 4, Kunst: 5 })[0].ok).toBe(true));
  it("Oberstufe: eine 5 in Mathe nur durch Gruppe I ausgleichbar", () => {
    expect(c({ Deutsch: 4, Mathe: 5, Englisch: 4, Kunst: 2 })[0].ok).toBe(false);
    expect(c({ Deutsch: 3, Mathe: 5, Englisch: 4, Kunst: 4 })[0].ok).toBe(true);
  });
  it("Oberstufe: zwei 5er nicht", () => expect(c({ Deutsch: 2, Mathe: 2, Kunst: 5, Musik: 5 })[0].ok).toBe(false));
  it("MSA: zwei 5er mit zwei Ausgleichen", () => expect(c({ Deutsch: 3, Mathe: 3, Kunst: 5, Musik: 5 })[1].ok).toBe(true));
  it("MSA: zwei 5er ohne Ausgleich", () => expect(c({ Deutsch: 4, Mathe: 4, Kunst: 5, Musik: 5 })[1].ok).toBe(false));
});

describe("Ende Klasse 10 neu (2026)", () => {
  const c = (g: Record<string, number | null>) => checksFor(s(10, "2026/27", "neu"), subj(g)).checks;
  it("Oberstufe: drei Fächer Gruppe I mit 3, zwei aus D/M/FS", () =>
    expect(c({ Deutsch: 3, Mathe: 3, Englisch: 4, Bio: 3, Kunst: 4 })[0].ok).toBe(true));
  it("Oberstufe: nur ein Kernfach mit 3 reicht nicht", () =>
    expect(c({ Deutsch: 4, Mathe: 4, Englisch: 3, Franz: 3, Bio: 3 })[0].ok).toBe(false));
  it("Oberstufe: Deutsch + eine Fremdsprache zählen als zwei Kernfächer", () =>
    expect(c({ Deutsch: 3, Mathe: 4, Englisch: 4, Franz: 3, Bio: 3 })[0].ok).toBe(true));
  it("Oberstufe: weiteres Fach mit 5 reicht nicht", () =>
    expect(c({ Deutsch: 3, Mathe: 3, Englisch: 3, Kunst: 5 })[0].ok).toBe(false));
  it("MSA: alles mindestens 4", () => {
    expect(c({ Deutsch: 4, Mathe: 4, Kunst: 4 })[1].ok).toBe(true);
    expect(c({ Deutsch: 4, Mathe: 4, Kunst: 5 })[1].ok).toBe(false);
  });
});
