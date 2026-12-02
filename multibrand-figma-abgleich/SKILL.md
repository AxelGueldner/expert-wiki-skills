---
name: multibrand-figma-abgleich
description: Use when asked whether the Figma variable STRUCTURE/NAMES are consistent across a project's multiple brand libraries, compared against the project's source-of-truth brand file ("stabil", "synchron", "Struktur-Abgleich", "vergleiche die Marken", "sind die Variablen zwischen den Marken gleich geblieben"). Checks collections, modes, and variable NAMES against the source-of-truth brand — NOT primarily values (value differences between brands are usually intentional).
---

# Struktur-Abgleich mehrerer Figma-Marken-Libraries

Prueft, ob die Variablenstruktur (Collections, Modes, Tokennamen) zwischen
der Source-of-Truth-Marke eines Projekts (siehe
`tools/figma-token-generator/config/brands.js`, Feld
`layout.sourceOfTruthBrand`) und den uebrigen Marken-Libraries desselben
Projekts noch deckungsgleich ist. Anders als beim Diskrepanz-Abgleich
(siehe Skill `figma-token-diskrepanz`, dort geht es um den zeitlichen
Verlauf einer einzelnen Marke) geht es hier um den **Quervergleich mehrerer
Marken auf einen Blick** — primaer um Struktur, nicht um konkrete Werte:
abweichende Farbwerte zwischen Marken sind normal (jede Marke hat ihr
eigenes CD), abweichende **Tokennamen oder fehlende/zusaetzliche Tokens**
sind es meist nicht (Source-of-Truth-Prinzip, siehe projekteigene
`frontend-wiki/token-naming-standard.md`).

## Ablauf

1. **Alle relevanten Dateien identifizieren.** `figma_list_open_files`
   aufrufen, um zu sehen, welche Figma-Dateien aktuell per Desktop Bridge
   verbunden sind. Falls eine benoetigte Marke nicht offen ist: den Nutzer
   bitten, die Bridge dort ebenfalls zu starten (oder nacheinander
   durcharbeiten und zwischendurch zum Wechseln auffordern).

2. **Pro Marke Variablen holen.** Fuer jede zu vergleichende Datei:
   `figma_navigate` (falls mehrere Dateien verbunden sind und gezielt eine
   davon angesprochen werden soll), dann `figma_get_variables` mit
   `refreshCache: true`, `format:"full"`, `verbosity:"full"`. Jede Antwort
   als `tools/figma-token-generator/raw/<brand>.json` ablegen (Marken-Keys
   siehe `config/brands.js` im selben Verzeichnis — die dort als
   `sourceOfTruthBrand` hinterlegte Marke ist die Referenz).

3. **Vergleich delegieren.** An einen `general`-Subagenten: die
   Rohdaten-Dateipfade fuer die Source-of-Truth-Marke und die zu
   pruefende(n) Marke(n) uebergeben. Auftrag:
   - Collection-Namen und Mode-Namen je Collection vergleichen (sollten
     identisch sein — welche Collections/Modes das Projekt verwendet, steht
     in dessen `frontend-wiki/token-naming-standard.md`).
   - Die Menge der Variablen-NAMEN (semantischer Pfad, Collection-Praefix
     ignorieren) je Collection vergleichen — NICHT die Werte.
   - Bericht: Tokens, die in der Source-of-Truth-Marke existieren aber in
     Marke X fehlen; Tokens, die nur in Marke X existieren (koennen
     bewusste markenspezifische Erweiterungen sein); Gesamtzahl-Differenz
     je Collection.

4. **Bekannte, akzeptierte Strukturabweichungen nicht als Fehler werten** —
   vorher in `design-wiki/<marke>/design-rules.md` bzw.
   `design-wiki/<marke>/log.md` nachsehen, ob eine gefundene Abweichung dort
   schon als bewusst dokumentiert ist, bevor sie gemeldet wird. Dieser Skill
   fuehrt bewusst **keine** eigene Liste projektspezifischer Ausnahmen — die
   lebt im Design Wiki des jeweiligen Projekts, nicht im Skill, sonst
   veraltet sie unbemerkt.

5. **Bericht ausgeben**, gruppiert nach Marke und Kategorie (fehlend /
   zusaetzlich / Namensabweichung). Keine Aenderung an Figma oder Wiki ohne
   expliziten Auftrag — bei echten, noch nicht dokumentierten
   Strukturabweichungen den Nutzer fragen, ob das absichtlich war oder
   nachgezogen werden soll.
