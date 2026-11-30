/**
 * Lokaler Speicher (IndexedDB) mit optionaler PIN-Verschlüsselung.
 * Mit PIN: PBKDF2-SHA256 (600 000 Runden) → AES-GCM-256. Ohne PIN: Klartext im Browser.
 * Es verlässt nie ein Byte das Gerät.
 */
import { del, get, set } from "idb-keyval";
import type { AppState } from "./types";
import { defaultState } from "./defaults";

const K_STATE = "state-v1";
const K_META = "meta-v1";
const ITER = 600_000;

interface Meta {
  encrypted: boolean;
  salt?: ArrayBuffer;
}
interface Sealed {
  iv: ArrayBuffer;
  data: ArrayBuffer;
}

const enc = new TextEncoder();
const dec = new TextDecoder();

async function deriveKey(pin: string, salt: ArrayBuffer): Promise<CryptoKey> {
  const base = await crypto.subtle.importKey("raw", enc.encode(pin), "PBKDF2", false, ["deriveKey"]);
  return crypto.subtle.deriveKey(
    { name: "PBKDF2", salt, iterations: ITER, hash: "SHA-256" },
    base,
    { name: "AES-GCM", length: 256 },
    false,
    ["encrypt", "decrypt"]
  );
}

async function seal(key: CryptoKey, state: AppState): Promise<Sealed> {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const data = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, key, enc.encode(JSON.stringify(state)));
  return { iv: iv.buffer as ArrayBuffer, data };
}

async function unseal(key: CryptoKey, sealed: Sealed): Promise<AppState> {
  const buf = await crypto.subtle.decrypt({ name: "AES-GCM", iv: sealed.iv }, key, sealed.data);
  return JSON.parse(dec.decode(buf)) as AppState;
}

export class WrongPinError extends Error {
  constructor() {
    super("Falsche PIN");
  }
}

export class Vault {
  private key: CryptoKey | null = null;
  private meta: Meta = { encrypted: false };

  async init(): Promise<{ locked: boolean; state: AppState | null }> {
    this.meta = (await get<Meta>(K_META)) ?? { encrypted: false };
    if (this.meta.encrypted) return { locked: true, state: null };
    const stored = await get<AppState>(K_STATE);
    return { locked: false, state: migrate(stored ?? defaultState()) };
  }

  get hasPin(): boolean {
    return this.meta.encrypted;
  }

  async unlock(pin: string): Promise<AppState> {
    if (!this.meta.encrypted || !this.meta.salt) throw new Error("Nicht gesperrt");
    const key = await deriveKey(pin, this.meta.salt);
    const sealed = await get<Sealed>(K_STATE);
    if (!sealed) throw new Error("Keine Daten gefunden");
    try {
      const state = await unseal(key, sealed);
      this.key = key;
      return migrate(state);
    } catch {
      throw new WrongPinError();
    }
  }

  lock(): void {
    this.key = null;
  }

  async save(state: AppState): Promise<void> {
    if (this.meta.encrypted) {
      if (!this.key) return; // gesperrt → nichts schreiben
      await set(K_STATE, await seal(this.key, state));
    } else {
      await set(K_STATE, state);
    }
  }

  async setPin(pin: string, state: AppState): Promise<void> {
    const salt = crypto.getRandomValues(new Uint8Array(16)).buffer as ArrayBuffer;
    this.key = await deriveKey(pin, salt);
    this.meta = { encrypted: true, salt };
    await set(K_META, this.meta);
    await set(K_STATE, await seal(this.key, state));
  }

  async removePin(state: AppState): Promise<void> {
    this.key = null;
    this.meta = { encrypted: false };
    await set(K_META, this.meta);
    await set(K_STATE, state);
  }

  async wipe(): Promise<void> {
    this.key = null;
    this.meta = { encrypted: false };
    await del(K_STATE);
    await del(K_META);
  }
}

/** Alte/fehlende Felder auffüllen. */
export function migrate(s: Partial<AppState>): AppState {
  const d = defaultState();
  return {
    version: 1,
    subjects: Array.isArray(s.subjects) ? s.subjects : d.subjects,
    entries: Array.isArray(s.entries) ? s.entries : [],
    settings: { ...d.settings, ...(s.settings ?? {}) },
  };
}

export function validateImport(raw: unknown): AppState {
  if (!raw || typeof raw !== "object") throw new Error("Keine gültige Sicherungsdatei.");
  const o = raw as Partial<AppState>;
  if (!Array.isArray(o.subjects) || !Array.isArray(o.entries)) throw new Error("Die Datei enthält keine Fächer/Noten.");
  for (const e of o.entries) {
    if (typeof e.subjectId !== "string" || typeof e.base !== "number" || e.base < 1 || e.base > 6) throw new Error("Eine Note in der Datei ist ungültig.");
  }
  return migrate(o);
}
