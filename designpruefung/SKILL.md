---
name: designpruefung
description: Use when asked to check a Figma screen design against the documented brand guidelines (colors, typography) in design-wiki/<marke>/design-rules.md ("Designpruefung", "Figma gegen Wiki pruefen", "Screendesign checken", "stimmt das Design mit den Vorgaben ueberein"). Posts pinned Figma comments for confirmed deviations after asking before posting anything destructive.
---

# Designpruefung: Figma gegen Wiki-Vorgaben

Prueft ein in Figma gebautes Screendesign gegen die im Design Wiki dokumentierten
Markenvorgaben (Farben, Typografie). Setzt die Expert-Wiki-Struktur voraus
(`design-wiki/<marke>/design-rules.md`, siehe `design-wiki/AGENTS.md` des
jeweiligen Projekts).

## Ablauf

1. **Aktive Figma-Datei identifizieren.** `figma_get_status` mit `probe:true`
   — welche Marke ist das? Gegen die im Projekt hinterlegte Markenliste
   abgleichen (z.B. `tools/figma-token-generator/config/brands.js`, falls im
   Projekt vorhanden). Bei Unklarheit nachfragen.

2. **Relevante Wiki-Vorgaben laden:**
   - `design-wiki/<marke>/design-rules.md` — verbindliche Farbwerte,
     Schriften, Schnitte, Groessen.
   - Fuer die aktuellen Token-Werte selbst nicht zusaetzlich eine separate
     Wiki-Datei lesen, sofern das Projekt Figma als alleinige Quelle der
     Wahrheit fuehrt — entweder direkt per Figma-Live-Abfrage (ohnehin
     Schritt 3) oder, falls aktuell genug, der zwischengespeicherte Rohdump
     unter `tools/figma-token-generator/raw/<marke>.json` (siehe Skill
     `figma-token-export`).
   - Bei Bedarf zusaetzlich die projekteigene Schriftmetrik-/Styleguide-Doku
     (z.B. `frontend-wiki/coding-styleguide.md`) fuer Kalibrierungs-Regeln je
     Marke.

3. **Figma-Daten auslesen:** Screenshot des zu pruefenden Screens
   (`figma_capture_screenshot` bzw. `figma_take_screenshot`), sowie konkrete
   Fuellfarben/Schriftstile der relevanten Nodes (`figma_get_component_for_development`
   oder `figma_execute` fuer gezielte Eigenschaften).

4. **Systematisch pruefen:**
   - Farben: Hex-Werte der Fills gegen `design-rules.md`.
   - Schriften: Font-Familie, Schnitt (Bold/Regular/…), Groesse gegen
     `design-rules.md`.
   - Token-Bindung: Ist die Farbe/Groesse an eine Variable gebunden (nicht
     hartkodiert)? Falls nicht: das ist fuer sich schon ein Befund.

5. **Wichtig — nicht jede Abweichung ist ein Fehler.** Vor der Meldung
   pruefen, ob das Projekt eine Abweichung bereits bewusst dokumentiert hat
   (z.B. im projekteigenen Styleguide oder im `log.md` der betroffenen
   Marke) — etwa bewusste Schriftmetrik-Kalibrierung zwischen Portalen bei
   gleich benannten Tokens, oder bewusst asymmetrische Abstaende. Nicht ohne
   Ruecksprache als Fehler markieren, wenn eine Dokumentation die Abweichung
   bereits als beabsichtigt festhaelt.

6. **Abweichungen als gepinnte Figma-Kommentare hinterlegen**
   (`figma_post_comment`, mit `node_id` gepinnt) — nur fuer tatsaechlich
   bestaetigte Abweichungen, keine Vermutungen ohne Beleg.

7. **Zusammenfassung ausgeben:** was wurde geprueft, was gefunden, welche
   Kommentare wurden gesetzt.
