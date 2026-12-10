---
name: farbsystem-ableiten
description: Use when a brand's design-rules.md holds only a handful of CD colours (typically the logo colours) and a usable colour system has to be derived from them — role assignment, shades, both colour modes, contrast verification against WCAG. Also use when an existing palette must be checked for AA conformance in light and dark mode. Produces values with documented provenance and reports conflicts instead of resolving them.
---

# Farbsystem aus CD-Werten ableiten

Markenhandbücher sind selten vollständig, und CD-Manuals sind meist auf Print
ausgelegt. Zwei Logofarben sind der Normalfall, kein Ausnahmefall. Dieses Skill
schließt die Lücke zwischen dem, was belegt ist, und dem, was ein Webauftritt
braucht — **ohne die Grenze zwischen beidem zu verwischen**.

Struktur und Benennung gibt der
[Token-Namensstandard](../../base-framework/standards/token-naming-standard.md)
vor (60/30/10-Rollenverteilung, Abstufungen, `color/base` und `color/map`).
Dieses Skill füllt ihn, es ändert ihn nicht.

## Grundregeln

1. **Herkunft je Wert ausweisen** — drei Kategorien, nicht zwei:
   **Quelle** (belegt, nur mit dem Auftraggeber änderbar), **abgeleitet**
   (regelbasiert hergeleitet, durch Neuableitung revidierbar, Regel steht dabei)
   und **gesetzt** (menschliche Entscheidung, meist dialogisch eingebracht).
   Gesetzte Werte brauchen **Zuschreibung: wer und wann** — ohne sie ist
   „durch den Designer bestimmt" so wenig überprüfbar wie eine Erfindung.
   Ohne diese Spalte weiß später niemand mehr, was verhandelbar ist — und
   genau daran scheitern solche Systeme.
2. **Rechnen, melden, nicht urteilen.** Wo Markentreue und Kontrast kollidieren,
   wird der Preis beider Wege beziffert und die Entscheidung dem Nutzer
   überlassen. Das ist dieselbe Regel wie beim Umgang mit externer Guidance.
3. **Nichts erfinden, was belegt sein müsste — erfragen statt wählen.** Eine
   fehlende Schriftfamilie wird nicht gewählt, sondern erfragt und als `gesetzt`
   mit Zuschreibung eingetragen. Ein eigener Vorschlag ist erlaubt, bleibt aber
   **Vorschlag**, bis er bestätigt ist; erst dann wird er `gesetzt` mit Namen
   und Datum. Zustandsfarben werden ebenso behandelt — als Setzung kenntlich,
   nicht als Ableitung getarnt.
4. **Nicht ins BaseFramework schreiben.** Ergebnisse gehören in die
   `design-rules.md` der Marke und ins `log.md` des Projekts.

## Ablauf

### 1. Bestand aufnehmen

`design-rules.md` der Marke und die Synthesen unter `quellen/<marke>/syntheses/`
lesen. Trennen: Was ist **belegt** (steht mit Wert in einer Quelle), was ist
**benannt, aber ohne Wert**, was **fehlt ganz**.

