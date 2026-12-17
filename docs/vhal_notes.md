# VHAL notes (Project 2, Part 1: research)

Source: AOSP android-17.0.0_r1, target aosp_cf_x86_64_auto.

## Property ID anatomy (32-bit)
`ID = number + group + area + type`
- group: SYSTEM 0x10000000, VENDOR 0x20000000 (mask 0xf0000000)
- area: WINDOW 0x03000000, SEAT 0x05000000, DOOR 0x06000000
- type: BOOLEAN 0x00200000, INT32 0x00400000, FLOAT 0x00600000, MIXED 0x00E00000
- HVAC_TEMPERATURE_SET = 0x0503 + SYSTEM + SEAT + FLOAT = 0x15600503
- VENDOR_EXTENSION_FLOAT_PROPERTY = 0x102 + VENDOR + SEAT + FLOAT = 0x25600102
Definitions live in `hardware/interfaces/automotive/vehicle/aidl_property/.../VehicleProperty.aidl`
(standard, same in every AAOS car). Vendor examples: `aidl/impl/current/utils/test_vendor_properties/.../TestVendorProperty.aidl`.
`2.0/` is the legacy HIDL tree, `aidl/` is current.

## Config catalog (JSON)
`aidl/impl/current/default_config/config/{DefaultProperties,TestProperties}.json`
- `areas[].areaId` must match what clients ask for (e.g. float vendor prop uses HVAC_LEFT=0x31, HVAC_RIGHT=0x44).
- HVAC_TEMPERATURE_SET `configArray [160,320,5,600,920,10]` = Celsius min/max/step x10, Fahrenheit min/max/step x10.
- Installed by `prebuilt_etc` (`sub_dir: automotive/vhalconfig/`).

## Cuttlefish specifics
VHAL runs on the HOST: `out/host/linux-x86/bin/vhal_proxy_server <config dir> 192.168.98.1:9300 unix:///tmp/vsock_3_1000/vm.vsock_9300`.
Config dir: `out/host/linux-x86/etc/automotive/vhalconfig` (Default, Test, VendorClusterTest JSONs).
The guest connects over the network (this is why ufw blocking cvd-ebr caused a boot loop).
On a real car the VHAL implementation talks to ECUs over CAN/MCU instead.

## Signal path: app -> VHAL (get)
1. `CarPropertyManager.getProperty` (car-lib/.../hardware/property/CarPropertyManager.java:2355 -> mService.getProperty)
2. `CarPropertyService.getProperty` (service/.../CarPropertyService.java:925 -> mPropertyHalService.getProperty)
3. `PropertyHalService.getProperty` (service/.../hal/PropertyHalService.java:1226 -> mVehicleHal.get)
4. `VehicleHal.get` (service/.../hal/VehicleHal.java:1151/1267 -> getValueWithRetry:518 -> `mVehicleStub.get().get(...)`)
   `VehicleStub` (service/.../VehicleStub.java) is abstract: `AidlVehicleStub` (AIDL IVehicle, used here), `HidlVehicleStub` (legacy HIDL), `fakevhal/FakeVehicleStub` (in-process fake).
5. host vhal_proxy_server -> FakeVehicleHardware (values in memory)
Set path: CarPropertyManager.java:3048 (mService.setProperty) ... PropertyHalService.java:1308 (mVehicleHal.set).

## Live experiments (adb)
- `cmd car_service list-vhal-props` prints decimal IDs (0x25600102 = 627048706).
- `cmd car_service get-property-value 0x15600503 1` -> 18.5 CELSIUS
- `cmd car_service get-property-value 0x25600102 49` -> 1.0 (wrong area 1 fails: area must match config)
- `cmd car_service set-property-value 0x23400103 1 5` then get -> 5 (vendor INT prop works read/write from shell)

## Part 2: custom vendor property CABIN_AQI
- ID `0x21600A01` (= 559942145) = 0x0A01 + VENDOR + GLOBAL(0x01000000) + FLOAT. Float, 0-500, default 35.0, READ_WRITE, ON_CHANGE.
- Defined in `vhal/EminProperties.json` (JSON `property` accepts a plain decimal int when no named constant exists).
- `FakeVehicleHardware::loadPropConfigsFromDir` loads every `*.json` in the vhalconfig dir, so a new file is enough.
- Prototype without build: copy JSON to `out/host/linux-x86/etc/automotive/vhalconfig/`, restart the VM.
- Build wiring: `vhal/Android.bp` (`prebuilt_etc_host`, installed to `automotive/vhalconfig/`) + one line each in
  `device/google/cuttlefish/build/Android.bp` and `host/commands/vhal_proxy_server/Android.bp` (`patches/cuttlefish_vhal.patch`).
