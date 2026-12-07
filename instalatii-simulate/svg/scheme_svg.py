#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =====================================================================
#  figuri.py - schemele si diagramele lectiei, desenate direct in SVG (editabile in Inkscape:
#  straturile "Conductoare", "Aparate", "Texte"; fiecare aparat este un grup cu eticheta lui).
#  Diagramele in timp sunt calculate cu modelele din instalatii_simulate.py, deci arata exact
#  ce vede elevul in instalatia simulata.
#      python figuri.py      ->  dosarul svg/
# =====================================================================
import math
import os
import random
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "simulator"))
import instalatii_simulate as S

N, GRI, ALB = "#16202b", "#6b7b8c", "#ffffff"
A1, A2, A3, RO = "#1f6fd1", "#d9822b", "#1a8a4a", "#cf3030"


class Desen:
    def __init__(self, w, h, titlu):
        self.w, self.h, self.titlu = w, h, titlu
        self.s = {"Conductoare": [], "Aparate": [], "Texte": []}

    def lin(self, pct, cul=N, gr=0.5, strat="Conductoare", linie=""):
        d = "M" + " L".join("%.2f,%.2f" % p for p in pct)
        self.s[strat].append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round"%s/>' % (
            d, cul, gr, ' stroke-dasharray="%s"' % linie if linie else ""))

    def nod(self, x, y):
        self.s["Conductoare"].append('<circle cx="%.2f" cy="%.2f" r="0.9" fill="%s"/>' % (x, y, N))

    def txt(self, x, y, t, m=3.2, anc="start", gros=False, cul=N, strat="Texte", rot=None):
        self.s[strat].append(self.t(x, y, t, m, anc, gros, cul, rot))

    @staticmethod
    def t(x, y, t, m=3.2, anc="start", gros=False, cul=N, rot=None):
        m = max(2.7, m * 1.15)      # texte mai mari: se citesc si pe telefon, si pe hartie
        return '<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="%s"%s fill="%s"%s>%s</text>' % (
            x, y, m, anc, ' font-weight="bold"' if gros else "", cul, ' transform="rotate(%s %.2f %.2f)"' % (rot, x, y) if rot else "", escape(t))

    def ap(self, nume, bucati):
        self.s["Aparate"].append('<g id="%s">%s</g>' % (nume, "".join(bucati)))

    @staticmethod
    def p(d, cul=N, gr=0.5, fond="none"):
        return '<path d="%s" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round"/>' % (d, fond, cul, gr)

    @staticmethod
    def dr(x, y, w, h, cul=N, gr=0.5, fond=ALB, rx=0):
        return '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="%s" stroke="%s" stroke-width="%.2f"/>' % (x, y, w, h, rx, fond, cul, gr)

    @staticmethod
    def cerc(x, y, r, cul=N, gr=0.5, fond=ALB):
        return '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s" stroke="%s" stroke-width="%.2f"/>' % (x, y, r, fond, cul, gr)

    # ---- simboluri: un pol vertical ocupa 12 unitati, de la y la y+12
    def pol(self, x, y, fel):
        b = [self.p("M%.2f,%.2f L%.2f,%.2f M%.2f,%.2f L%.2f,%.2f M%.2f,%.2f L%.2f,%.2f" % (x, y, x, y + 3, x, y + 9, x - 3.2, y + 3.4, x, y + 9, x, y + 12))]
        if fel == "contactor":
            b.append(self.p("M%.2f,%.2f a1.1,1.1 0 0 1 2.2,0" % (x - 1.1, y + 3)))                    # semicercul contactorului
        elif fel == "intreruptor":
            b.append(self.p("M%.2f,%.2f l2,2 M%.2f,%.2f l-2,2" % (x - 1, y + 2, x + 1, y + 2)))         # crucea intreruptorului automat
        return b

    def trei_poli(self, nume, xs, y, fel, eticheta, xe=None):
        b = []
        for x in xs:
            b += self.pol(x, y, fel)
        b.append(self.p("M%.2f,%.2f L%.2f,%.2f" % (xs[0] - 1.6, y + 6.2, xs[-1] - 1.6, y + 6.2), gr=0.3, cul=GRI).replace("/>", ' stroke-dasharray="1.2,1"/>'))
        b.append(self.t(xe if xe is not None else xs[-1] + 4, y + 7.2, eticheta, 3.4, gros=True))
        self.ap(nume, b)

    def svg(self):
        o = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" viewBox="0 0 %d %d" width="%dmm" height="%dmm" '
             'font-family="DejaVu Sans, Arial, sans-serif" role="img" aria-label="%s">' % (self.w, self.h, self.w, self.h, escape(self.titlu)),
             '<rect width="%d" height="%d" fill="#ffffff"/>' % (self.w, self.h)]
        for strat in ("Conductoare", "Aparate", "Texte"):
            o.append('<g inkscape:groupmode="layer" inkscape:label="%s">' % strat)
            o += self.s[strat]
            o.append("</g>")
        o.append("</svg>")
        return "\n".join(o)


