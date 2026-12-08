#!/usr/bin/env python3
"""
Ableitung eines Farbsystems aus wenigen CD-Werten, mit WCAG-Kontrastpruefung.

Aufruf:  python3 kontrast.py
Vorher:  die Werte im Block KONFIGURATION anpassen.

Rechnet Kontrastverhaeltnisse nach WCAG 2.x (relative Luminanz, sRGB) und
leitet Abstufungen so ab, dass sie ein vorgegebenes Kontrastziel treffen.
Entscheidet nichts - gibt Zahlen aus.
"""

# ---------------- KONFIGURATION ----------------
TRAEGER   = "#FFFFFF"   # dominante Flaeche im Light Mode (oft NICHT im CD belegt!)
SEKUNDAER = "#808080"   # tragende Sekundaerfarbe aus dem CD
AKZENT    = "#C00000"   # Akzentfarbe aus dem CD

# Abstufungen: Name, Richtung (dunkler|heller), Kontrastziel gegen TRAEGER, Zweck
ABSTUFUNGEN = [
    ("darker-2",  "dunkler", 12.0, "Fliesstext, hohe Lesbarkeit"),
    ("darker-1",  "dunkler",  9.0, "Titel"),
    ("default",   None,      None, "CD-Wert, unveraendert"),
    ("lighter-1", "heller",   3.2, "Rahmen/Trennlinien (WCAG 1.4.11, mit Puffer)"),
    ("lighter-2", "heller",  1.15, "dezente Flaeche, rein dekorativ"),
]

# Rollen: Name, Kontrastziel (4.5 Text, 3.0 grosse Schrift/UI)
ROLLEN = [("text", 4.5), ("title", 4.5), ("border", 3.0), ("link", 4.5), ("icon", 3.0)]
# -----------------------------------------------

def hex2rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def rgb2hex(c): return '#%02X%02X%02X' % tuple(max(0, min(255, round(v))) for v in c)

def _lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def luminanz(rgb):
    r, g, b = (_lin(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def kontrast(a, b):
    la, lb = luminanz(a), luminanz(b)
    if la < lb: la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)

def mische(c1, c2, t): return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(3))

def suche(basis, richtung, ziel, gegen):
    """Bisektion auf dem Mischanteil. Richtungsunabhaengig: beim Aufhellen
    FAELLT der Kontrast gegen eine helle Flaeche, beim Abdunkeln steigt er.
    Wird das nicht beruecksichtigt, laeuft die Suche ans falsche Ende."""
    f = lambda t: kontrast(mische(basis, richtung, t), gegen)
    a, b = f(0.0), f(1.0)
    if not (min(a, b) <= ziel <= max(a, b)):
        return None  # Ziel auf dieser Achse nicht erreichbar
    steigend = b > a
    lo, hi = 0.0, 1.0
    for _ in range(60):
        m = (lo + hi) / 2
        if (f(m) < ziel) == steigend: lo = m
        else: hi = m
    return mische(basis, richtung, (lo + hi) / 2)

def pruefe(farbe, flaeche, ziel):
    k = kontrast(farbe, flaeche)
    # Toleranz gegen Rundung auf 8 Bit - exakter Gleichstand ist kein Durchfall
    return k, "ok" if k >= ziel - 0.01 else "FAELLT DURCH"

def main():
    WEISS, SCHWARZ = (255, 255, 255), (0, 0, 0)
    traeger, sek, akz = hex2rgb(TRAEGER), hex2rgb(SEKUNDAER), hex2rgb(AKZENT)

    print("=== Belegte CD-Werte ===")
    for n, c in (("sekundaer", sek), ("akzent", akz)):
        print(f"  {n:10s} {rgb2hex(c)}   gegen Traeger {kontrast(c, traeger):5.2f}:1")
    print(f"  traeger    {rgb2hex(traeger)}   <- pruefen, ob wirklich belegt oder abgeleitet\n")

    print("=== Abgeleitete Abstufungen ===")
    stufen = {}
    for name, richtung, ziel, zweck in ABSTUFUNGEN:
        if ziel is None:
            c = sek
        else:
            c = suche(sek, SCHWARZ if richtung == "dunkler" else WEISS, ziel, traeger)
            if c is None:
                print(f"  {name:10s} NICHT ERREICHBAR (Ziel {ziel}:1) - Zweck pruefen")
                continue
        stufen[name] = c
        print(f"  secondary/{name:10s} {rgb2hex(c)}  {kontrast(c, traeger):6.2f}:1  - {zweck}")

    dunkel = stufen.get("darker-2", sek)
    zuordnung = {"text": stufen.get("darker-2"), "title": stufen.get("darker-1"),
                 "border": stufen.get("lighter-1"), "link": akz, "icon": akz}

    print(f"\n=== Light Mode (Flaeche {rgb2hex(traeger)}) ===")
    for rolle, ziel in ROLLEN:
        f = zuordnung.get(rolle)
        if f is None: continue
        k, urteil = pruefe(f, traeger, ziel)
        print(f"  {rolle:8s} {rgb2hex(f):8s} {k:6.2f}:1  Ziel {ziel}  {urteil}")

    print(f"\n=== Dark Mode (Flaeche {rgb2hex(dunkel)}) ===")
    dark_zuordnung = dict(zuordnung); dark_zuordnung["text"] = traeger; dark_zuordnung["title"] = traeger
    konflikte = []
    for rolle, ziel in ROLLEN:
        f = dark_zuordnung.get(rolle)
        if f is None: continue
        k, urteil = pruefe(f, dunkel, ziel)
        print(f"  {rolle:8s} {rgb2hex(f):8s} {k:6.2f}:1  Ziel {ziel}  {urteil}")
        if urteil != "ok": konflikte.append((rolle, f, ziel))

    if konflikte:
        print("\n=== Konflikte - Preis beziffern, nicht entscheiden ===")
        for rolle, f, ziel in konflikte:
            noetig = suche(f, WEISS, ziel, dunkel) or suche(f, SCHWARZ, ziel, dunkel)
            if noetig:
                print(f"  {rolle}: {rgb2hex(f)} -> {rgb2hex(noetig)} ({kontrast(noetig, dunkel):.2f}:1) "
                      f"noetig fuer Ziel {ziel}:1")
            else:
                print(f"  {rolle}: Ziel {ziel}:1 auf dieser Flaeche nicht erreichbar")
        print("\n  Diese Werte weichen sichtbar vom CD ab. Beide Wege (Kontrast vs. Markentreue)")
        print("  mit Preis in design-rules.md eintragen und die Entscheidung dem Nutzer ueberlassen.")

if __name__ == "__main__":
    main()
