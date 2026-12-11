#!/usr/bin/env python3
import os, math
from xml.dom import minidom

ROOT = "/mnt/aosp/vendor/emin/rro"
PREVIEW = os.path.expanduser("~/icons_preview3.html")
HEAD = '<?xml version="1.0" encoding="utf-8"?>\n'
NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'
BG, ACC = "#272D36", "#00BFA5"

def circle(cx, cy, r):
    return (f"M{cx-r},{cy} A{r},{r} 0 1 0 {cx+r},{cy} "
            f"A{r},{r} 0 1 0 {cx-r},{cy} Z")

def gear():
    pts = []
    for k in range(8):
        for off, r in ((-22.5, 7.5), (-12, 10), (12, 10), (22.5, 7.5)):
            a = math.radians(k * 45 + off - 90)
            pts.append((12 + r * math.cos(a), 12 + r * math.sin(a)))
    d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"
    return [d, circle(12, 12, 3)]

PHONE = ("M22,16.92 V19.92 A2,2 0 0 1 19.82,21.92 19.79,19.79 0 0 1 11.19,18.85 "
         "19.5,19.5 0 0 1 5.19,12.85 19.79,19.79 0 0 1 2.12,4.18 "
         "A2,2 0 0 1 4.11,2 H7.11 A2,2 0 0 1 9.11,3.72 12.84,12.84 0 0 0 "
         "9.81,6.53 2,2 0 0 1 9.36,8.64 L8.09,9.91 A16,16 0 0 0 14.09,15.91 "
         "L15.36,14.64 A2,2 0 0 1 17.47,14.19 12.84,12.84 0 0 0 20.28,14.89 "
         "A2,2 0 0 1 22,16.92 Z")
ICONS = {
    "settings": gear(),
    "dialer": [PHONE],
    "media": ["M9,18 V5 L21,3 V16", circle(6, 18, 3), circle(18, 16, 3)],
    "radio": ["M3,9 H21 V20 H3 Z", "M7,9 L17,3", circle(15, 14.5, 2.5),
              "M6,13.5 H10", "M6,16.5 H10"],
}

def path_el(d, ind):
    return (f'{ind}<path android:strokeColor="{ACC}" android:strokeWidth="2"\n'
            f'{ind}      android:strokeLineCap="round" '
            f'android:strokeLineJoin="round" android:pathData="{d}"/>\n')

def fg_vector(paths):
    x = ('<vector android:width="108dp" android:height="108dp"\n'
         '        android:viewportWidth="108" android:viewportHeight="108">\n'
         '    <group android:translateX="32.4" android:translateY="32.4" '
         'android:scaleX="1.8" android:scaleY="1.8">\n')
    x += "".join(path_el(d, "        ") for d in paths)
    return x + '    </group>\n</vector>\n'

def adaptive(paths):
    return (HEAD + f'<adaptive-icon {NS}>\n    <background>\n'
            '        <vector android:width="108dp" android:height="108dp"\n'
            '                android:viewportWidth="108" android:viewportHeight="108">\n'
            f'            <path android:fillColor="{BG}" '
            'android:pathData="M0,0h108v108h-108z"/>\n        </vector>\n'
            '    </background>\n    <foreground>\n' + fg_vector(paths) +
            '    </foreground>\n</adaptive-icon>\n')

def write(path, text, check=True):
    if check and path.endswith(".xml"):
        minidom.parseString(text)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    print("ok", path.replace(ROOT + "/", ""))

def module(dirname, modname, pkg, target, drawable, paths):
    base = f"{ROOT}/{dirname}"
    bp = open(f"{ROOT}/CarSystemUIRRO/Android.bp").read()
    bp = bp.replace("EminCarSystemUIRRO", modname)
    mf = open(f"{ROOT}/CarSystemUIRRO/AndroidManifest.xml").read()
    mf = mf.replace("com.emin.car.systemui.rro", pkg)
    mf = mf.replace('android:targetPackage="com.android.systemui"',
                    f'android:targetPackage="{target}" '
                    'android:targetName="%s"' % {"CarDialerRRO": "CarDialerApp", "CarMediaRRO": "CarMediaCommon"}.get(dirname, "CarAppsCommon"))
    mf = mf.replace("<overlay", '<uses-sdk android:minSdkVersion="26" />\n    <overlay', 1)
    write(f"{base}/Android.bp", bp, False)
    write(f"{base}/AndroidManifest.xml", mf)
    write(f"{base}/res/drawable/{drawable}.xml", adaptive(paths))

module("CarDialerRRO", "EminCarDialerRRO", "com.emin.car.dialer.rro",
       "com.android.car.dialer", "ic_app_icon", ICONS["dialer"])
module("CarMediaRRO", "EminCarMediaRRO", "com.emin.car.media.rro",
       "com.android.car.media", "ic_music", ICONS["media"])
module("CarRadioRRO", "EminCarRadioRRO", "com.emin.car.radio.rro",
       "com.android.car.radio", "logo_fm_radio", ICONS["radio"])

S = f"{ROOT}/CarSettingsRRO/res"
write(f"{S}/drawable/ic_launcher_settings_foreground.xml",
      HEAD + fg_vector(ICONS["settings"]).replace(
          "<vector ", f"<vector {NS}\n        ", 1))
write(f"{S}/values/colors.xml", HEAD + '<resources>\n'
      f'    <color name="ic_launcher_settings_background">{BG}</color>\n'
      '</resources>\n')

tiles = []
for name, paths in ICONS.items():
    ps = "".join(f'<path d="{d}" fill="none" stroke="{ACC}" stroke-width="2" '
                 'stroke-linecap="round" stroke-linejoin="round"/>' for d in paths)
    tiles.append(f'<div><svg width="96" height="96" viewBox="0 0 108 108">'
                 f'<circle cx="54" cy="54" r="54" fill="{BG}"/>'
                 f'<g transform="translate(32.4 32.4) scale(1.8)">{ps}</g></svg>'
                 f'<small>{name}</small></div>')
with open(PREVIEW, "w") as f:
    f.write('<body style="background:#121417;color:#9CA3AF;font:12px sans-serif">'
            '<style>div{display:inline-block;margin:10px;text-align:center}'
            'small{display:block}</style>' + "".join(tiles) + "</body>")
print("preview:", PREVIEW)
