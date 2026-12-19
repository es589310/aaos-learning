# AAOS Learning: Android Automotive OS and Embedded Linux Platform Engineering

Three hands-on projects covering both layers of an automotive platform: the Android layer (AOSP, Vehicle HAL, SELinux) and the Linux layer beneath it (Yocto, kernel, BSP).

| Project | What I built | Key skills |
|---|---|---|
| [1. AAOS from source](#project-1-building-aaos-from-source-and-customizing-it-with-rros) | AAOS image on Cuttlefish, UI restyled with RROs | AOSP, Soong, Cuttlefish, RRO |
| [2. Vehicle HAL and SELinux](#project-2-vehicle-hal-native-c-daemon-and-selinux) | Custom VHAL property, C++ daemon, init.rc, SELinux policy, Kotlin app | VHAL, AIDL, native C++, SELinux |
| [3. Yocto and BSP](#project-3-yocto-project-custom-bsp-layer-and-qemu-arm64) | ARM64 Linux image in QEMU, own layer, C recipe, kernel CAN fragment | Yocto, BitBake, kernel config |

---

## Project 1: Building AAOS from source and customizing it with RROs

Building AOSP Android Automotive OS (AAOS) from source, running it on a Cuttlefish virtual device and customizing its UI with Runtime Resource Overlays.

### Goals
- Get comfortable with the huge AOSP codebase
- Learn the Soong/Ninja build system
- Run and debug a Cuttlefish virtual device
- Customize the UI with my own RRO (Runtime Resource Overlay) packages

### Environment
- Ubuntu, 12 cores, 15 GB RAM, VT-x
- Source and build output on a 1 TB HDD (ext4), mounted at `/mnt/aosp`
- Swap on NVMe: 32 GB + 48 GB
- AOSP: `android-17.0.0_r1` (Android 17 "Baklava")
- Target: `aosp_cf_x86_64_auto-trunk_staging-userdebug`

### Steps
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

### Status
- [x] Source synced
- [x] Clean AAOS image built
- [x] Booted on Cuttlefish
- [x] Own RRO package (`rro/`): `Android.bp`, `AndroidManifest.xml`, `PRODUCT_PACKAGES`
- [x] Verify with `adb shell cmd overlay list`

### Layout
- `docs/`: `problems.md` (problems and fixes), `vhal_notes.md` (Project 2 notes), `yocto_notes.md` (Project 3 notes)
- `scripts/`: Cuttlefish launch script and icon generators
- `configs/`: configuration examples
- `patches/`: small in-tree AOSP patches
- `rro/`: Runtime Resource Overlays (Settings, SystemUI, Dialer, Media, Radio)
- `vhal/`, `daemon/`, `sepolicy/`, `app/`: Project 2 code
- `yocto/`: Project 3 layer and configuration

Note: the AOSP source and `out/` are not in this repo (139 GB+).

### RRO result
`rro/CarSettingsRRO` is a static Runtime Resource Overlay for CarSettings (`com.android.car.settings`).
It renames the "Sound" and "Display" entries to "Sound (RRO test)" and "Display (RRO test)".

- Module: `EminCarSettingsRRO` (`runtime_resource_overlay` in `Android.bp`)
- Added to the product with `PRODUCT_PACKAGES += EminCarSettingsRRO` (see `rro/aosp_cf.mk.patch`)
- Install the module at `/mnt/aosp/vendor/emin/rro/CarSettingsRRO`
- Verify: `adb shell cmd overlay list | grep -i emin` shows `[x] com.emin.car.settings.rro`

Stop the virtual device: `HOME=/mnt/aosp/cvd_home stop_cvd`

### Project 1 - Part 2: UI customization with RROs

All changes are done as Runtime Resource Overlays plus a few small in-tree patches, so the AOSP sources stay clean.

- `rro/CarSettingsRRO` - strings, colors and icons for the Settings app
- `rro/CarSystemUIRRO` - HVAC panel and dock colors and icons
- `patches/color_palettes.patch` - global teal/dark palette (car-resource-common)
- `patches/hvac_temperature_range.patch` - HVAC range 16-32 C, Celsius default (VHAL config)
- `scripts/gen_*_icons.py` - generators for the icon set (24x24 grid, stroke 2, round caps)

Key lessons: overlayable targets need `targetName`; overlays cannot reference target dimens, so
sizes must be literals; the OEM design token RROs are not part of this product.

### Project 1 - Part 3: bottom bar and dock launcher icons
- Bottom bar redesign (SystemUI RRO): capsule HVAC +/- buttons, teal Home pill with indicator, dark bar with divider, larger outline icons (`scripts/gen_bottom_bar.py`, `scripts/gen_remaining_icons.py`).
- Dock launcher icons via RRO: Settings (in CarSettingsRRO), Dialer (`targetName=CarDialerApp`), Media (`targetName=CarMediaCommon`) - generated by `scripts/gen_launcher_icons.py`.
- Limitation: Radio icon is a PNG and not in any overlayable group, so `CarRadioRRO` stays inert (`---` in `cmd overlay list`). Changing it needs a source change, not an RRO.
- Lesson: wrong `targetName` or non-overlayable resource gives `STATE_NO_IDMAP`; debug with `idmap2 create ... --policy product` vs `--ignore-overlayable` and `aapt2 dump overlayable`.

## Project 2: Vehicle HAL, native C++ daemon and SELinux

Goal: follow a vehicle signal from a native service all the way to an Android Automotive app, and write every layer myself:
a custom VHAL vendor property, a C++ system daemon, its `init.rc` service, its SELinux policy, and a Kotlin app.
```
emin_aqid (C++ daemon, own SELinux domain)
  -> VHAL (CABIN_AQI, 0x21600A01)
  -> CarService / CarPropertyManager
  -> EminAqiApp (Kotlin priv-app) -> live value on screen
```

Details and research notes: `docs/vhal_notes.md`.

### What is in the repo

| Path | What it is |
|------|-----------|
| `vhal/EminProperties.json`, `vhal/Android.bp` | Custom vendor property `CABIN_AQI` (float 0-500, `0x21600A01`) installed into the host `vhalconfig` dir |
| `patches/cuttlefish_vhal.patch` | Adds the JSON to `vhal_proxy_server` and the Cuttlefish host package |
| `daemon/emin_aqid/` | C++ daemon (`libvhalclient`), `Android.bp`, `emin_aqid.rc` |
| `sepolicy/` | `emin_aqid.te`, `file_contexts` (vendor SELinux policy) |
| `patches/cuttlefish_sepolicy.patch` | `BOARD_VENDOR_SEPOLICY_DIRS += vendor/emin/sepolicy` |
| `app/EminAqiApp/` | Kotlin priv-app + privapp allowlist (`system_ext`) |
| `rro/aosp_cf.mk.patch` | `PRODUCT_PACKAGES` now also contains `emin_aqid EminAqiApp` |

### Design notes

- Property ID = number + group + area + type. `0x21600A01 = 0x0A01 + VENDOR (0x20000000) + GLOBAL (0x01000000) + FLOAT (0x00600000)`.
- In Cuttlefish the VHAL runs on the host (`vhal_proxy_server`), the guest connects over the network. It loads every `*.json` in `out/host/linux-x86/etc/automotive/vhalconfig`.
- The daemon writes `60 + 50*sin(step*0.3)` every 5 s with `IVhalClient::setValueSync`.
- The app needs `android.car.permission.CAR_VENDOR_EXTENSION` (`signature|privileged`): platform-signed priv-app with a privapp allowlist.

### Reproduce

1. Copy to the tree: `vhal/` -> `vendor/emin/vhal/`, `daemon/emin_aqid/` -> `vendor/emin/daemon/emin_aqid/`,
   `sepolicy/` -> `vendor/emin/sepolicy/`, `app/EminAqiApp/` -> `vendor/emin/app/EminAqiApp/`.
2. Apply `patches/cuttlefish_vhal.patch`, `patches/cuttlefish_sepolicy.patch` and `rro/aosp_cf.mk.patch` in `device/google/cuttlefish`.
3. Build with the normal command from the first section, start Cuttlefish.

### Verify
```bash
adb shell getenforce # Enforcing
adb shell getprop init.svc.emin_aqid # running
adb shell ps -AZ | grep emin_aqid # u:r:emin_aqid:s0
adb shell dmesg | grep "avc.*emin_aqid" # empty
adb shell cmd car_service get-property-value 0x21600A01 0 # value changes every 5 s
adb shell dumpsys package com.emin.aqiapp | grep CAR_VENDOR # granted=true
adb shell am start -n com.emin.aqiapp/.MainActivity # shows "Cabin AQI <value>"
```

Fast prototyping without a build: copy a new JSON into `out/host/linux-x86/etc/automotive/vhalconfig/` and restart the VM.

### Lessons learned

- A new `Android.bp` means a long Soong analysis (about an hour); content-only edits are short.
- Every init service needs its own SELinux domain (`no domain transition from u:r:init:s0` appears even in permissive mode).
- Collect all denials once with `permissive`, then use the macros `binder_use()` and `hal_client_domain(..., hal_vehicle)` instead of hand-written allows.
- A permissive client does not bypass denials made by an enforcing server domain (`hal_vehicle_default -> emin_aqid` binder call).
- Device-specific files cannot go into the generic `/system` (`artifact path requirement`); use `system_ext_specific: true`.
- `FakeVehicleHardware` does not enforce `minFloatValue/maxFloatValue` on set (600 was accepted for a 0-500 property).
- Never press `Ctrl+Z` during a build: a stopped `soong_ui` ignores signals and keeps the `out/.lock`.

Skills: AAOS Vehicle HAL, AIDL, native C++ system services, init.rc lifecycle, SELinux policy authoring, Soong/Android.bp, privapp permissions, Kotlin + CarPropertyManager.


## Project 3: Yocto Project, custom BSP layer and QEMU ARM64

Goal: understand the Linux layer underneath Android by building a minimal embedded Linux image with Yocto, then extending it with my own layer: a custom C application recipe and a kernel configuration fragment.

```
Poky (scarthgap 5.0.22) + BitBake
        |
        +-- meta-emin-bsp (my layer, priority 6)
        |       +-- emin-aqi recipe        -> /usr/bin/emin-aqi in the image
        |       +-- linux-yocto bbappend   -> can.cfg (CAN, VCAN) in the kernel
        |
        v
core-image-minimal (qemuarm64) -> runqemu -> ARM64 Linux 6.6.162 booting in QEMU
```

### What is in the repo

| Path | Purpose |
|---|---|
| yocto/meta-emin-bsp/conf/layer.conf | Layer definition |
| yocto/meta-emin-bsp/recipes-emin/emin-aqi/ | C program plus its .bb recipe |
| yocto/meta-emin-bsp/recipes-kernel/linux/ | bbappend and can.cfg kernel fragment |
| yocto/conf/local.conf.excerpt | The local.conf lines I changed |
| docs/yocto_notes.md | Step-by-step technical log |

### Design notes

- The layer sits above Poky (priority 6 vs 5), so my bbappend and recipes win on conflicts.
- The kernel is changed with a config fragment, not by editing .config: a fragment survives rebuilds and travels with the layer.
- The emin-aqi program is the Yocto twin of the Android emin_aqid daemon from Project 2 (same sine-wave AQI values).

### Reproduce

```bash
# 1. Prerequisites (Ubuntu 22.04)
sudo apt install -y gawk texinfo chrpath socat python3-git python3-jinja2 python3-subunit mesa-common-dev lz4

# 2. Poky and my layer
mkdir -p /mnt/aosp/yocto && cd /mnt/aosp/yocto
git clone -b scarthgap --depth 1 https://git.yoctoproject.org/git/poky
cp -r ~/aaos-learning/yocto/meta-emin-bsp .
source poky/oe-init-build-env build

# 3. Configuration (see yocto/conf/local.conf.excerpt)
bitbake-layers add-layer ../meta-emin-bsp
cat ~/aaos-learning/yocto/conf/local.conf.excerpt >> conf/local.conf

# 4. Build and run (first build takes several hours)
bitbake core-image-minimal
runqemu qemuarm64 nographic slirp
```

Log in as root (no password). Stop the VM with poweroff.

### Verify

```bash
zcat /proc/config.gz | grep -E "CONFIG_CAN(_VCAN|_RAW)?="   # all three =y
ls /proc/net/can                                            # CAN subsystem is live
ip link add dev vcan0 type vcan && ip link set up vcan0 && ip link show vcan0
emin-aqi                                                    # CABIN_AQI=... every 5 s
```

Expected boot log lines: vcan: Virtual CAN interface driver, can: raw protocol, can: broadcast manager protocol.

### Lessons learned

- Run source poky/oe-init-build-env build in every new terminal; without it bitbake is not found.
- Use https:// to clone Poky; the git:// port (9418) can be blocked.
- The local hash equivalence server failed to start (hashserv FileNotFoundError); disabling it (BB_HASHSERVE empty, OEBasicHash) is fine for a single-developer build.
- A recipe only builds a package; the package reaches the image only through IMAGE_INSTALL.
- Change the kernel with a config fragment plus a bbappend, then prove it with bitbake -c kernel_configme -f linux-yocto (this regenerates .config from fragments only, so manual menuconfig edits cannot hide a missing fragment).
- Use a hard MACHINE = in local.conf additions; the default MACHINE ??= keeps the first value.
- CONFIG_CAN_VCAN is not in the CAN submenu; it lives under Device Drivers, Network device support, CAN Device Drivers. Use / in menuconfig to search.
- An external USB disk can drop and come back under a new name; a shell sitting in the old mount then reports Input/output error. Open a new shell in the re-mounted path.

Skills: Yocto Project (Poky, BitBake), recipes and bbappends, custom meta-layers, cross-compiled C applications, Linux kernel configuration (menuconfig, config fragments), QEMU ARM64 bring-up, CAN bus subsystem (SocketCAN, vcan).
