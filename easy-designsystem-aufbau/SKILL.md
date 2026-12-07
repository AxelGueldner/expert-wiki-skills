---
name: easy-designsystem-aufbau
description: Use when asked to build, complete or bring a brand's Figma file up to the Easy-Designsystem token structure ("Tokensystem anlegen", "Easy-Designsystem aufsetzen", "Marke auf unseren Tokenstandard bringen", "Variablen-Collections anlegen", for a new brand file or one that is only partly tokenised). Reads the brand constraints from the project's design-wiki and writes variable collections, modes, aliases and text styles into Figma via the Desktop Bridge.
---

# Easy-Designsystem in Figma aufbauen

Dieses Skill **setzt den Namensstandard um, es definiert ihn nicht**. Verbindliche
Quelle ist `base-framework/standards/token-naming-standard.md` im Projekt
(BaseFramework-Submodule). Bei jedem Widerspruch zwischen diesem Skill und dem
Standard gilt der Standard — und der Widerspruch gehört gemeldet, nicht
stillschweigend aufgelöst.

Gegenrichtung (Figma → CSS) macht das Skill `figma-token-export`. Dieses hier
baut das System in Figma überhaupt erst auf.

## Grundregeln

1. **Keine Werte erfinden.** Jeder Hex-Code, jede Schriftfamilie, jeder Basiswert
   kommt aus der `design-rules.md` der Marke oder vom Nutzer. Fehlt etwas, wird
   gefragt und als offener Punkt vermerkt — nie geschätzt, nie aus einer anderen
   Marke übernommen.
2. **Nichts überschreiben.** Bestehende Tokens werden gelesen und gemeldet, nicht
   ersetzt. Abweichungen zum Standard werden als Befund berichtet; ob umbenannt
   wird, entscheidet der Nutzer (Umbenennungen sind Breaking Changes, Standard §1.5).