# ===================================================================== schema de forta stea-triunghi
def fig_stea():
    d = Desen(200, 150, "Schema de forță a pornirii stea-triunghi")
    xs, xd, xy = (30, 38, 46), (100, 108, 116), (150, 158, 166)
    for x, n in zip(xs, ("L1", "L2", "L3")):
        d.txt(x, 8, n, 3.2, "middle", True)
        d.lin([(x, 10), (x, 20)]); d.lin([(x, 32), (x, 54)]); d.lin([(x, 66), (x, 74)]); d.lin([(x, 86), (x, 98)])
    d.trei_poli("Q1", xs, 20, "intreruptor", "Q1", 50)
    d.txt(50, 31.5, "întreruptor automat", 2.6, cul=GRI)
    d.trei_poli("KL", xs, 54, "contactor", "KL", 50)
    d.txt(50, 65.5, "contactor de linie", 2.6, cul=GRI)
    d.ap("F1", [d.dr(25, 74, 26, 12)] + [d.p("M%.2f,74 l0,3.5 l2.4,0 l0,5 l-2.4,0 l0,3.5" % x) for x in xs] + [d.t(54, 81, "F1", 3.4, gros=True), d.t(54, 85, "releu termic", 2.6, cul=GRI)])
    # ramura spre KD
    for x, xk, y in zip(xs, xd, (40, 43, 46)):
        d.nod(x, y); d.lin([(x, y), (xk, y), (xk, 54)])
    d.trei_poli("KD", xd, 54, "contactor", "KD", 120)
    d.txt(120, 65.5, "contactor", 2.6, cul=GRI); d.txt(120, 69, "de triunghi", 2.6, cul=GRI)
    d.trei_poli("KY", xy, 54, "contactor", "KY", 170)
    d.txt(170, 65.5, "contactor", 2.6, cul=GRI); d.txt(170, 69, "de stea", 2.6, cul=GRI)
    d.lin([(xy[0], 54), (xy[0], 48), (xy[2], 48), (xy[2], 54)]); d.lin([(xy[1], 54), (xy[1], 48)]); d.nod(xy[1], 48)
    d.txt(158, 45, "punctul de stea", 2.6, "middle", cul=GRI)
    # motorul cu cele sase borne
    d.ap("M1", [d.dr(20, 98, 36, 26, rx=2), d.cerc(38, 112.6, 6.6), d.t(38, 112.4, "M", 3.6, "middle", True), d.t(38, 116.6, "3~", 2.6, "middle")]
         + [d.t(x, 102.4, n, 2.5, "middle") for x, n in zip(xs, ("U1", "V1", "W1"))] + [d.t(x, 122.6, n, 2.5, "middle") for x, n in zip(xs, ("W2", "U2", "V2"))]
         + [d.t(8, 108, "M1", 3.4, gros=True), d.t(2, 113, "15 kW", 2.6, cul=GRI), d.t(2, 117, "400 V Δ", 2.6, cul=GRI), d.t(2, 121, "29 A", 2.6, cul=GRI)])
    for x, xk, xst, y in zip(xs, xd, xy, (128, 132, 136)):
        d.lin([(x, 124), (x, y), (xst, y), (xst, 66)]); d.lin([(xk, 66), (xk, y)]); d.nod(xk, y)
    d.txt(2, 142, "Stea: KL + KY închise (W2, U2, V2 legate împreună).   Triunghi: KL + KD închise (U1 cu W2, V1 cu U2, W1 cu V2).", 2.7, cul=GRI)
    d.txt(2, 147, "KD și KY nu se închid niciodată împreună: ar fi scurtcircuit între faze.", 2.7, gros=True, cul=RO)
    return d


# ===================================================================== diagrame in timp
def grafic(titlu, panouri, w=200, hp=44, tmax=None, xlab="timp [s]"):
    PAS = 18
    """panouri = [(eticheta_y, ymax, [(nume, culoare, [(t, y)...], linie)], [gradatii_y])]"""
    d = Desen(w, 16 + (hp + PAS) * len(panouri) - PAS + 11, titlu)
    x0, x1 = 22, w - 6
    for k, (ety, ymax, serii, grad) in enumerate(panouri):
        y1 = 16 + (hp + PAS) * k + hp
        y0 = y1 - hp
        sx = lambda t: x0 + (x1 - x0) * t / tmax
        sy = lambda v: y1 - hp * v / ymax
        for g in grad:
            d.lin([(x0, sy(g)), (x1, sy(g))], "#d5dde6", 0.25); d.txt(x0 - 1.5, sy(g) + 1, ("%g" % g).replace(".", ","), 2.6, "end", cul=GRI)
        n = next(q for q in (6, 5, 4, 8, 10) if tmax / q in (1, 2, 4, 5, 8, 10, 20, 25, 30, 50))
        for j in range(n + 1):
            t = tmax * j / n
            d.lin([(sx(t), y1), (sx(t), y1 + 1.2)], GRI, 0.3); d.txt(sx(t), y1 + 4.6, "%g" % t, 2.6, "middle", cul=GRI)
        d.lin([(x0, y0), (x0, y1), (x1, y1)], N, 0.4)
        d.txt(x0, y0 - 7.4, ety, 2.9, gros=True)
        xl = x0
        for nume, cul, pct, linie in serii:
            d.lin([(sx(t), sy(max(0, min(ymax, v)))) for t, v in pct], cul, 0.7, "Aparate", linie)
            d.lin([(xl, y0 - 3.2), (xl + 6, y0 - 3.2)], cul, 0.9, "Aparate", linie); d.txt(xl + 7.5, y0 - 2.2, nume, 2.7)
            xl += 12 + 1.55 * len(nume)
    d.txt((x0 + x1) / 2, d.h - 1.6, xlab, 2.8, "middle", cul=GRI)
    return d