Häufiger Stolperstein: Die dominante Fläche — meist Weiß — ist oft **nirgends
belegt**. Sie wird aus Logovorgaben erschlossen („Variante mit Rahmen auf weissen
Flächen") und ist damit eine Ableitung, die 60 % der Fläche trägt. Entsprechend
kennzeichnen.

### 2. Rollen zuordnen (60/30/10)

Die belegten Farben den Rollen des Standards zuordnen: `primary` ist die
dominante Fläche, `secondary` die tragende Farbe für Text und Flächen,
`tertiary` der Akzent. Eine kräftige Signalfarbe aus dem Logo ist fast immer
`tertiary`, nicht `primary` — sie trägt 10 %, keine 60 %.

Im Dark Mode tauschen `primary` und `secondary` die Rollen. Die Werte liegen
nach Standard §1.1 in einem Zweig, der andere referenziert sie collection-intern.

### 3. Abstufungen nach Zweck ableiten, nicht nach Gefühl

Jede Abstufung bekommt einen **Verwendungszweck und daraus ein Kontrastziel**.
Das macht die Ableitung nachvollziehbar und prüfbar:

| Abstufung | Zweck | Ziel gegen die Trägerfläche |
|---|---|---|
| `darker-2` | Fließtext, hohe Lesbarkeit | ~12:1 |
| `darker-1` | Titel | ~9:1 |
| `default` | CD-Wert, unverändert | — |
| `lighter-1` | Rahmen, Trennlinien | ≥ 3:1 (WCAG 1.4.11), mit kleinem Puffer |
| `lighter-2` | dezente Fläche, dekorativ | ~1,15:1 |

Die Zielwerte sind Ausgangspunkte, keine Dogmen — aber jede Abweichung wird
begründet.

### 4. Beide Modi prüfen

Mit `kontrast.py` (liegt neben diesem Skill) rechnen. Light Mode ist meist
unauffällig; **die Konflikte sitzen fast immer im Dark Mode**, weil eine
Akzentfarbe, die auf Weiß trägt, auf dunkler Fläche durchfällt.

Geprüft wird gegen WCAG 2.2 AA: 4,5:1 für Fließtext, 3:1 für große Schrift und
für UI-Elemente/Nicht-Text-Kontraste.

### 5. Konflikte beziffern

Für jeden Durchfaller den Wert ausrechnen, der das Ziel gerade erreichen würde,
und beide Wege mit Preis in `design-rules.md` eintragen:

| Option | Umsetzung | Preis |
|---|---|---|
| Kontrast hat Vorrang | eigener Ton je Modus | weicht sichtbar vom CD ab |
| Markentreue hat Vorrang | CD-Wert in beiden Modi | nicht AA-konform; gehört in die Barrierefreiheitserklärung |

Ist Barrierefreiheit im Projekt als **gesetzliche** Rahmenbedingung formuliert
(oft der Fall, wenn eine Barrierefreiheitserklärung gefordert ist), ist das
keine reine Geschmacksentscheidung — darauf hinweisen, ohne sie zu treffen.

### 6. Zustandsfarben benennen, nicht ableiten

Positiv, Warnung, Fehler lassen sich aus einer Markenpalette nicht gewinnen.
Sie sind eine bewusste Setzung, stehen außerhalb der 60/30/10-Verteilung und
gehören laut Standard als Rohwert in `color/map` unter `state/<zustand>/…`.

Beim Nutzer erfragen. Ein eigener Vorschlag darf dabei stehen — Kontrastwerte
dafür kann dieses Skill rechnen —, aber er wird erst durch Bestätigung zu einem
`gesetzt`-Wert mit Namen und Datum. Unbestätigt bleibt er ein Vorschlag und
wird als solcher markiert.

### 7. Eintragen und protokollieren

- Palette mit **Herkunftsspalte** in `design-rules.md`: bei abgeleiteten Werten
  die Ableitungsregel, bei gesetzten Name und Datum.
- Kontrasttabelle für beide Modi daneben, damit die Prüfung nachvollziehbar bleibt.
- Offene Entscheidungen ausdrücklich als offen markieren und benennen, was sie blockieren.
- Eintrag im `log.md`: was abgeleitet wurde, nach welcher Regel, welcher Konflikt
  offen blieb. Abgeleitete Werte sind revidierbar — das muss auffindbar sein.

## Bekannte Fallstricke

- **Bisektion in die falsche Richtung.** Beim Abdunkeln steigt der Kontrast
  gegen eine helle Fläche, beim Aufhellen fällt er. Eine Suche, die nur eine
  Richtung annimmt, läuft ans falsche Ende und liefert Weiß oder den
  Ausgangswert zurück. `kontrast.py` behandelt das; bei eigenem Code daran denken.
- **Exakter Gleichstand wird als Durchfall gemeldet.** Ein Wert, der rechnerisch
  genau 3,00:1 trifft, kippt durch Rundung auf 8 Bit leicht darunter. Mit
  kleinem Puffer arbeiten statt exakt auf die Grenze zu zielen.
- **Die Annahme, der Konflikt liege im Light Mode.** Naheliegend, aber meist
  falsch: Eine Signalfarbe auf Weiß besteht AA häufig. Erst rechnen, dann reden.
- **Weiß stillschweigend als gegeben behandeln.** Es ist fast nie im CD belegt
  und trägt trotzdem den größten Flächenanteil.
- **Abgeleitete Werte ohne Kennzeichnung eintragen.** Der häufigste und
  folgenreichste Fehler — er macht Agenturvorschläge später ununterscheidbar
  von Markenvorgaben.
- **Eine gesetzte Angabe ohne Zuschreibung.** „Durch den Designer bestimmt"
  ohne Name und Datum ist für einen späteren Leser nicht von einer Erfindung
  zu unterscheiden — der Zweck der Spalte entfällt damit.
- **Einen Lead für einen Beleg halten.** Die in einem Quell-PDF eingebetteten
  Schriften (`pdffonts`) verraten oft die gesuchte Hausschrift, sind aber die
  Schriften *dieses Dokuments*, nicht zwingend die der Marke. Als Lead melden,
  bestätigen lassen, dann als `gesetzt` eintragen.
