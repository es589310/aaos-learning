#!/usr/bin/env python3
import os
from xml.dom import minidom

RES = "/mnt/aosp/vendor/emin/rro/CarSystemUIRRO/res"
HEAD = '<?xml version="1.0" encoding="utf-8"?>\n'
ANDROID = 'xmlns:android="http://schemas.android.com/apk/res/android"'
F = {}

def color(c):
    return (HEAD + f'<selector {ANDROID}>\n    <item android:color="{c}"/>\n'
            '</selector>\n')

F["color/car_nav_icon_background_color.xml"] = color("#00000000")
F["color/car_nav_icon_background_color_selected.xml"] = color("#24504A")

PILL = "M18,8 H30 A16,16 0 0 1 30,40 H18 A16,16 0 0 1 18,8 Z"
BAR = "M20,42 H28 A1.25,1.25 0 0 1 28,44.5 H20 A1.25,1.25 0 0 1 20,42 Z"

def pill(col, indicator):
    x = (HEAD + f'<vector {ANDROID}\n'
         '    android:width="64dp"\n    android:height="64dp"\n'
         '    android:viewportWidth="48"\n    android:viewportHeight="48">\n'
         f'    <path android:fillColor="{col}" android:pathData="{PILL}"/>\n')
    if indicator:
        x += f'    <path android:fillColor="#00BFA5" android:pathData="{BAR}"/>\n'
    return x + '</vector>\n'

F["drawable/nav_bar_button_background_selected.xml"] = pill(
    "@color/car_nav_icon_background_color_selected", True)
F["drawable/nav_bar_button_background_unselected.xml"] = pill(
    "@color/car_nav_icon_background_color", False)

F["drawable/nav_bar_background.xml"] = (HEAD +
    f'<layer-list {ANDROID}>\n'
    '    <item>\n        <shape android:shape="rectangle">\n'
    '            <solid android:color="#1E2229"/>\n        </shape>\n    </item>\n'
    '    <item android:gravity="top" android:height="1dp">\n'
    '        <shape android:shape="rectangle">\n'
    '            <solid android:color="#2F3640"/>\n        </shape>\n    </item>\n'
    '</layer-list>\n')

F["values/dimens.xml"] = (HEAD + '<resources>\n'
    '    <dimen name="car_nav_buttons_margin">32dp</dimen>\n'
    '    <dimen name="dock_container_margin">16dp</dimen>\n</resources>\n')

CAP = ('            <shape android:shape="rectangle">\n'
       '                <solid android:color="#272D36"/>\n'
       '%s'
       '                <corners android:radius="22dp"/>\n'
       '            </shape>\n')
FOCUS = '                <stroke android:width="2dp" android:color="#00BFA5"/>\n'

def button(glyph):
    return (HEAD + f'<layer-list {ANDROID}\n'
        '    xmlns:aapt="http://schemas.android.com/aapt">\n'
        '    <item android:gravity="center" android:width="64dp" '
        'android:height="44dp">\n        <selector>\n'
        '            <item android:state_focused="true">\n'
        + CAP % FOCUS +
        '            </item>\n            <item>\n'
        '                <ripple android:color="#33FFFFFF">\n'
        '                    <item>\n' + CAP % "" +
        '                    </item>\n                </ripple>\n'
        '            </item>\n        </selector>\n    </item>\n'
        '    <item android:gravity="center" android:width="28dp" '
        'android:height="28dp">\n'
        '        <aapt:attr name="android:drawable">\n'
        '            <vector android:width="28dp" android:height="28dp"\n'
        '                    android:viewportWidth="24" android:viewportHeight="24">\n'
        '                <path android:strokeColor="#00BFA5" android:strokeWidth="2"\n'
        '                      android:strokeLineCap="round" '
        'android:strokeLineJoin="round"\n'
        f'                      android:pathData="{glyph}"/>\n'
        '            </vector>\n        </aapt:attr>\n    </item>\n'
        '</layer-list>\n')

F["drawable/hvac_decrease_button.xml"] = button("M5,12 H19")
F["drawable/hvac_increase_button.xml"] = button("M5,12 H19 M12,5 V19")

for rel, text in F.items():
    minidom.parseString(text)
    path = f"{RES}/{rel}"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    print("ok", rel)