def ruleaza(ap, durata, pas_esantion, chei, inainte=None):
    out, t, n = {k: [] for k in chei}, 0.0, max(1, int(round(pas_esantion / ap.pas_s)))
    j = 0
    while t < durata - 1e-9:
        if inainte:
            inainte(ap, t)
        ap.ceas += ap.pas_s; ap.pas(ap.pas_s); t += ap.pas_s; j += 1
        if j % n == 0:
            for k in chei:
                out[k].append((t, float(ap.v[k])))
    return out


def fig_pornire():
    a = S.Stea(); a.v["pornire"] = 1; ra = ruleaza(a, 16, 0.04, ["cur", "tur"])
    b = S.Stea(); b.v["tstea"] = 0; b.v["pornire"] = 1; rb = ruleaza(b, 16, 0.04, ["cur", "tur"])
    return grafic("Curentul și turația la pornire", [
        ("Curent [A]", 220, [("pornire stea-triunghi", A1, ra["cur"], ""), ("pornire directă", RO, rb["cur"], "2.2,1.4")], [0, 29, 68, 101, 203]),
        ("Turație [rot/min]", 1500, [("pornire stea-triunghi", A1, ra["tur"], ""), ("pornire directă", RO, rb["tur"], "2.2,1.4")], [0, 500, 1000, 1445])], tmax=16), a.v["varf"]


def fig_aar_timp():
    random.seed(4)
    a = S.Aar()

    def ev(ap, t):
        ap.v["cade"] = 1 if 10 <= t < 70 else 0
    r = ruleaza(a, 180, 0.2, ["ur", "ug", "k1", "k2", "alim"], ev)
    tr = lambda s, baza: [(t, baza + 0.8 * v) for t, v in s]
    return grafic("Anclanșarea automată a rezervei: desfășurarea în timp", [
        ("Tensiune [V]", 450, [("rețea", A1, r["ur"], ""), ("grup electrogen", A2, r["ug"], "")], [0, 230, 400]),
        ("Contactoare și consumatori (sus = închis / alimentat)", 4, [("K1 rețea", A1, tr(r["k1"], 2.9), ""), ("K2 grup", A2, tr(r["k2"], 1.6), ""),
                                                                        ("consumatori", A3, tr(r["alim"], 0.3), "")], [])], tmax=180, hp=38)


def fig_pompe_timp():
    random.seed(11)
    a = S.Pompe()
    r = ruleaza(a, 2400, 2, ["niv", "m1", "m2"])
    tr = lambda s, baza: [(t / 60, baza + 0.8 * v) for t, v in s]
    return grafic("Stația de pompare: nivelul și pompele în timp", [
        ("Nivel [cm]", 300, [("nivel în bazin", A1, [(t / 60, v) for t, v in r["niv"]], "")], [0, 60, 160, 220, 270]),
        ("Pompe (sus = merge)", 2.6, [("pompa 1", A2, tr(r["m1"], 1.5), ""), ("pompa 2", A3, tr(r["m2"], 0.3), "")], [])], tmax=40, hp=36, xlab="timp [min]")


def fig_cub():
    d = grafic("Legea cubului la ventilator", [
        ("Mărimi raportate la valoarea de la 50 Hz [%]", 100, [("debit Q ~ n", A1, [(f, 100 * f / 50) for f in range(0, 51)], ""),
                                                                 ("presiune Δp ~ n²", A2, [(f, 100 * (f / 50) ** 2) for f in range(0, 51)], ""),
                                                                 ("putere P ~ n³", RO, [(f, 100 * (f / 50) ** 3) for f in range(0, 51)], "")], [0, 25, 50, 75, 100])],
               tmax=50, hp=62, xlab="frecvența f1 [Hz]")
    x = 22 + (200 - 6 - 22) * 34 / 50
    d.lin([(x, 16), (x, 78)], GRI, 0.3, "Aparate", "1.2,1")
    d.txt(x - 1.5, 24, "34 Hz", 2.7, "end", cul=GRI)
    for v, c in ((68, A1), (46.2, A2), (31.4, RO)):
        y = 78 - 62 * v / 100
        d.s["Aparate"].append(Desen.cerc(x, y, 1.1, c, 0.4, c)); d.txt(x + 2, y + 1, ("%.0f %%" % v), 2.6, cul=c, gros=True)
    return d


# ===================================================================== AAR, schema monofilara
def mono(d, x, y0, y1):
    d.lin([(x, y0), (x, y1)])


def bare3(d, x, y):
    for k in (-1.4, 0, 1.4):
        d.lin([(x - 1.8, y + k + 1.2), (x + 1.8, y + k - 1.2)], N, 0.35)


