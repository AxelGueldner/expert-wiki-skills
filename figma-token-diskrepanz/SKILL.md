---
name: figma-token-diskrepanz
description: Use when asked to compare the LIVE Figma variable state for a brand against the previously cached local token dump from the last export run ("Token-Stand abgleichen", "Diskrepanz-Abgleich", "was hat sich in Figma geaendert", "letzten Export mit aktuellem Stand vergleichen"). Read-only against Figma and the wiki; the one side effect is archiving the previous raw dump before fetching a fresh one. Makes no changes to Figma, the generated CSS, or the wiki unless the user explicitly asks afterwards.
---

# Figma-Token-Diskrepanz-Abgleich

Vergleicht den aktuellen Live-Stand einer Figma-Variablen-Bibliothek gegen
den **zuletzt lokal gespeicherten Rohdump derselben Marke** aus einem
vorherigen Export-Lauf (Skill `figma-token-export`). Ergebnis ist ein
Bericht, keine Aenderung.

Setzt voraus, dass das Projekt Figma als alleinige Quelle der Wahrheit fuer
Token-Werte fuehrt (kein separat gepflegter Wiki-Snapshot) — in diesem Fall
ist der sinnvolle Vergleichspartner der **vorherige Rohdump derselben
Marke**, den `figma-token-export` bei jedem Lauf unter
`tools/figma-token-generator/raw/<brand>.json` ablegt. Fuehrt das Projekt
stattdessen einen aktiv gepflegten Wiki-Snapshot der Token-Werte, diesen
Skill entsprechend anpassen und gegen den Snapshot statt gegen den
vorherigen Rohdump vergleichen.

## Ablauf

1. **Verbindung + Marke bestaetigen.** `figma_get_status` mit `probe:true`.
   `currentFileName`/`currentFileKey` gegen die im Projekt hinterlegte
   Marken-Konfiguration abgleichen (siehe Skill `figma-token-export`,
   Schritt 1, fuer die Datei→Marke-Zuordnung, ueblicherweise
   `tools/figma-token-generator/config/brands.js`). Bei Unklarheit den
   Nutzer fragen, welche Marke gemeint ist.

2. **Vorherigen Rohdump sichern, BEVOR etwas Neues geholt wird.** Pruefen,
   ob `tools/figma-token-generator/raw/<brand>.json` bereits existiert:
   - Falls ja: nach `raw/<brand>.previous.json` kopieren (eine eventuell
     schon vorhandene `.previous.json` dabei ueberschreiben — gewollt, es
     gibt immer nur "den Stand vor diesem Lauf"). Das ist jetzt der
     Referenzpunkt fuer den Vergleich ("alter Stand").
   - Falls nein (erster Lauf fuer diese Marke ueberhaupt, oder Datei wurde
     zuvor geloescht): es gibt noch keinen Vergleichspartner — das in
     Schritt 6 so melden (kein Diff moeglich), den gleich geholten Stand
     einfach als neue Baseline ablegen.

3. **Frischen Stand holen — IMMER mit `refreshCache: true`.**
   `figma_get_variables` mit `format:"full"`, `verbosity:"full"`,
   `refreshCache: true` (ohne dieses Flag kann ein zwischenzeitlich
   gecachter, nicht mehr aktueller Stand zurueckkommen). Antwort als
   `tools/figma-token-generator/raw/<brand>.json` ablegen — das
   ueberschreibt die Datei aus Schritt 2 (gewollt: das ist jetzt der "neue
   Stand").

4. **Vergleich delegieren.** Beide Rohdateien sind fuer direktes Lesen im
   Hauptkontext meist zu gross — an einen `general`-Subagenten delegieren:
   - Dateipfade fuer `raw/<brand>.previous.json` (alt) und `raw/<brand>.json`
     (neu) uebergeben.
   - Auftrag: Collections/Modes auf beiden Seiten zaehlen und vergleichen;
     Variablen-NAMEN je Collection abgleichen (neu hinzugekommen, entfernt,
     unveraendert); fuer identisch benannte Variablen die Werte vergleichen,
     Alias-Ketten bis zum Hex-/px-Endwert aufloesen (projekteigene
     Faktor-Formel anwenden, wo noetig — z.B. dokumentiert in
     `frontend-wiki/token-naming-standard.md`).
   - Strukturierter Bericht: neue Tokens, entfernte Tokens, moegliche
     Umbenennungen (gleicher Wert unter neuem Pfad — Heuristik, keine
     Garantie), Wertaenderungen (alt → neu) bei unveraendertem Namen. Keine
     Bewertung ob Fehler oder Absicht — nur Fakten, das entscheidet der
     aufrufende Agent.

5. **Auffaelligkeiten manuell verifizieren**, bevor sie als Ergebnis
   gemeldet werden — Subagenten koennen bei tabellarischen Vergleichen
   Spalten verwechseln. Bei einem einzelnen verdaechtigen Fund: mit einem
   kurzen Snippet direkt gegen die beiden Rohdateien nachrechnen (Alias-Kette
   manuell aufloesen), bevor er in den finalen Bericht kommt.

6. **Bericht strukturiert ausgeben**: Zusammenfassung (Variablenzahl alt
   vs. neu), dann gruppiert nach Kategorie. Am Ende fragen, ob auf Basis der
   gefundenen Aenderungen ein neuer CSS-Export (Skill `figma-token-export`)
   laufen soll — nicht von selbst ausloesen.

## Kontext, den der Subagent normalerweise braucht

- Base/Map-Prinzip: `*/base` ist flach, `*/map` hat Modes (z.B.
  `light`/`dark`/`highlight` oder `sd`/`ld`) — siehe projekteigene
  Token-Namensstandard-Dokumentation (z.B.
  `frontend-wiki/token-naming-standard.md`).
- Ob Collection-Namen als Praefix im Figma-Variablennamen auftauchen (z.B.
  `color/map/default/title` statt `default/title`), ist projektabhaengig —
  betrifft in jedem Fall beide Seiten des Vergleichs gleichermassen (beide
  Rohdumps stammen aus derselben Figma-API), ist also kein
  Diskrepanz-Signal fuer sich.
- Falls das Projekt Faktor-Tokens verwendet (z.B. `dimension/<a>/<b>`,
  `typo/<a>/<b>`): deren Figma-Wert ist meist der fertig multiplizierte
  Pixelwert, nicht der Faktor selbst — projekteigene Dokumentation dazu
  konsultieren.
