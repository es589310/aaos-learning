#!/usr/bin/env python3
from xml.dom import minidom
import os

OUT = "/mnt/aosp/vendor/emin/rro/CarSystemUIRRO/res/drawable"
PREVIEW = "/tmp/systemui_icons_preview.html"
SW = "2"

def circle(cx, cy, r):
    return (f"M{cx-r},{cy} A{r},{r} 0 1 0 {cx+r},{cy} "
            f"A{r},{r} 0 1 0 {cx-r},{cy} Z")

def wave(x, y0, y1):
    m = (y0 + y1) / 2
    return (f"M{x},{y1} C{x-2},{y1-2} {x+2},{m+1} {x},{m} "
            f"C{x-2},{m-1} {x+2},{y0+2} {x},{y0}")

def up(x):
    return f"M{x},17 V10 M{x-1.5},12 L{x},10 L{x+1.5},12"

WSHIELD = "M3,19 L6,6 H18 L21,19 Z"
RECT = ("M4,6 H20 A2,2 0 0 1 22,8 V16 A2,2 0 0 1 20,18 H4 "
        "A2,2 0 0 1 2,16 V8 A2,2 0 0 1 4,6 Z")
PERSON = [circle(7, 5, 2), "M7,8 V14 H12 V21"]
FACE = "M11,5 H21 M18,2 L21,5 L18,8"
FLOOR = "M15,19 H22 M19,16 L22,19 L19,22"
AC = ["M1.5,20 L6,6 L10.5,20 M3,15 H9", "M21,8 A5,7 0 1 0 21,16"]

G = {
 "ac": AC,
 "ac_off": AC + ["M3,3 L21,21"],
 "auto": [circle(12,12,10), "M7.5,17 L12,7 L16.5,17", "M9.2,14 H14.8"],
 "recycle_air": ["M21,12 A9,9 0 1 1 18,5.6", "M18,1.5 V5.6 H22"],
 "front_defroster": [WSHIELD, wave(9,8,16), wave(12,8,16), wave(15,8,16)],
 "rear_defroster": [RECT, wave(8,8,16), wave(12,8,16), wave(16,8,16)],
 "face": PERSON + [FACE],
 "floor": PERSON + [FLOOR],
 "face_and_floor": PERSON + [FACE, FLOOR],
 "defrost": [WSHIELD, up(9), up(12), up(15)],
}

SPECS = []
for n, g in (("ac","ac"),("auto","auto"),("recycle_air","recycle_air"),
             ("front_defroster","front_defroster"),
             ("rear_defroster","rear_defroster")):
    SPECS.append((f"ic_{n}_on", g, "plain"))
    SPECS.append((f"ic_{n}_off", "ac_off" if n == "ac" else g, "plain"))
for n in ("face", "floor", "face_and_floor", "defrost"):
    SPECS.append((f"ic_fan_direction_{n}_on", n, "on"))
    SPECS.append((f"ic_fan_direction_{n}_off", n, "off"))

BG = ("M24,0L72,0A24,24 0,0 1,96 24L96,72A24,24 0,0 1,72 96L24,96"
      "A24,24 0,0 1,0 72L0,24A24,24 0,0 1,24 0z")
COL = {"plain": "@color/hvac_icon_color",
       "on": "@color/hvac_icon_on_foreground_color",
       "off": "@color/hvac_icon_off_foreground_color"}
PCOL = {"plain": "#E5E7EB", "on": "#121417", "off": "#6B7280"}
PBG = {"plain": "#272D36", "on": "#00BFA5", "off": "#1E2229"}

def geom(kind):
    return (108, 1.5, 36) if kind == "plain" else (96, 4/3, 32)

def paths_xml(paths, color, ind):
    out = ""
    for d in paths:
        out += (f'{ind}<path\n{ind}    android:strokeColor="{color}"\n'
                f'{ind}    android:strokeWidth="{SW}"\n'
                f'{ind}    android:strokeLineCap="round"\n'
                f'{ind}    android:strokeLineJoin="round"\n'
                f'{ind}    android:pathData="{d}"/>\n')
    return out

def hvac_xml(glyph, kind):
    vp, s, t = geom(kind)
    x = ('<?xml version="1.0" encoding="utf-8"?>\n'
         '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
         '    android:width="108dp"\n    android:height="108dp"\n'
         f'    android:viewportWidth="{vp}"\n    android:viewportHeight="{vp}">\n')
    if kind == "on":
        x += ('    <path\n        android:fillColor="@color/hvac_icon_on_background_color"\n'
              f'        android:pathData="{BG}"/>\n')
    x += (f'    <group android:translateX="{t}" android:translateY="{t}" '
          f'android:scaleX="{s:.4f}" android:scaleY="{s:.4f}">\n')
    x += paths_xml(G[glyph], COL[kind], "        ")
    x += "    </group>\n</vector>\n"
    return x

APPS = ["M4,4 H10 V10 H4 Z", "M14,4 H20 V10 H14 Z",
        "M4,14 H10 V20 H4 Z", "M14,14 H20 V20 H14 Z"]

def dock_xml(color):
    x = ('<?xml version="1.0" encoding="utf-8"?>\n'
         '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
         '    android:width="44dp"\n    android:height="44dp"\n'
         '    android:viewportWidth="40"\n    android:viewportHeight="40">\n'
         '    <group android:translateX="5" android:translateY="5" '
         'android:scaleX="1.25" android:scaleY="1.25">\n')
    x += paths_xml(APPS, color, "        ")
    x += "    </group>\n</vector>\n"
    return x

os.makedirs(OUT, exist_ok=True)
tiles = []
def write(name, text):
    minidom.parseString(text)
    with open(f"{OUT}/{name}.xml", "w") as f:
        f.write(text)
    print("ok", name)

for name, g, kind in SPECS:
    write(name, hvac_xml(g, kind))
    vp, s, t = geom(kind)
    bg = (f'<path d="{BG}" fill="#00BFA5"/>' if kind == "on" else "")
    ps = "".join(f'<path d="{d}" fill="none" stroke="{PCOL[kind]}" '
                 f'stroke-width="{SW}" stroke-linecap="round" '
                 f'stroke-linejoin="round"/>' for d in G[g])
    tiles.append(f'<div style="background:{PBG[kind]}"><svg width="108" '
                 f'height="108" viewBox="0 0 {vp} {vp}">{bg}<g transform='
                 f'"translate({t} {t}) scale({s:.4f})">{ps}</g></svg>'
                 f'<small>{name[3:]}</small></div>')

write("car_ic_apps", dock_xml("#E5E7EB"))
write("car_ic_apps_selected", dock_xml("#00BFA5"))

with open(PREVIEW, "w") as f:
    f.write('<body style="background:#121417;color:#9CA3AF;font:12px sans-serif">'
            '<style>div{display:inline-block;margin:6px;padding:8px;'
            'border-radius:12px;text-align:center}small{display:block}</style>'
            + "".join(tiles) + "</body>")
print("preview:", PREVIEW)
