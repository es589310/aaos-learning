# AAOS Learning

Project 1: Building AOSP Android Automotive OS (AAOS) from source and running it on a Cuttlefish virtual device.

## Goals
- Get comfortable with the huge AOSP codebase
- Learn the Soong/Ninja build system
- Run and debug a Cuttlefish virtual device
- Next stage: write my own RRO (Runtime Resource Overlay) package

## Environment
- Ubuntu, 12 cores, 15 GB RAM, VT-x
- Source and build output on a 1 TB HDD (ext4), mounted at `/mnt/aosp`
- Swap on NVMe: 32 GB + 48 GB
- AOSP: `android-17.0.0_r1` (Android 17 "Baklava")
- Target: `aosp_cf_x86_64_auto-trunk_staging-userdebug`

## Steps
1. **Disk**: formatted the HDD as ext4 and mounted it by UUID in `/etc/fstab` (see `configs/fstab-example.txt`).
2. **repo**: installed the launcher, then:
   ```bash
   repo init -u https://android.googlesource.com/platform/manifest -b android-17.0.0_r1 --depth=1 --partial-clone
   repo sync -j2
   ```
3. **Build**:
   ```bash
   cd /mnt/aosp && source build/envsetup.sh
   export SOONG_INCREMENTAL_ANALYSIS=false
   lunch aosp_cf_x86_64_auto-trunk_staging-userdebug
   systemd-inhibit --what=sleep:idle:handle-lid-switch --why="AOSP build" m -j6
   ```
4. **Cuttlefish host packages** (`cuttlefish-base`, `cuttlefish-user`): built from `google/android-cuttlefish` (`tools/buildutils/build_packages.sh`), installed, then rebooted.
5. **Run**: `scripts/run-cuttlefish.sh`, then open `https://localhost:8443` in a browser.
6. **Verify**:
   ```bash
   adb devices
   adb shell getprop sys.boot_completed   # 1 = booted
   ```
   Stop the device with `stop_cvd`.

## Status
- [x] Source synced
- [x] Clean AAOS image built
- [x] Booted on Cuttlefish
- [x] Own RRO package (`rro/`): `Android.bp`, `AndroidManifest.xml`, `PRODUCT_PACKAGES`
- [x] Verify with `adb shell cmd overlay list`

## Layout
- `docs/problems.md`: problems I hit and how I fixed them
- `scripts/`: launch script
- `configs/`: configuration examples
- `rro/`: my overlay module (in progress)

Note: the AOSP source and `out/` are not in this repo (139 GB+).

## RRO result
`rro/CarSettingsRRO` is a static Runtime Resource Overlay for CarSettings (`com.android.car.settings`).
It renames the "Sound" and "Display" entries to "Sound (RRO test)" and "Display (RRO test)".

- Module: `EminCarSettingsRRO` (`runtime_resource_overlay` in `Android.bp`)
- Added to the product with `PRODUCT_PACKAGES += EminCarSettingsRRO` (see `rro/aosp_cf.mk.patch`)
- Install the module at `/mnt/aosp/vendor/emin/rro/CarSettingsRRO`
- Verify: `adb shell cmd overlay list | grep -i emin` shows `[x] com.emin.car.settings.rro`

Stop the virtual device: `HOME=/mnt/aosp/cvd_home stop_cvd`

## Project 1 - Part 2: UI customization with RROs

All changes are done as Runtime Resource Overlays plus a few small in-tree patches, so the AOSP sources stay clean.

- `rro/CarSettingsRRO` - strings, colors and icons for the Settings app
- `rro/CarSystemUIRRO` - HVAC panel and dock colors and icons
- `patches/color_palettes.patch` - global teal/dark palette (car-resource-common)
- `patches/hvac_temperature_range.patch` - HVAC range 16-32 C, Celsius default (VHAL config)
- `scripts/gen_*_icons.py` - generators for the icon set (24x24 grid, stroke 2, round caps)

Key lessons: overlayable targets need `targetName`; overlays cannot reference target dimens, so
sizes must be literals; the OEM design token RROs are not part of this product.
