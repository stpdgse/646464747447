import { describe, expect, it } from "vitest";
import { averageOf, formatGrade, gradeValue, parseGrade, roundGrade, worstGradeNeeded } from "../src/lib/grades";

describe("Noten mit Tendenz", () => {
  it("2+ ist besser als 2, 2- schlechter", () => {
    expect(gradeValue(2, 1, 0.3)).toBeCloseTo(1.7);
    expect(gradeValue(2, 0, 0.3)).toBe(2);
    expect(gradeValue(2, -1, 0.3)).toBeCloseTo(2.3);
  });
  it("1+ und 6- werden begrenzt", () => {
    expect(gradeValue(1, 1, 0.3)).toBe(1);
    expect(gradeValue(6, -1, 0.3)).toBe(6);
  });
  it("parst Eingaben", () => {
    expect(parseGrade("3-")).toEqual({ base: 3, tend: -1 });
    expect(parseGrade("2+")).toEqual({ base: 2, tend: 1 });
    expect(parseGrade("4")).toEqual({ base: 4, tend: 0 });
    expect(parseGrade("7")).toBeNull();
    expect(formatGrade(3, -1)).toBe("3−");
  });
});

describe("Durchschnitt und Rundung", () => {
  it("gewichtet 25 % Klassenarbeiten / 75 % Sonstige", () => {
    const { avg } = averageOf(
      [
        { base: 4, tend: 0, category: "KA" },
        { base: 2, tend: 0, category: "SO" },
      ],
      0.25,
      0.3
    );
    expect(avg).toBeCloseTo(2.5);
  });
  it("nutzt nur die vorhandene Kategorie", () => {
    expect(averageOf([{ base: 3, tend: 0, category: "SO" }], 0.25, 0.3).avg).toBe(3);
    expect(averageOf([], 0.25, 0.3).avg).toBeNull();
  });
  it("rundet x,5 zur schlechteren Note", () => {
    expect(roundGrade(2.5)).toBe(3);
    expect(roundGrade(2.49)).toBe(2);
    expect(roundGrade(4.5)).toBe(5);
  });
});

describe("Was-wäre-wenn", () => {
  it("findet die schlechteste noch ausreichende Note", () => {
    const existing = [
      { base: 4, tend: 0 as const, category: "SO" as const },
      { base: 4, tend: 0 as const, category: "SO" as const },
    ];
    // Ziel: Zeugnisnote höchstens 4 → (4+4+x)/3 < 4,5 → x < 5,5 → 5 reicht, 5- (5,3) ebenfalls, 6+ (5,7) nicht
    const r = worstGradeNeeded(existing, "SO", 1, 4, 0.25, 0.3);
    expect(r).not.toBeNull();
    expect(r).not.toBe("any");
    expect(r).toEqual({ base: 5, tend: -1 });
  });
  it("meldet unmöglich, wenn auch 1+ nicht reicht", () => {
    const existing = Array.from({ length: 6 }, () => ({ base: 6, tend: 0 as const, category: "SO" as const }));
    expect(worstGradeNeeded(existing, "SO", 1, 3, 0.25, 0.3)).toBeNull();
  });
  it("meldet egal, wenn jede Note reicht", () => {
    const existing = Array.from({ length: 6 }, () => ({ base: 1, tend: 0 as const, category: "SO" as const }));
    expect(worstGradeNeeded(existing, "SO", 1, 4, 0.25, 0.3)).toBe("any");
  });
});
