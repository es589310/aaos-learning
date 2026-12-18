# Project 3 notes: Yocto, custom BSP layer, QEMU ARM64

## Concepts (post office analogy)

| Yocto term | Meaning | Analogy |
|---|---|---|
| Poky | Reference distro and toolset | The construction company |
| BitBake | Build engine that runs recipes | The foreman |
| Recipe (.bb) | How to fetch, build and install one thing | A recipe card |
| bbappend | Adds to an existing recipe without editing it | A sticky note on someone else's card |
| Layer (meta-*) | Folder of recipes and config | A binder of cards |
| BSP | Board support: kernel, bootloader, machine config | The survey of the plot and its utility lines |
| Image | The final root filesystem plus kernel | The finished building |
| QEMU | Virtual ARM64 board | A scale model of the town |

## Environment

- Host: Ubuntu 22.04, 12 cores, build dir on the 1 TB disk at /mnt/aosp/yocto
- Yocto release: scarthgap (5.0.22, LTS), Poky cloned with --depth 1
- Target: MACHINE = qemuarm64 (cortex-a57), kernel linux-yocto 6.6.162
- First full build: 4061 tasks; the kernel git fetch alone took almost 2 hours

## Steps

1. Prerequisites: apt install gawk texinfo chrpath socat python3-git python3-jinja2 python3-subunit mesa-common-dev lz4
2. Clone Poky and create the build dir:

```bash
git clone -b scarthgap --depth 1 https://git.yoctoproject.org/git/poky
source poky/oe-init-build-env build
```

3. conf/local.conf changes (see yocto/conf/local.conf.excerpt):
   MACHINE = qemuarm64, BB_NUMBER_THREADS = 6, PARALLEL_MAKE = -j6,
   hash equivalence off (BB_HASHSERVE empty, OEBasicHash), IMAGE_INSTALL:append = emin-aqi
4. Build: bitbake core-image-minimal
5. Run: runqemu qemuarm64 nographic slirp (login root, no password; exit with poweroff)

## Custom layer meta-emin-bsp

```bash
bitbake-layers create-layer ../meta-emin-bsp
bitbake-layers add-layer ../meta-emin-bsp
bitbake-layers show-layers
```

Layer priority 6, so it wins over the Poky layers (5) when files overlap.

## Recipe: emin-aqi

- recipes-emin/emin-aqi/files/emin-aqi.c: prints a simulated CABIN_AQI every 5 s (same sine wave as the Android daemon of Project 2)
- recipes-emin/emin-aqi/emin-aqi_1.0.bb: SRC_URI file://emin-aqi.c, S = WORKDIR, do_compile uses the cross compiler variables (CC, CFLAGS, LDFLAGS), do_install puts the binary in bindir
- Added to the image with IMAGE_INSTALL:append
- Result: /usr/bin/emin-aqi runs on the ARM64 target

## Kernel configuration

1. Inspect: bitbake -c kernel_configme linux-yocto, then the .config under tmp/work/.../linux-yocto/.../linux-qemuarm64-standard-build/
2. Interactive edit: bitbake -c menuconfig linux-yocto (enabled CAN bus, Raw CAN, Broadcast Manager, Virtual Local CAN Interface)
3. Turn the edit into a fragment: bitbake -c diffconfig linux-yocto (wrote fragment.cfg)
4. Keep only the =y lines in recipes-kernel/linux/linux-yocto/can.cfg
5. Attach it with recipes-kernel/linux/linux-yocto_%.bbappend:

```
FILESEXTRAPATHS:prepend := "${THISDIR}/linux-yocto:"
SRC_URI += "file://can.cfg"
```

6. Prove the fragment (not the manual edit) is what applies: bitbake -c kernel_configme -f linux-yocto and grep CONFIG_CAN in .config

## Verification on the target (QEMU)

```bash
zcat /proc/config.gz | grep -E "CONFIG_CAN(_VCAN|_RAW)?="   # =y for all three
ls /proc/net/can                                            # CAN subsystem is live
ip link add dev vcan0 type vcan && ip link set up vcan0 && ip link show vcan0
emin-aqi                                                    # CABIN_AQI=... every 5 s
```

Boot log lines that confirm it: "vcan: Virtual CAN interface driver", "can: raw protocol", "can: broadcast manager protocol".
