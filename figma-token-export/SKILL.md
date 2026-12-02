---
name: figma-token-export
description: Use when asked to (re)generate the Figma tokens-to-CSS export for this project's design tokens ("Export anstossen", "Tokens generieren", "CSS Custom Properties generieren", "generiere mal", nach einer Figma-Token-Aenderung). Runs the project's `tools/figma-token-generator` against the Figma file currently connected via the Figma Desktop Bridge and writes brand CSS, a layout merge file, and textstyle mixins.
---

# Figma-Token-Export anstossen

Vollstaendige Architektur-Spezifikation: projekteigene
`frontend-wiki/tokens-pipeline.md` (Pfad kann je Projekt leicht abweichen).
CLI-Referenz: `tools/figma-token-generator/README.md`. Dieses Skill fasst
nur den praktischen Ablauf zusammen.

## Ablauf

1. **Verbindung pruefen.** `figma_get_status` mit `probe:true` aufrufen.
   Prueft `currentFileName`/`currentFileKey` gegen die im Projekt hinterlegte
   Marke — die jeweils aktuelle, vollstaendige Marke→fileKey-Zuordnung steht
   in `tools/figma-token-generator/config/brands.js` **dieses Projekts**,
   nicht in diesem Skill (sie aendert sich pro Projekt und sobald neue
   Marken dazukommen).

   Ist die falsche Datei aktiv oder die Bridge nicht verbunden: den Nutzer
   bitten, die Figma Desktop Bridge in der richtigen Datei zu oeffnen
   (Plugins → Development → Figma Desktop Bridge → Run), dann erneut
   pruefen.

2. **Variablen holen — IMMER mit `refreshCache: true`.** `figma_get_variables`
   mit `format: "full"`, `verbosity: "full"`, `refreshCache: true` aufrufen.
   Ohne `refreshCache` kann ein zwischenzeitlich gecachter Stand
   zurueckkommen, der frische Figma-Aenderungen (z.B. Umbenennungen) nicht
   zeigt.

3. **Rohdaten ablegen.** Die Tool-Antwort wird bei grossen Dateien in eine
   separate Datei ausgelagert ("Full output saved to: ..."). Diese Datei
   nach `tools/figma-token-generator/raw/<brand>.json` kopieren, wobei
   `<brand>` einer der Keys aus `config/brands.js` ist (siehe Schritt 1).

4. **`fileKey` nachtragen, falls leer** (z.B. bei einer neu hinzukommenden
   Marke). In `tools/figma-token-generator/config/brands.js` nachsehen, ob
   der `fileKey` fuer diese Marke noch ein TODO-Platzhalter bzw. gar kein
   Eintrag ist — falls ja, Eintrag anlegen/befuellen mit dem
   `currentFileKey` aus Schritt 1.

5. **Generator laufen lassen** (im Verzeichnis `tools/figma-token-generator/`):

   **5a. Pro Marke** (innerhalb der Schritte-1-4-Schleife, sobald deren
   `raw/<brand>.json` vorliegt):

   ```bash
   node bin/generate.js --brand <brand> --in ./raw/<brand>.json
   node bin/generate-textstyles.js --brand <brand> --in ./raw/<brand>.json
   ```

   Die zweite Zeile erzeugt nur die Einzelmarken-Debug-Ausgabe
   (`output/brand/<brand>/_textstyles.debug.scss`, ohne
   Multi-Brand-Weichen) — fuer die produktive Datei siehe 5b.

   **5b. Einmalig, NACHDEM fuer ALLE im Projekt konfigurierten Marken
   `raw/<brand>.json` vorliegt** (nicht pro Marke wiederholen):

   ```bash
   node bin/generate-layout.js
   node bin/generate-textstyles.js
   ```

   Beide ohne `--brand`/`--in`: `generate-layout.js` laedt automatisch
   `raw/<brand>.json` fuer jede in `config/brands.js` hinterlegte Marke
   (bricht mit Fehler ab, falls eine noch fehlt — deshalb erst NACH
   Schritt 5a fuer alle Marken ausfuehren) und schreibt den
   markenunabhaengigen Layout-Layer sowie das `colorMode-highlight()`-Mixin;
   `generate-textstyles.js` (ohne `--brand`) erzeugt analog die produktive,
   gemeinsame `_textstyles.generated.scss` mit den noetigen
   Multi-Brand-Weichen. Welche Marke dabei als Source-of-Truth fuer
   Tokennamen/Sass-Defaults dient, legt `config/brands.js`
   (`layout.sourceOfTruthBrand`) fest, nicht dieser Skill — `color/map`-
   Tokens, die nur in einzelnen anderen Marken existieren, werden trotzdem
   mit erfasst (Vereinigungsmenge ueber alle Marken, siehe
   `tokens-pipeline.md`).

6. **Konsolen-Output pruefen.** Erwartete, unkritische Meldungen:
   - `Uebersprungen (fontstyle, ...)`: `fontstyle/base`/`fontstyle/map`
     werden nie generiert (siehe `tokens-pipeline.md`).
   - `Uebersprungen (Blacklist, ...)`: siehe `config/token-blacklist.js`
     dieses Projekts fuer die aktuell gueltige Liste.

   Jede Zeile mit `WARNUNG` (unaufloesbare Lineheight-Verhaeltnisse, nicht
   zuordenbare Font-Familien, fehlende size/map-Werte) genauer pruefen,
   bevor das Ergebnis als fertig gemeldet wird.

7. **Stichprobe.** Ein bis zwei generierte Werte gegen den soeben geholten
   Rohdump `raw/<brand>.json` gegenchecken (z.B. Akzentfarbe in
   `color.base.css`, ein Textstil-Mixin in `_textstyles.generated.scss`) —
   das prueft, ob der Generator die Figma-Rohdaten korrekt in CSS
   uebersetzt hat (Alias-Aufloesung, Faktor-Rechnung). Fuehrt das Projekt
   Figma als alleinige Quelle der Wahrheit, gibt es keine separate
   Wiki-Referenzdatei mit Token-Werten zum Gegenchecken.

8. **Ergebnis melden.** Kurz zusammenfassen, was geschrieben wurde (Pfade
   unter `output/`) und ob Warnungen aufgetreten sind. `output/` und
   `raw/*.json` NICHT von dir aus wieder loeschen, ausser der Nutzer bittet
   explizit darum.

## Bekannte Fallstricke

- Gecachte `figma_get_variables`-Antworten (siehe Schritt 2).
- Truncated Tool-Ausgaben: nie versuchen, die rohe (evtl. abgeschnittene)
  Chat-Antwort direkt zu parsen — immer die "Full output saved to"-Datei
  verwenden.
- `--in`/`--out`-Pfade werden relativ zum aktuellen Arbeitsverzeichnis
  aufgeloest (nicht relativ zu `bin/`) — beim Aufruf aus
  `tools/figma-token-generator/` also `./raw/<brand>.json`, nicht
  `raw/<brand>.json` ohne `./` (beides funktioniert, aber `./` ist
  eindeutig).