def fig_aar():
    d = Desen(200, 126, "Schema monofilară a anclanșării automate a rezervei")
    xr, xg = 60, 140
    d.ap("retea", [d.p("M%d,10 l-7,0 M%d,10 l7,0 M%d,6 l0,8" % (xr, xr, xr), gr=0.6), d.t(xr, 4.2, "Rețea 3×400/230 V", 3.2, "middle", True)])
    d.ap("G1", [d.cerc(xg, 14, 8), d.t(xg, 13.5, "G", 4.2, "middle", True), d.t(xg, 18, "3~", 3, "middle"),
                d.t(xg + 11, 12, "G1 grup electrogen", 3.2, gros=True), d.t(xg + 11, 16.5, "20 kVA, 400 V, 50 Hz", 2.7, cul=GRI)])
    for x, q, k, et in ((xr, "Q1", "K1", "contactor de rețea"), (xg, "Q2", "K2", "contactor de grup")):
        mono(d, x, 14 if x == xr else 22, 30); bare3(d, x, 26)
        d.ap(q, d.pol(x, 30, "intreruptor") + [d.t(x + 4, 37.5, q, 3.4, gros=True)])
        mono(d, x, 42, 52)
        d.ap(k, d.pol(x, 52, "contactor") + [d.t(x + 4, 59.5, k, 3.4, gros=True), d.t(x + 4, 63.5, et, 2.6, cul=GRI)])
        mono(d, x, 64, 86)
    d.lin([(40, 86), (160, 86)], N, 1.2)
    d.txt(162, 85, "bara", 2.7, cul=GRI); d.txt(162, 89.5, "consumatorilor", 2.7, cul=GRI)
    # interblocarea
    d.lin([(xr, 69.5), (xg, 69.5)], RO, 0.45, "Aparate", "1.6,1.1")
    d.txt(100, 75, "interblocare electrică și mecanică:", 2.7, "middle", cul=RO, gros=True); d.txt(100, 79.5, "K1 și K2 niciodată închise împreună", 2.7, "middle", cul=RO, gros=True)
    for x, n in ((62, "consumatori"), (100, "consumatori"), (138, "consumatori")):
        mono(d, x, 86, 100); d.s["Aparate"].append(Desen.p("M%d,100 l-2.2,-4.4 l4.4,0 z" % x, fond=N))
        d.txt(x, 105, n, 2.6, "middle", cul=GRI)
    # automatul AAR
    d.ap("AAR", [d.dr(84, 28, 32, 22, rx=1.5, fond="#eef3fb"), d.t(100, 37, "AAR", 4, "middle", True), d.t(100, 42, "supraveghează U,", 2.5, "middle", cul=GRI), d.t(100, 45.8, "comandă G1, K1, K2", 2.5, "middle", cul=GRI)])
    d.lin([(xr, 24), (84, 34)], A1, 0.35, "Aparate", "1.2,1"); d.lin([(xg, 24), (116, 34)], A1, 0.35, "Aparate", "1.2,1")
    d.lin([(84, 46), (xr + 4, 56)], A1, 0.35, "Aparate", "1.2,1"); d.lin([(116, 46), (xg - 4, 56)], A1, 0.35, "Aparate", "1.2,1")
    d.txt(100, 116, "Liniile întrerupte albastre: măsurarea tensiunilor și comenzile automatului.", 2.7, "middle", cul=GRI)
    d.txt(100, 121, "Semnul cu trei liniuțe arată că linia desenată reprezintă trei faze.", 2.7, "middle", cul=GRI)
    return d


# ===================================================================== triunghiul puterilor si bateria
def fig_triunghi():
    d = Desen(200, 96, "Triunghiul puterilor înainte și după compensare")
    P, q1, q2, sc = 50.0, 44.1, 16.4, 1.55
    x0, y0 = 22, 80
    xp = x0 + P * sc
    d.lin([(x0, y0), (xp, y0)], A3, 1.0, "Aparate"); d.txt((x0 + xp) / 2, y0 + 5, "P = 50 kW", 3.2, "middle", True, A3)
    d.lin([(xp, y0), (xp, y0 - q1 * sc)], RO, 0.5, "Aparate", "1.8,1.2")
    d.lin([(x0, y0), (xp, y0 - q1 * sc)], RO, 0.9, "Aparate"); d.txt(x0 + 24, y0 - 31, "S1 = 66,7 kVA", 3.1, gros=True, cul=RO, rot=-41.4)
    d.lin([(x0, y0), (xp, y0 - q2 * sc)], A1, 0.9, "Aparate"); d.txt(x0 + 36, y0 - 14.5, "S2 = 52,6 kVA", 3.1, gros=True, cul=A1, rot=-18.2)
    d.lin([(xp + 0.02, y0), (xp + 0.02, y0 - q2 * sc)], A1, 1.0, "Aparate")
    d.txt(xp + 3, y0 - 10, "Q2 = 16,4 kvar", 3.1, gros=True, cul=A1)
    d.txt(xp + 3, y0 - 6, "rămâne luată din rețea", 2.6, cul=GRI)
    d.lin([(xp + 34, y0 - q2 * sc), (xp + 34, y0 - q1 * sc)], A2, 1.0, "Aparate")
    d.lin([(xp, y0 - q1 * sc), (xp + 36, y0 - q1 * sc)], GRI, 0.25, "Aparate", "1,1"); d.lin([(xp, y0 - q2 * sc), (xp + 36, y0 - q2 * sc)], GRI, 0.25, "Aparate", "1,1")
    d.txt(xp + 37, y0 - 45, "QC = 27,7 kvar", 3.1, gros=True, cul=A2); d.txt(xp + 37, y0 - 41, "dată de baterie", 2.6, cul=GRI)
    d.txt(xp, y0 - 71.5, "Q1 = 44,1 kvar (fără baterie)", 3.1, "middle", True, RO)
    d.txt(x0 + 15, y0 - 7.6, "φ1", 3.2, cul=RO, gros=True); d.txt(x0 + 25, y0 - 2.4, "φ2", 3.2, cul=A1, gros=True)
    d.txt(100, 93, "cos φ1 = 0,75  →  cos φ2 = 0,95;   curentul pe fază scade de la 96,2 A la 76,0 A", 3, "middle")
    return d


