# Problems and Solutions

| Problem | Symptom | Fix |
|---|---|---|
| NTFS disk | Slow, unsuitable for AOSP | Backed up, reformatted as ext4, mounted by UUID with `nofail` in fstab |
| `repo` not found | `Unable to locate package repo` | Installed the launcher via curl to `/usr/local/bin/repo` |
| `repo init` error | `/usr/local/etc/gitconfig` error | `sudo mkdir -p /usr/local/etc && sudo touch /usr/local/etc/gitconfig` |
| HTTP 429 | Rate limit during `repo sync` | Removed the affected project dirs and re-synced with `-j1`, then `-j2` |
| Out of memory | `Killed`, exit 137, OOM, system freezes | Moved swap to NVMe (32G + 48G), set `SOONG_INCREMENTAL_ANALYSIS=false` |
| Swap thrashing on HDD | `wa` 60-80%, `b` 21-22 in vmstat | Moved swap from HDD to NVMe |
| Battery died | Laptop shut down mid-build | Resumed with the same commands; used `systemd-inhibit` to block sleep |
| `ninja may be stuck` | Warning message | Harmless, the build continued |
| `crosvm is not supported` | `capability_query.py` missing | Built and installed `cuttlefish-base` and `cuttlefish-user` |
| Bazel `-Werror` | clang `gcc-install-dir-libstdcxx` error | `sudo apt install -y libstdc++-12-dev` |
| Bazel cache not deletable | `permission denied` | `chmod -R u+w ~/.cache/bazel && rm -rf ~/.cache/bazel` |
| No `lunch` menu | `No target specified` | Android 17 syntax: `lunch <product>-<release>-<variant>` |
| Git push rejected | `Password authentication is not supported` | Use a Personal Access Token instead of a password |

## Lessons learned
- `launch_cvd` is only on PATH after `lunch`.
- The build is very memory-hungry: `soong_build` needed 50+ GB during analysis.
- Harmless messages: the `fetcher_config.json` syntax error line and the depfile `ignore missing out` warning.

## RRO stage

| Problem | Symptom | Fix |
|---|---|---|
| `stop_cvd: command not found` | New terminal has no AOSP environment | `source build/envsetup.sh` and `lunch` in every new terminal |
| `stop_cvd` segfault | Could not read `/home/<user>/.cuttlefish_config.json` | VM was started with a custom HOME: `HOME=/mnt/aosp/cvd_home stop_cvd` |
| RRO not applied | `cmd overlay list` showed `---`, state `STATE_NO_IDMAP` | CarSettings declares overlayable `CarSettings`; added `android:targetName="CarSettings"` to the overlay manifest |

How I found it: `adb shell cmd overlay dump <pkg>` and `adb logcat -d | grep idmap` showed
`android:targetName "" does not match overlayable name "CarSettings"`.

## Boot loop after enabling ufw (VHAL unreachable)

- Symptom: black screen, `sys.boot_completed` never set, repeated ANRs and system_server restarts.
- Root cause: ufw blocked guest-to-host traffic on `cvd-ebr`, so the guest VHAL could not reach `vhal_proxy_server` at 192.168.98.1:9300.
- Fix: `sudo ufw allow in on cvd-ebr` (also `cvd-mtap-01`, `cvd-wifiap-01`).


## Project 3 (Yocto)

| Problem | Cause | Fix |
|---|---|---|
| bitbake: command not found | New terminal, build env not loaded | source poky/oe-init-build-env build |
| git clone via git:// hangs | Port 9418 blocked | Clone over https:// |
| hashserv FileNotFoundError in runqueue | Local hash equivalence server socket failed | BB_HASHSERVE = empty and BB_SIGNATURE_HANDLER = OEBasicHash |
| systemd-inhibit: Failed to execute | bitbake not in PATH (env not sourced) | Source the env first, then run under systemd-inhibit |
| Login incorrect in QEMU | Typed a program name at the login prompt | Log in as root, then run the program |
| Ctrl+A then X did not quit QEMU | Key combo not delivered | Run poweroff inside the guest |
| ls: Input/output error on /mnt/aosp | USB disk dropped and re-attached under a new device name | cd into the path again from a new shell; ext4 journal recovery made it consistent |
| Virtual Local CAN Interface not visible in menuconfig | It is under Device Drivers, not the CAN submenu | Search VCAN with / and jump with the result number |
