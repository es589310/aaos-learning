#!/usr/bin/env python3
import os
from xml.dom import minidom

HVAC_SRC = "/mnt/aosp/packages/apps/Car/SystemUI/pods/hvac/ui/res/drawable"
SYS = "/mnt/aosp/vendor/emin/rro/CarSystemUIRRO/res"
SET = "/mnt/aosp/vendor/emin/rro/CarSettingsRRO/res/drawable"
PREVIEW = os.path.expanduser("~/icons_preview2.html")
SW = "2"
HEADER = ('<?xml version="1.0" encoding="utf-8"?>\n'
          '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n')

def circle(cx, cy, r):
    return (f"M{cx-r},{cy} A{r},{r} 0 1 0 {cx+r},{cy} "
            f"A{r},{r} 0 1 0 {cx-r},{cy} Z")

def wave(x, y0, y1):
    m = (y0 + y1) / 2
    return (f"M{x},{y1} C{x-2},{y1-2} {x+2},{m+1} {x},{m} "
            f"C{x-2},{m-1} {x+2},{y0+2} {x},{y0}")

def paths_xml(paths, color, ind):
    out = ""
    for d in paths:
        out += (f'{ind}<path\n{ind}    android:strokeColor="{color}"\n'
                f'{ind}    android:strokeWidth="{SW}"\n'
                f'{ind}    android:strokeLineCap="round"\n'
                f'{ind}    android:strokeLineJoin="round"\n'
                f'{ind}    android:pathData="{d}"/>\n')
    return out

def vector(w, h, vw, vh, paths, color, tx=0, ty=0, s=1.0):
    x = HEADER + (f'    android:width="{w}"\n    android:height="{h}"\n'
                  f'    android:viewportWidth="{vw}"\n'
                  f'    android:viewportHeight="{vh}">\n')
    if (tx, ty, s) == (0, 0, 1.0):
        x += paths_xml(paths, color, "    ")
    else:
        x += (f'    <group android:translateX="{tx}" android:translateY="{ty}" '
              f'android:scaleX="{s}" android:scaleY="{s}">\n')
        x += paths_xml(paths, color, "        ") + "    </group>\n"
    return x + "</vector>\n"

tiles = []
def emit(folder, name, text, prev=None):
    minidom.parseString(text)
    os.makedirs(folder, exist_ok=True)
    with open(f"{folder}/{name}.xml", "w") as f:
        f.write(text)
    print("ok", name)
    if prev:
        vw, vh, tx, ty, s, paths, stroke, bg = prev
        ps = "".join(f'<path d="{d}" fill="none" stroke="{stroke}" '
                     f'stroke-width="{SW}" stroke-linecap="round" '
                     f'stroke-linejoin="round"/>' for d in paths)
        tiles.append(f'<div style="background:{bg}"><svg width="96" '
                     f'height="96" viewBox="0 0 {vw} {vh}"><g transform='
                     f'"translate({tx} {ty}) scale({s})">{ps}</g></svg>'
                     f'<small>{name}</small></div>')

WIFI = ["M5,12.55 A11,11 0 0 1 19.08,12.55", "M1.42,9 A16,16 0 0 1 22.58,9",
        "M8.53,16.11 A6,6 0 0 1 15.48,16.11", "M12,20 H12.01"]
BT = ["M6.5,6.5 L17.5,17.5 L12,23 L12,1 L17.5,6.5 L6.5,17.5"]
SLASH = ["M3,3 L21,21"]
SDIM = "@*android:dimen/car_primary_icon_size"
for name, paths in (("ic_settings_wifi", WIFI),
                    ("ic_settings_wifi_disabled", WIFI + SLASH),
                    ("ic_settings_bluetooth", BT),
                    ("ic_settings_bluetooth_connected",
                     BT + ["M3,12 H3.01", "M21,12 H21.01"]),
                    ("ic_settings_bluetooth_disabled", BT + SLASH)):
    emit(SET, name, vector(SDIM, SDIM, 24, 24, paths, "@color/icon_color_default"),
         (24, 24, 0, 0, 1, paths, "#E5E7EB", "#272D36"))

for cname, hexv in (("car_nav_icon_fill_color", "#E5E7EB"),
                    ("car_nav_icon_fill_color_selected", "#00BFA5")):
    os.makedirs(f"{SYS}/color", exist_ok=True)
    with open(f"{SYS}/color/{cname}.xml", "w") as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n'
                '<selector xmlns:android="http://schemas.android.com/apk/res/android">\n'
                f'    <item android:color="{hexv}"/>\n</selector>\n')
    print("ok color", cname)