def fig_baterie():
    d = Desen(200, 112, "Schema monofilară a bateriei de condensatoare în trepte")
    d.txt(8, 9, "de la transformator / rețea", 2.7, cul=GRI)
    d.lin([(30, 12), (30, 22)]); bare3(d, 30, 16)
    d.ap("TC", [d.cerc(30, 25, 3.2, fond="none"), d.t(25, 24.5, "TC", 3.2, "end", True), d.t(25, 28.5, "transformator", 2.5, "end", cul=GRI), d.t(25, 32, "de curent", 2.5, "end", cul=GRI)])
    d.lin([(30, 28), (30, 38)])
    d.lin([(14, 38), (192, 38)], N, 1.2); d.txt(170, 35.5, "bara tabloului", 2.7, cul=GRI)
    d.lin([(14, 38), (14, 52)]); d.s["Aparate"].append(Desen.p("M14,52 l-2.2,-4.4 l4.4,0 z", fond=N)); d.txt(8, 57, "receptoare", 2.6, cul=GRI)
    d.ap("regulator", [d.dr(46, 8, 56, 20, rx=1.5, fond="#eef3fb"), d.t(74, 16, "Regulator", 3.4, "middle", True), d.t(74, 20.5, "de factor de putere", 2.7, "middle"), d.t(74, 25, "măsoară U și I, comandă treptele", 2.4, "middle", cul=GRI)])
    d.lin([(33.2, 25), (41, 25), (41, 18), (46, 18)], A1, 0.35, "Aparate", "1.2,1")
    for k, x in enumerate((70, 100, 130)):
        d.nod(x, 38); d.lin([(x, 38), (x, 44)])
        d.ap("F%d" % (k + 1), [d.dr(x - 1.6, 44, 3.2, 8), d.p("M%d,44 l0,8" % x), d.t(x + 3.5, 49.5, "F%d" % (k + 1), 3, gros=True)])
        d.lin([(x, 52), (x, 58)])
        d.ap("K%d" % (k + 1), d.pol(x, 58, "contactor") + [d.t(x + 3.5, 65.5, "K%d" % (k + 1), 3, gros=True)])
        d.lin([(x, 70), (x, 80)])
        d.ap("C%d" % (k + 1), [d.p("M%d,80 l-5,0 M%d,80 l5,0 M%d,83 l-5,0 M%d,83 l5,0" % (x, x, x, x), gr=0.8), d.t(x + 7, 83, "C%d" % (k + 1), 3, gros=True), d.t(x + 7, 87, "10 kvar", 2.5, cul=GRI),
                                 d.dr(x - 9.5, 77.5, 3, 8, gr=0.35), d.p("M%d,80 L%.1f,77.5 M%d,83 L%.1f,85.5" % (x - 5, x - 8, x - 5, x - 8), gr=0.35)])
        d.lin([(x, 83), (x, 92)]); d.lin([(x - 4, 92), (x + 4, 92)], N, 0.6); d.lin([(x - 2.4, 93.6), (x + 2.4, 93.6)], N, 0.5); d.lin([(x - 0.9, 95.2), (x + 0.9, 95.2)], N, 0.4)
        d.lin([(64 + k * 10, 28), (64 + k * 10, 31 + (2 - k) * 1.6), (x - 9, 31 + (2 - k) * 1.6), (x - 9, 63), (x - 3.8, 63)], A1, 0.3, "Aparate", "1.2,1")
    d.txt(152, 66, "… până la 6 trepte", 3, cul=GRI)
    d.txt(100, 103, "Fiecare treaptă: siguranțe, contactor, condensator trifazat cu rezistențe de descărcare (dreptunghiul mic).", 2.7, "middle", cul=GRI)
    d.txt(100, 108, "Simbolul de sub condensator arată legătura la punctul comun; în realitate condensatoarele treptei sunt legate în triunghi.", 2.5, "middle", cul=GRI)
    return d


