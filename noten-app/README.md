# Noten – Notenrechner für das Gymnasium in Brandenburg

Eine kleine PWA (läuft im Browser, installierbar aufs Handy) mit:

- Noten eintragen mit **+ / −**, Klassenarbeit (25 %) und Sonstige (75 %) gewichtet
- Durchschnitt pro Fach, Zeugnisnote, Gesamt-Ø, Diagramme, Zielnoten
- **Versetzungs-Check** nach der Sek I-V Brandenburg – inkl. Ausgleich (Regelwerk 2007) bzw. neuer Regelung (2026)
- Was-wäre-wenn-Rechner („Welche Note brauche ich in der nächsten Arbeit?“)
- PIN-Sperre mit echter Verschlüsselung (PBKDF2 + AES-256-GCM), Export/Import als Backup
- Alle Daten bleiben **nur auf deinem Gerät** (IndexedDB), kein Server, keine Datenbank

## Regeln (Quellen)

| Regelwerk | Gilt für | Quelle |
|---|---|---|
| Sek I-V **2007** | Jahrgangsstufe 9 + 10 im Schuljahr 2026/27, Jg. 10 in 2027/28 (§ 59) | <https://bravors.brandenburg.de/verordnungen/sek_i_v_2007> |
| Sek I-V **2026** | alle anderen (z. B. Klasse 8 in 2026/27) | <https://bravors.brandenburg.de/verordnungen/sek_i_v> |
| Gewichtung 25 % Klassenarbeiten | Sek I | <https://bravors.brandenburg.de/verwaltungsvorschriften/vv_leistungsbewertung> |

Die App wählt das Regelwerk automatisch nach Klasse und Schuljahr (in den Einstellungen änderbar).
Sie ist eine Orientierung – entscheidend ist immer die Klassenkonferenz.

## Entwickeln

```bash
npm install
npm run dev      # lokaler Server
npm test         # Regel-, Noten- und Verschlüsselungstests
npm run build    # Produktions-Build nach dist/
```

## Deployment auf Cloudflare (noten.thoralf.me)

Die App ist eine statische Seite und läuft als Cloudflare **Worker mit Static Assets** (`wrangler.jsonc`).
`routes` bindet die Domain `noten.thoralf.me` automatisch (Custom Domain).

### Variante A – Git (empfohlen, deployt bei jedem Push)

1. Cloudflare Dashboard → **Workers & Pages → Create → Import a repository** → dieses GitHub-Repo wählen.
2. **Root directory:** `noten-app`
3. **Build command:** `npm run build`  ·  **Deploy command:** `npx wrangler deploy`
4. Speichern & deployen. Cloudflare legt den DNS-Eintrag für `noten.thoralf.me` selbst an,
   weil `thoralf.me` schon in deinem Cloudflare-Konto liegt.

### Variante B – direkt vom Rechner

```bash
cd noten-app
npm install
npx wrangler login
npm run deploy
```

### Danach

- `https://noten.thoralf.me` öffnen. Aufs Handy installieren: iPhone → Safari → Teilen → „Zum Home-Bildschirm“; Android → Chrome → „App installieren“.
- Daten liegen pro Gerät/Browser. Zum Umziehen: Einstellungen → **Exportieren**, am neuen Gerät **Importieren**.
