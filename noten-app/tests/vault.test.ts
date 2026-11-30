import "fake-indexeddb/auto";
import { beforeEach, describe, expect, it } from "vitest";
import { Vault, WrongPinError, validateImport } from "../src/lib/vault";
import { defaultState } from "../src/lib/defaults";

beforeEach(async () => {
  await new Vault().wipe();
});

describe("Vault", () => {
  it("speichert und lädt ohne PIN", async () => {
    const v = new Vault();
    const first = await v.init();
    expect(first.locked).toBe(false);
    const st = defaultState();
    st.settings.klasse = 10;
    await v.save(st);
    const again = await new Vault().init();
    expect(again.state?.settings.klasse).toBe(10);
  });

  it("verschlüsselt mit PIN und entsperrt nur mit richtiger PIN", async () => {
    const v = new Vault();
    await v.init();
    const st = defaultState();
    st.entries.push({ id: "e1", subjectId: st.subjects[0].id, base: 2, tend: 1, category: "KA", date: "2026-11-01" });
    await v.setPin("123456", st);

    const v2 = new Vault();
    const r = await v2.init();
    expect(r.locked).toBe(true);
    expect(r.state).toBeNull();
    await expect(v2.unlock("000000")).rejects.toBeInstanceOf(WrongPinError);
    const back = await v2.unlock("123456");
    expect(back.entries).toHaveLength(1);
    expect(back.entries[0].base).toBe(2);
  });

  it("speichert verschlüsselt nicht im Klartext", async () => {
    const v = new Vault();
    await v.init();
    const st = defaultState();
    st.subjects[0].name = "GEHEIMFACH";
    await v.setPin("4711", st);
    const { get } = await import("idb-keyval");
    const raw = await get("state-v1");
    expect(JSON.stringify(raw)).not.toContain("GEHEIMFACH");
    expect(raw).toHaveProperty("iv");
  });

  it("PIN entfernen macht wieder lesbar", async () => {
    const v = new Vault();
    await v.init();
    const st = defaultState();
    await v.setPin("1234", st);
    await v.removePin(st);
    const r = await new Vault().init();
    expect(r.locked).toBe(false);
    expect(r.state?.subjects.length).toBe(st.subjects.length);
  });

  it("validateImport lehnt Müll ab", () => {
    expect(() => validateImport(null)).toThrow();
    expect(() => validateImport({ subjects: [], entries: [{ subjectId: "x", base: 9 }] })).toThrow();
    expect(validateImport(defaultState()).subjects.length).toBeGreaterThan(0);
  });
});