# ===================================================================== statia de pompare
def fig_bazin():
    d = Desen(200, 104, "Bazinul stației de pompare și nivelurile de comandă")
    x0, x1, yb, hs = 34, 108, 92, 0.26                       # 300 cm -> 78 unitati
    y = lambda cm: yb - cm * hs
    d.ap("bazin", [d.p("M%d,%.1f L%d,%d L%d,%d L%d,%.1f" % (x0, y(310), x0, yb, x1, yb, x1, y(310)), gr=1.2),
                   d.dr(x0 + 0.6, y(120), x1 - x0 - 1.2, 120 * hs - 0.6, cul="none", gr=0, fond="#cfe3f7")])
    d.lin([(x0, y(120)), (x1, y(120))], A1, 0.6, "Aparate")
    for cm, et, c in ((60, "60 cm   oprire", A3), (160, "160 cm  pornește pompa care este la rând", A1), (220, "220 cm  pornește și a doua pompă", A2), (270, "270 cm  plutitor de nivel înalt: alarmă", RO)):
        d.lin([(x0 - 4, y(cm)), (x1 + 4, y(cm))], c, 0.4, "Aparate", "2,1.2"); d.txt(x1 + 6, y(cm) + 1.1, et, 2.8, cul=c, gros=True)
    for k, x in enumerate((50, 80)):
        d.ap("P%d" % (k + 1), [d.dr(x - 6, yb - 13, 12, 12, rx=1.5, fond="#f3f5f8"), d.cerc(x, yb - 7, 4), d.t(x, yb - 5.9, "P%d" % (k + 1), 3, "middle", True)])
        d.lin([(x + 4, yb - 13), (x + 4, y(318)), (x + 14 + 0 * k, y(318))], N, 0.9)
        d.s["Aparate"].append(Desen.p("M%d,%.1f l-3.4,-1.8 l0,3.6 z" % (x + 17, y(318)), fond=N))
    d.ap("B1", [d.dr(x1 - 6, y(300), 4, 300 * hs - 16, gr=0.4, fond="#fff7ec", cul=A2), d.t(x1 + 6, y(298), "B1 traductor de nivel", 2.8, cul=A2, gros=True)])
    d.lin([(10, y(300)), (x0 + 5, y(300)), (x0 + 5, y(285))], N, 0.9); d.s["Aparate"].append(Desen.p("M%d,%.1f l-1.8,-3.4 l3.6,0 z" % (x0 + 5, y(280)), fond=N))
    d.txt(2, y(306), "apa care intră", 2.7, cul=GRI)
    d.txt(4, 101, "Histerezisul între 160 cm și 60 cm rărește pornirile. Alternarea împarte egal orele de mers între cele două pompe.", 2.7, cul=GRI)
    return d


# ===================================================================== convertizorul de frecventa
def fig_convertizor():
    d = Desen(214, 86, "Structura convertizorului de frecvență și bucla de reglare a presiunii")
    d.txt(4, 30, "L1 L2 L3", 2.8, gros=True); d.txt(4, 34, "3×400 V, 50 Hz", 2.5, cul=GRI)
    d.lin([(28, 28), (40, 28)]); bare3(d, 34, 28)
    bl = [(40, ("Redresor",), ("c.a. → c.c.",)), (82, ("Circuit", "intermediar"), ("condensator, ≈ 540 V c.c.",)), (124, ("Invertor",), ("c.c. → c.a.,", "U1 și f1 variabile"))]
    for x, t1, t2 in bl:
        d.ap("_".join(t1), [d.dr(x, 15, 36, 26, rx=1.5, fond="#eef3fb")] + [d.t(x + 18, (25 if len(t1) == 1 else 22.5) + 4.2 * j, t, 3, "middle", True) for j, t in enumerate(t1)]
             + [d.t(x + 18, (32.5 if len(t2) == 1 else 31) + 3.6 * j + (2 if len(t1) == 2 else 0), t, 2.2, "middle", cul=GRI) for j, t in enumerate(t2)])
    d.lin([(76, 28), (82, 28)]); d.lin([(118, 28), (124, 28)]); d.lin([(160, 28), (178, 28)]); bare3(d, 170, 28)
    d.ap("M1", [d.cerc(186, 28, 8), d.t(186, 27.5, "M", 4.2, "middle", True), d.t(186, 32, "3~", 3, "middle")])
    d.lin([(194, 28), (204, 28)], N, 0.5, "Conductoare", "1.5,1"); d.txt(206, 19, "ventilator", 2.7, "end", cul=GRI)
    d.s["Aparate"].append(Desen.dr(38, 11, 124, 34, cul=GRI, gr=0.35, fond="none", rx=2).replace("/>", ' stroke-dasharray="2,1.4"/>'))
    d.txt(100, 8.5, "convertizor de frecvență", 3, "middle", True, GRI)
    d.ap("regulator", [d.dr(100, 54, 36, 16, rx=1.5, fond="#fff7ec", cul=A2), d.t(118, 61, "Regulator PI", 3, "middle", True), d.t(118, 65.5, "compară și corectează", 2.3, "middle", cul=GRI)])
    d.ap("B1", [d.cerc(186, 62, 5, cul=A2, fond="#fff7ec"), d.t(186, 63.2, "p", 3.4, "middle", True), d.t(186, 72, "B1 traductor de presiune", 2.6, "middle", cul=A2)])
    d.lin([(186, 36), (186, 57)], GRI, 0.4, "Conductoare", "1.5,1"); d.txt(188, 47, "tubulatură", 2.5, cul=GRI)
    d.lin([(181, 62), (136, 62)], A2, 0.5); d.s["Aparate"].append(Desen.p("M136,62 l3.4,-1.8 l0,3.6 z", cul=A2, fond=A2)); d.txt(159, 60.5, "presiunea măsurată", 2.5, "middle", cul=A2)
    d.lin([(62, 62), (100, 62)], A1, 0.5); d.s["Aparate"].append(Desen.p("M100,62 l-3.4,-1.8 l0,3.6 z", cul=A1, fond=A1)); d.txt(62, 60.5, "presiunea prescrisă", 2.5, cul=A1)
    d.lin([(118, 54), (118, 45)], RO, 0.5); d.s["Aparate"].append(Desen.p("M118,45 l-1.8,3.4 l3.6,0 z", cul=RO, fond=RO)); d.txt(120, 52, "frecvența comandată", 2.5, cul=RO)
    d.txt(107, 81, "Presiune prea mică → regulatorul mărește frecvența → turația crește → presiunea crește. Și invers.", 2.8, "middle", cul=GRI)
    return d