3. **`map` aliast `base`.** In einer `*/map`-Collection steht im Regelfall kein
   Rohwert, sondern eine Referenz auf ein Primitiv. Komponenten werden später nur
   an `map` gebunden, nie direkt an `base` (Standard §1.1). Ausnahme: Funktions-
   und Zustandsfarben ohne Grundlage in der Markenpalette — die stehen als
   Rohwert in `color/map` und bekommen erst dann ein Primitiv, wenn derselbe Wert
   an mehr als einer Stelle gebraucht wird (Standard §2.1, „Funktions- und
   Zustandsfarben").
4. **Collection-Präfix gehört in den Variablennamen.** Eine Variable in der
   Collection `color/base` heißt `color/base/...`, nicht nur `.../...`
   (Standard §1.2a). Das wird leicht vergessen und bricht den Generator.

## Ablauf

### 1. Verbindung und Zieldatei prüfen

`figma_get_status` mit `probe:true`. Ist die Bridge nicht verbunden: Nutzer bitten,
die Zieldatei in Figma Desktop zu öffnen und dort Plugins → Development →
Figma Desktop Bridge → Run.

`currentFileKey` gegen die Marke→fileKey-Zuordnung in
`tools/figma-token-generator/config/brands.js` **dieses Projekts** prüfen. Ist die
Marke dort noch nicht eingetragen (neue Marke), das zunächst mit dem Nutzer klären —
nicht ungefragt eintragen.

### 2. Variablen-Toolset aktivieren

`figma_enable_toolsets` mit `["variables"]`. Danach stehen u.a.
`figma_create_variable_collection`, `figma_create_variable`,
`figma_batch_create_variables`, `figma_add_mode`, `figma_update_variable` und
`figma_setup_design_tokens` bereit.

Listet der Client diese Tools nicht einzeln auf, laufen sie über
`figma_call({ tool, arguments })`. **Ausnahme:** `figma_import_tokens`,
`figma_export_tokens`, `figma_delete_*` und `figma_reset_variable_override`
lassen sich nicht über `figma_call` aufrufen — stehen sie nicht direkt zur
Verfügung, entfällt der Import-Weg und es wird über die Create-Tools gebaut.

### 3. Ist-Stand aufnehmen

`figma_get_variables` mit `format: "summary"` und **`refreshCache: true`**
(ohne Refresh kann ein veralteter Cache zurückkommen). Daraus bestimmen:

- Welche der sechs Collections existieren bereits (`color/base`, `color/map`,
  `size/base`, `size/map`, `fontstyle/base`, `fontstyle/map`)?
- Welche Modes haben die vorhandenen `*/map`-Collections?
- Welche Tokens weichen vom Namensstandard ab?

Ergebnis dem Nutzer als kurze Lagebeschreibung melden (leer / teilbestückt /
vollständig, plus Abweichungen) **bevor** geschrieben wird. Bei einer bereits
bestückten Datei vor dem Schreiben bestätigen lassen, was ergänzt werden soll.

### 4. Markenvorgaben lesen

Aus `design-wiki/<marke>/design-rules.md` des Projekts:

| Gebraucht für | Woher |
|---|---|
| `color/base` | Farbtabellen der Marke (Grund- und Akzentfarben, Hex) |
| `color/map` | Anwendungsregeln (welche Farbe ist Fläche, Text, Titel, Rahmen, Icon, Link) |
| `fontstyle/base` | Schriftfamilien und -schnitte |
| `fontstyle/map` | Rollenzuordnung (Titel, Fließtext, Auszeichnung) |
| `size/base` | Basiswerte `dimension/base` und `typo/base` |
| `size/map` | Layout Constraints (Abstände, Grid) |

Typische Lücke: „Layout Constraints" ist in vielen `design-rules.md` noch offen —
dann fehlen die Basiswerte für `size/base`. Diese beim Nutzer erfragen (ein
Zahlenwert je Basis genügt, der Rest ergibt sich aus der Faktor-Logik des
Standards §2.2) und die Antwort anschließend in `design-rules.md` nachtragen,
damit sie beim nächsten Mal dokumentiert ist.

### 5. Collections und Modes anlegen

Pro Familie zwei Collections. Modes gemäß Standard §2.1–2.3:

| Collection | Modes |
|---|---|
| `color/base` | ein Mode (Figma-interner Name egal, nicht dokumentieren) |
| `color/map` | `light`, `dark`, `highlight` |
| `size/base` | ein Mode |
| `size/map` | `sd`, `ld` |
| `fontstyle/base` | ein Mode |
| `fontstyle/map` | `default`, `highlight`, `info` |

In `*/base`-Collections **keine zusätzlichen Modes anlegen** — sie sind per
Definition flach.

### 6. Primitive füllen (`*/base`)

Farben als Hex aus den Markenvorgaben, Größen nach der Faktor-Logik
(`dimension/<Zehner>/<Einer>`, `typo/<Zehner>/<Einer>` × Basiswert),
Schriftschnitte als `<Schriftfamilie>/<Schnitt>`.

Für größere Mengen `figma_batch_create_variables` statt vieler Einzelaufrufe.

### 7. Semantik füllen (`*/map`)

Rollen anlegen und je Mode auf ein Primitiv aliasen. Rollen-Suffixe ausschließlich
aus dem Glossar der jeweiligen Familie (Standard §2.1 für Color, §2.2 für Size).
Braucht die Marke eine Rolle, die es im Glossar nicht gibt: **erst den Standard
erweitern lassen** (Standard §1.3 und Teil 3), nicht im Tokennamen improvisieren.

Nicht jede Komponente braucht jedes Property — Lücken sind zulässig und kein
Fehler (Standard §1.4).

### 8. Text Styles anlegen

Figma Text Styles, deren Eigenschaften an Variablen gebunden sind — so wirken
Mode-Wechsel auch auf Texte. Gebunden werden **genau drei Felder**:

| Feld | Gebunden an | Typ |
|---|---|---|
| `fontSize` | `size/map/<kontext>/<rolle>/fontsize` | FLOAT |
| `lineHeight` | `size/map/<kontext>/<rolle>/lineheight` | FLOAT |
| `fontStyle` | `fontstyle/map/<mode-familie>/<rolle>` | STRING |

`fontFamily` und `letterSpacing` bleiben literal — die Schriftfamilie steckt
bereits im Namen des `fontstyle/base`-Primitivs und wird nicht separat gebunden.

Für Text Styles gibt es im Variablen-Toolset **kein eigenes Tool**; sie werden
über `figma_execute` mit der Figma Plugin API angelegt und gebunden.

**Bindung immer über `figma_execute` prüfen, nicht über `figma_get_text_styles`.**
Letzteres liefert nur die aufgelösten Literalwerte und zeigt nicht, ob dahinter
eine Variable steht — ein Style ohne jede Bindung sieht dort identisch aus wie
ein korrekt gebundener. Belastbar ist nur ein Blick auf `boundVariables`:

```js
const styles = await figma.getLocalTextStylesAsync();
return styles.map(s => ({ name: s.name, bound: Object.keys(s.boundVariables || {}) }));
```

Nach dem ersten angelegten Style sofort so prüfen, erst dann die übrigen anlegen.

### 9. Verifizieren

- `figma_get_variables` erneut mit `refreshCache: true`: Sind alle sechs
  Collections da, haben die `map`-Collections die richtigen Modes, aliasen alle
  `map`-Einträge auf Primitive (keine Rohwerte)?
- Stichprobe: zwei bis drei Werte gegen die `design-rules.md` gegenlesen.
- Wenn das Projekt den Token-Export nutzt: einen Testlauf des Skills
  `figma-token-export` für diese Marke anstoßen. Läuft der Generator ohne
  `WARNUNG` durch, passt die Struktur zu dem, was das Frontend erwartet — das ist
  die belastbarste Probe.

### 10. Dokumentieren

- Im `log.md` der Marke (`design-wiki/<marke>/log.md`) festhalten, was angelegt
  wurde, und jede Entscheidung, die nicht aus `design-rules.md` kam (z.B. vom
  Nutzer genannte Basiswerte).
- Offene Punkte, die beim Lesen der Markenvorgaben aufgefallen sind, in
  `design-rules.md` unter „Offene Punkte" ergänzen statt sie nur im Chat zu nennen.
- Im Standard selbst (`base-framework/`) wird **nichts** geändert — ein
  BaseFramework-Repo gehört nicht einem Projekt.

## Bekannte Fallstricke

- **`figma_bind_tokens` legt niemals Tokens an.** Es bindet nur an bereits
  existierende Variablen. Ein unbekannter Name schlägt fehl — dann fehlt das
  Token, und das ist zu melden, nicht durch einen Rohwert zu ersetzen.
- **Gecachte Variablen-Antworten**: ohne `refreshCache: true` kann ein Stand
  zurückkommen, der gerade geschriebene Änderungen nicht zeigt.
- **Collection-Präfix** im Variablennamen vergessen (siehe Grundregel 4).
- **Rohwerte in `*/map`**: funktioniert in Figma, bricht aber die Alias-Auflösung
  des Generators und verfehlt den Zweck der Zweistufigkeit.
- **Marke mit bestehenden Tokens**: Verlockung, „schnell geradezuziehen".
  Umbenennungen sind Breaking Changes (Standard §1.5) und brauchen eine
  Entscheidung des Nutzers plus Protokoll.
- **Text Style ohne Gegenstück in `fontstyle/map`**: Ein Style kann nur gebunden
  werden, wenn die passende Rolle als Variable existiert. Fehlt sie, bleibt der
  Schriftschnitt literal — das ist zu melden und mit dem Nutzer zu klären
  (Rolle ergänzen oder Style bewusst ungebunden lassen), nicht stillschweigend
  zu übergehen.
- **Scheinbar vollständige Styles**: Dass ein Style existiert und richtig
  aussieht, heißt nicht, dass er gebunden ist (siehe Schritt 8). Teilbindungen —
  Größe gebunden, Schriftschnitt literal — sind der häufigste Fall und fallen
  visuell nicht auf.
