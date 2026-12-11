#!/usr/bin/env python3
import os
from xml.dom import minidom

OUT = "/mnt/aosp/vendor/emin/rro/CarSettingsRRO/res/drawable"
STROKE, ACCENT, BG = "2", "#00BFA5", "#272D36"

def circle(cx, cy, r):
    return (f"M{cx-r},{cy} A{r},{r} 0 1 0 {cx+r},{cy} "
            f"A{r},{r} 0 1 0 {cx-r},{cy} Z")

ICONS = {
 "sound": ["M11,5 L6,9 H2 V15 H6 L11,19 Z",
           "M15.5,8.5 A5,5 0 0 1 15.5,15.5",
           "M19,5 A10,10 0 0 1 19,19"],
 "display": [circle(12,12,4), "M12,2 V4", "M12,20 V22", "M2,12 H4",
             "M20,12 H22", "M4.9,4.9 L6.3,6.3", "M17.7,17.7 L19.1,19.1",
             "M4.9,19.1 L6.3,17.7", "M17.7,6.3 L19.1,4.9"],
 "network_and_internet": [circle(12,12,10), "M2,12 H22",
    "M12,2 A15.3,15.3 0 0 1 16,12 A15.3,15.3 0 0 1 12,22 "
    "A15.3,15.3 0 0 1 8,12 A15.3,15.3 0 0 1 12,2 Z"],
 "bluetooth": ["M6.5,6.5 L17.5,17.5 L12,23 L12,1 L17.5,6.5 L6.5,17.5"],
 "notifications": ["M18,8 A6,6 0 0 0 6,8 C6,15 3,17 3,17 H21 C21,17 18,15 18,8 Z",
                   "M13.7,21 A2,2 0 0 1 10.3,21"],
 "profiles_and_accounts": ["M20,21 V19 A4,4 0 0 0 16,15 H8 A4,4 0 0 0 4,19 V21",
                           circle(12,7,4)],
 "location": ["M21,10 C21,17 12,23 12,23 C12,23 3,17 3,10 A9,9 0 0 1 21,10 Z",
              circle(12,10,3)],
 "privacy": ["M1,12 C1,12 5,4 12,4 C19,4 23,12 23,12 C23,12 19,20 12,20 "
             "C5,20 1,12 1,12 Z", circle(12,12,3)],
 "accessibility": [circle(12,12,10), circle(12,8,1), "M7,11 L12,12 L17,11",
                   "M12,12 V15", "M12,15 L9.5,19", "M12,15 L14.5,19"],
 "security": ["M5,11 H19 A2,2 0 0 1 21,13 V20 A2,2 0 0 1 19,22 H5 "
              "A2,2 0 0 1 3,20 V13 A2,2 0 0 1 5,11 Z",
              "M7,11 V7 A5,5 0 0 1 17,7 V11"],
 "applications": ["M4,4 H10 V10 H4 Z", "M14,4 H20 V10 H14 Z",
                  "M4,14 H10 V20 H4 Z", "M14,14 H20 V20 H14 Z"],
 "assistant_and_voice": ["M9,5 A3,3 0 0 1 15,5 V12 A3,3 0 0 1 9,12 Z",
                         "M19,10 V12 A7,7 0 0 1 5,12 V10", "M12,19 V23",
                         "M8,23 H16"],
 "system": [circle(12,12,10), "M12,11 V17", "M12,7.5 V8"],
}

DIM = "@*android:dimen/car_primary_icon_size"
HEAD = f'''<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item>
        <com.android.car.settings.common.TopLevelIconShapeDrawable
            android:width="{DIM}"
            android:height="{DIM}"
            android:tint="{BG}"/>
    </item>
    <item>
        <vector
            android:width="{DIM}"
            android:height="{DIM}"
            android:viewportWidth="36"
            android:viewportHeight="36">
            <group android:translateX="6" android:translateY="6">
'''
PATH = '''                <path
                    android:strokeColor="{c}"
                    android:strokeWidth="{w}"
                    android:strokeLineCap="round"
                    android:strokeLineJoin="round"
                    android:pathData="{d}"/>
'''
TAIL = '''            </group>
        </vector>
    </item>
</layer-list>
'''

os.makedirs(OUT, exist_ok=True)
for name, paths in ICONS.items():
    body = "".join(PATH.format(c=ACCENT, w=STROKE, d=d) for d in paths)
    text = HEAD + body + TAIL
    minidom.parseString(text)  # validate
    with open(f"{OUT}/ic_top_level_{name}.xml", "w") as f:
        f.write(text)
    print("ok", name)