# ===================================================================== releul de timp si schema de comanda
def fig_releu_timp():
    d = Desen(200, 66, "Diagrama de funcționare a releului de timp pentru stea-triunghi")
    x0, xa, xb, xc, x1 = 72, 80, 136, 150, 196
    for k, (et, sub, seg, cul) in enumerate((("Tensiunea de comandă A1–A2", "", [(xa, x1)], N), ("Contactul 17–18", "comandă contactorul de stea KY", [(xa, xb)], A1),
                                              ("Contactul 17–28", "comandă contactorul de triunghi KD", [(xc, x1)], A2))):
        y = 10 + 14 * k
        d.txt(x0 - 3, y + 3.2, et, 3, "end", True); d.txt(x0 - 3, y + 7, sub, 2.4, "end", cul=GRI)
        d.s["Aparate"].append(Desen.dr(x0, y, x1 - x0, 5, cul=GRI, gr=0.3))
        for a, b in seg:
            d.s["Aparate"].append(Desen.dr(a, y, b - a, 5, cul=cul, gr=0.3, fond=cul))
    for x in (xa, xb, xc):
        d.lin([(x, 8), (x, 53)], GRI, 0.3, "Aparate", "1.2,1")
    for a, b, t in ((xa, xb, "t1 = timpul de mers în stea"), (xb, xc, "t2")):
        d.lin([(a, 51), (b, 51)], N, 0.4, "Aparate")
        d.s["Aparate"].append(Desen.p("M%.1f,51 l2.6,-1.3 l0,2.6 z M%.1f,51 l-2.6,-1.3 l0,2.6 z" % (a, b), fond=N))
        d.txt((a + b) / 2, 48, t, 2.8, "middle", True)
    d.txt(xa, 57.5, "t1 este reglabil", 2.8, "start", True)
    d.txt(x1, 57.5, "t2 = pauza de comutare, fixă: 50 ms", 2.8, "end", True, RO)
    d.txt(100, 63.5, "Desenul nu este la scară: t1 durează secunde, t2 numai 0,05 s.", 2.6, "middle", cul=GRI)
    return d