APPS = ["M4,4 H10 V10 H4 Z", "M14,4 H20 V10 H14 Z",
        "M4,14 H10 V20 H4 Z", "M14,14 H20 V20 H14 Z"]
HOME = ["M3,11 L12,3 L21,11 V20 A1,1 0 0 1 20,21 H15 V14 H9 V21 H4 "
        "A1,1 0 0 1 3,20 Z"]
HVAC = ["M14,14.76 V3.5 A2.5,2.5 0 0 0 9,3.5 V14.76 A4.5,4.5 0 1 0 14,14.76 Z"]
NOTIF = ["M18,8 A6,6 0 0 0 6,8 C6,15 3,17 3,17 H21 C21,17 18,15 18,8 Z",
         "M13.7,21 A2,2 0 0 1 10.3,21"]
CTRL = ["M4,21 V14", "M4,10 V3", "M12,21 V12", "M12,8 V3", "M20,21 V16",
        "M20,12 V3", "M1,14 H7", "M9,8 H15", "M17,16 H23"]
MUSIC = ["M9,18 V5 L21,3 V16", circle(6, 18, 3), circle(18, 16, 3)]
N = "@color/car_nav_icon_fill_color"
SEL = "@color/car_nav_icon_fill_color_selected"

def dock(name, paths, color, w="44dp", h="44dp", vw=40, vh=40, tx=2.6, ty=2.6):
    stroke = "#00BFA5" if color == SEL else "#E5E7EB"
    emit(f"{SYS}/drawable", name,
         vector(w, h, vw, vh, paths, color, tx, ty, 1.45),
         (vw, vh, tx, ty, 1.45, paths, stroke, "#121417"))

dock("car_ic_apps", APPS, N)
dock("car_ic_apps_selected", APPS, SEL)
dock("car_ic_home", HOME, N)
dock("car_ic_hvac", HVAC, N)
dock("car_ic_notification", NOTIF, N)
dock("car_ic_control_center", CTRL, N, "37dp", "36dp", 37, 36, 1.1, 0.6)
dock("car_ic_music", MUSIC, N)
dock("car_ic_music_selected", MUSIC, SEL)

SEAT = ["M7,3 L9.5,14 H18 A1.5,1.5 0 0 1 19.5,15.5 V20",
        wave(14, 3, 10), wave(17, 3, 10), wave(20, 3, 10)]
for name in ("ic_seat_heat_off", "ic_seat_heat_level_1",
             "ic_seat_heat_level_2", "ic_seat_heat_level_3"):
    dom = minidom.parse(f"{HVAC_SRC}/{name}.xml")
    t = [p for p in dom.getElementsByTagName("path")
         if p.getAttribute("android:fillColor") == "@color/hvac_icon_color"]
    if not t:
        print("SKIP (no glyph paths)", name)
        continue
    for a in ("width", "height"):
        dom.documentElement.setAttribute("android:" + a, "108dp")
    parent = t[0].parentNode
    for p in t:
        p.parentNode.removeChild(p)
    TR = "10" if parent.getAttribute("android:translateX") else "36"
    g = dom.createElement("group")
    for k, v in (("translateX", TR), ("translateY", TR),
                 ("scaleX", "1.5"), ("scaleY", "1.5")):
        g.setAttribute("android:" + k, v)
    for d in SEAT:
        p = dom.createElement("path")
        for k, v in (("strokeColor", "@color/hvac_icon_color"),
                     ("strokeWidth", SW), ("strokeLineCap", "round"),
                     ("strokeLineJoin", "round"), ("pathData", d)):
            p.setAttribute("android:" + k, v)
        g.appendChild(p)
    parent.appendChild(g)
    os.makedirs(f"{SYS}/drawable", exist_ok=True)
    with open(f"{SYS}/drawable/{name}.xml", "wb") as f:
        f.write(dom.toxml("utf-8"))
    print("ok", name, "translateX=" + parent.getAttribute("android:translateX"))
    ps = "".join(f'<path d="{d}" fill="none" stroke="#E5E7EB" '
                 f'stroke-width="{SW}" stroke-linecap="round" '
                 f'stroke-linejoin="round"/>' for d in SEAT)
    tiles.append(f'<div style="background:#1E2229"><svg width="96" height="96" '
                 f'viewBox="0 0 56 56"><g transform="translate(10 10) scale(1.5)">'
                 f'{ps}</g></svg><small>{name}</small></div>')

with open(PREVIEW, "w") as f:
    f.write('<body style="background:#121417;color:#9CA3AF;font:12px sans-serif">'
            '<style>div{display:inline-block;margin:6px;padding:8px;'
            'border-radius:12px;text-align:center}small{display:block}</style>'
            + "".join(tiles) + "</body>")
print("preview:", PREVIEW)