- Verified: `cmd car_service get-property-value 0x21600A01 0` -> 35.0; set 120.5 -> 120.5.
- Finding: set 600 (above max 500) is accepted; the fake HAL does not enforce minFloatValue/maxFloatValue on set.

## Part 3: native C++ daemon `emin_aqid`
- `daemon/emin_aqid/{emin_aqid.cpp,Android.bp,emin_aqid.rc}` (copy to `vendor/emin/daemon/`).
- Uses `libvhalclient` (`IVhalClient::tryCreate`, `createHalPropValue`, `setFloatValues`, `setValueSync`), `vendor: true`, defaults `vhalclient_defaults`.
- Modeled on `packages/services/Car/cpp/security/vehicle_binding_util`.
- Writes CABIN_AQI = 60 + 50*sin(0.3*step) every 5 s.
- `m emin_aqid` installs to `out/target/product/vsoc_x86_64_only/vendor/bin/`; tested via `adb push` to /data/local/tmp (runs in `su` domain, SELinux not involved yet).
- Result: logcat `emin_aqid: CABIN_AQI=...`, `cmd car_service get-property-value 0x21600A01 0` shows changing values.

## Part 4: init.rc lifecycle
- `daemon/emin_aqid/emin_aqid.rc`: `service emin_aqid /vendor/bin/emin_aqid`, `class late_start`, `user system`, `group system` (no `disabled`, not `oneshot` so init restarts it).
- `emin_aqid` added to `PRODUCT_PACKAGES` in `aosp_cf.mk` (installs binary + rc into /vendor).
- First boot result: `init: Could not start service 'emin_aqid' ... no domain transition from u:r:init:s0` (this error appears even in permissive mode: every service needs its own domain).
- Lifecycle test: `adb shell pkill emin_aqid` -> init restarted it immediately (pid 734 -> 5117).

## Part 5: SELinux policy (vendor/emin/sepolicy)
- `emin_aqid.te`: `type emin_aqid, domain;` `type emin_aqid_exec, exec_type, vendor_file_type, file_type;` `init_daemon_domain(emin_aqid)`.
- `file_contexts`: `/vendor/bin/emin_aqid u:object_r:emin_aqid_exec:s0`.
- Wired in with `BOARD_VENDOR_SEPOLICY_DIRS += vendor/emin/sepolicy` (`patches/cuttlefish_sepolicy.patch`).
- Round 1 used `permissive emin_aqid;` to collect all denials at once (dmesg `avc: denied`):
  binder call -> servicemanager; service_manager find hal_vehicle_service; binder call/transfer -> hal_vehicle_default;
  and hal_vehicle_default -> emin_aqid binder call (permissive=0, because the VHAL domain is enforcing: setValueSync failed even though our domain was permissive).
- Fix with macros instead of hand-written allows: `binder_use(emin_aqid)` and `hal_client_domain(emin_aqid, hal_vehicle)`; `permissive` removed.
- Result (Enforcing): no `avc: denied` for emin_aqid, CABIN_AQI updates every 5 s.
- Lesson: a permissive client domain does not bypass enforcing denials made by the other side (server domain).

## Part 6: Kotlin car app `EminAqiApp`
- `app/EminAqiApp/`: `Android.bp`, `AndroidManifest.xml`, `com.emin.aqiapp.xml` (privapp allowlist), `src/com/emin/aqiapp/MainActivity.kt`.
- `Car.createCar(...)` -> `CarPropertyManager` -> `registerCallback` on 0x21600A01 (+ `getFloatProperty` for the first value); shows "Cabin AQI <value>", green <50, yellow <100, red otherwise.
- Vendor property needs `android.car.permission.CAR_VENDOR_EXTENSION` (`signature|privileged`), so the app is a platform-signed priv-app with an allowlist
  (`privileged: true`, `certificate: "platform"`, `platform_apis: true`, `libs: ["android.car-system-stubs"]`).
- Build error: `Device makefile produces files inside ... car_generic_system.mk's artifact path requirement`
  (offending `system/priv-app/...`). Cuttlefish's /system is generic; device-specific files must go to another partition:
  fixed with `system_ext_specific: true` on both the app and the allowlist (`/system_ext/priv-app`, `/system_ext/etc/permissions`).
- Verified: `dumpsys package com.emin.aqiapp` -> `CAR_VENDOR_EXTENSION: granted=true`; screen shows live value changing every 5 s.
- Full chain: emin_aqid -> VHAL -> CarService -> CarPropertyManager -> app.