def fig_comanda():
    d = Desen(212, 134, "Schema de comandă a pornirii stea-triunghi cu releu de timp")

    def no(x, y, nume, et, borne=None, st=True, dx=5):
        b = [d.p("M%.2f,%.2f L%.2f,%.2f M%.2f,%.2f L%.2f,%.2f M%.2f,%.2f L%.2f,%.2f" % (x, y, x, y + 3, x, y + 9, x - 3.2, y + 3.4, x, y + 9, x, y + 12))]
        b.append(d.t(x - dx if st else x + 3, y + 7, et, 3.1, "end" if st else "start", True))
        if borne:
            b += [d.t(x + 1.2, y + 2.6, borne[0], 2.1, cul=GRI), d.t(x + 1.2, y + 11.6, borne[1], 2.1, cul=GRI)]
        d.ap(nume, b)

    def nc(x, y, nume, et, borne=None, extra=None, dx=5):
        b = [d.p("M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f M%.2f,%.2f L%.2f,%.2f M%.2f,%.2f L%.2f,%.2f" % (x, y, x, y + 3, x + 2.6, y + 3, x, y + 9, x + 3.2, y + 2.2, x, y + 9, x, y + 12))]
        b.append(d.t(x - dx, y + 7, et, 3.1, "end", True))
        if borne:
            b += [d.t(x + 4, y + 2.6, borne[0], 2.1, cul=GRI), d.t(x + 1.2, y + 11.6, borne[1], 2.1, cul=GRI)]
        d.ap(nume, b + (extra or []))

    def bobina(x, y, nume, et, sub, timp=False):
        b = [d.dr(x - 6, y, 12, 7), d.t(x - 8, y + 5, et, 3.2, "end", True), d.t(x - 2, y + 13.5, sub, 2.6, "end", cul=GRI),
             d.t(x + 1.2, y - 0.8, "A1", 2.1, cul=GRI), d.t(x + 1.2, y + 9.6, "A2", 2.1, cul=GRI)]
        if timp:
            b.append(d.dr(x - 9, y, 3, 7)); b.append(d.p("M%.1f,%.1f l3,7 M%.1f,%.1f l-3,7" % (x - 9, y, x - 6, y), gr=0.35))
            b[1] = d.t(x - 11, y + 5, et, 3.2, "end", True)
        d.ap(nume, b)

    xs = (44, 82, 116, 150)
    d.txt(8, 9, "L1", 3.2, gros=True); d.lin([(14, 8), (22, 8)]); d.ap("F2", [d.dr(22, 6.4, 8, 3.2), d.p("M22,8 l8,0"), d.t(26, 4.6, "F2", 3, "middle", True)])
    d.lin([(30, 8), (44, 8), (44, 12)])
    nc(44, 12, "F1_95_96", "F1", ("95", "96"), [d.p("M33.5,18 l2,0 l0,-2 l2.4,0 l0,2 l2,0", gr=0.4), d.t(54, 19, "contactul NC al releului termic", 2.5, cul=GRI)], dx=13)
    d.lin([(44, 24), (44, 28)])
    nc(44, 28, "S0", "S0", ("21", "22"), [d.p("M35.5,34 l4.6,0 M35.5,32.6 l0,2.8", gr=0.4), d.t(54, 35, "buton de oprire", 2.5, cul=GRI)], dx=11)
    d.lin([(44, 40), (44, 48)]); d.nod(44, 44); d.lin([(44, 44), (64, 44), (64, 48)])
    no(44, 48, "S1", "S1", ("13", "14"), dx=11); d.s["Aparate"].append(d.p("M35.5,54 l4.6,0 M35.5,52.6 l0,2.8", gr=0.4)); d.txt(33, 59.5, "buton de pornire", 2.5, "end", cul=GRI)
    no(64, 48, "KL_53_54", "KL", ("53", "54"), st=False); d.txt(74, 55, "automenținere", 2.5, cul=GRI)
    d.lin([(44, 60), (44, 106)]); d.lin([(64, 60), (64, 64)])
    d.lin([(44, 64), (162, 64)]); d.nod(44, 64); d.nod(64, 64)
    for x in xs[1:]:
        d.nod(x, 64); d.lin([(x, 64), (x, 68)])
    # coloana stea
    no(82, 68, "KT_17_18", "KT", ("17", "18")); d.lin([(82, 80), (82, 84)])
    nc(82, 84, "KD_21_22", "KD", ("21", "22")); d.lin([(82, 96), (82, 106)])
    # coloana triunghi
    no(116, 68, "KT_17_28", "KT", ("17", "28")); d.lin([(116, 80), (116, 84)])
    nc(116, 84, "KY_21_22", "KY", ("21", "22")); d.lin([(116, 96), (116, 106)])
    d.lin([(85, 74), (102, 74)], GRI, 0.3, "Aparate", "1.4,1"); d.txt(93.5, 72.6, "50 ms", 2.5, "middle", True, RO)
    # coloana contactorului de linie
    no(150, 68, "KL_13_14", "KL", ("13", "14")); d.lin([(162, 64), (162, 68)])
    no(162, 68, "KY_13_14", "KY", ("13", "14"), st=False)
    d.lin([(162, 80), (162, 86), (150, 86)]); d.nod(150, 86); d.lin([(150, 80), (150, 106)])
    bobina(44, 106, "KT", "KT", "releu de timp", True); bobina(82, 106, "KY", "KY", "stea"); bobina(116, 106, "KD", "KD", "triunghi"); bobina(150, 106, "KL", "KL", "linie")
    for x in xs:
        d.lin([(x, 113), (x, 128)]); d.nod(x, 128)
    d.lin([(14, 128), (162, 128)]); d.txt(8, 129, "N", 3.2, gros=True)
    d.txt(172, 92, "interblocare:", 2.6, gros=True, cul=RO); d.txt(172, 96, "KD în circuitul lui KY,", 2.4, cul=RO); d.txt(172, 100, "KY în circuitul lui KD", 2.4, cul=RO)
    return d


def toate():
    f, varf = fig_pornire()
    return {"stea_forta": fig_stea(), "stea_pornire": f, "stea_releu_timp": fig_releu_timp(), "stea_comanda": fig_comanda(), "aar_schema": fig_aar(), "aar_timp": fig_aar_timp(), "cosfi_triunghi": fig_triunghi(),
            "cosfi_baterie": fig_baterie(), "pompe_bazin": fig_bazin(), "pompe_timp": fig_pompe_timp(), "cf_structura": fig_convertizor(), "cf_cub": fig_cub()}, varf


if __name__ == "__main__":
    os.makedirs("svg", exist_ok=True)
    fig, varf = toate()
    for n, d in fig.items():
        open(os.path.join("svg", n + ".svg"), "w", encoding="utf-8").write(d.svg())
        print("scris svg/%s.svg" % n)
    print("varf la comutare in model: %.0f A" % varf)
