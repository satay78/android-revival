# crDroid 8 (Android 12.1) unofficial build: SM-T377W (`gteslte`)

This is a build-only recipe for the Samsung Galaxy Tab E 8.0 LTE SM-T377W. It describes how to build an unofficial crDroid 8 package (Android 12.1) from public sources, separately supplied proprietary files and text patches. It does not flash a device, produce a release signature or claim support for another variant. The recipe uses the AOSP test key for packaging and includes no ADB pre-authorization key. Read the [Tab E overview](README.md) first; the earlier [LineageOS 17.1 recipe](lineage-17.1.md) is the model for this one.

**Status: cr8a18 r10, a separate build-only experiment with a UTC-pinned build identity.** It is not a release and it is not the r8 recipe. No r8 result and no result of any earlier round is credited to it. r9 compiled successfully and G6 failed on padding before compare; r10 has no rebuild or comparison yet. Earlier results do not validate this recipe or its output.

The recipe records these inputs:

- the pinned manifest [`gteslte-cr8a16-pinned.xml`](../../../manifests/crdroid-8/gteslte-cr8a16-pinned.xml) (SHA-256 `e17e3ee7882c4f42ca882326b3c94aab8f8e9b80ee62b94f4b840f12b470fa4e`);
- the series [`gteslte-cr8a16-series.tsv`](../../../manifests/crdroid-8/gteslte-cr8a16-series.tsv) (SHA-256 `82c137b099cc16b5c59b36f72b2b26c8a100c082bd5c04c7c45aa03b41aec0d7`), one row per patch, with the text patches under `patches/crdroid-8/gteslte-cr8a16/`;
- the vendor tree listing [`gteslte-cr8a16-vendor-tree.tsv`](../../../manifests/crdroid-8/gteslte-cr8a16-vendor-tree.tsv) (SHA-256 `f88dce681edbc7d6f40af115b4faaa632644ecb700fd74af5d2d8dfd177f2e07`): path, mode, size and SHA-256 of all 87 files of the assembled `vendor/samsung/gteslte`;
- [`tools/verify.py`](../../../tools/verify.py), mode `gteslte-crdroid8`.

## Before you start

- Use a Linux x86_64 host with Bash, Git, Git LFS, Python 3, the Android `repo` launcher, `debugfs`, `cpio`, `zip`, `unzip`, `tar`, `flock`, `findmnt`, and the usual LineageOS/AOSP 12.1 build prerequisites. No package list beyond these is asserted here.
- Keep about 240 GiB free in the workspace filesystem before starting (the recorded earlier build estimated 200 GiB plus a 40 GiB floor; that is an estimate, not a measurement of final output size) and stop if free space falls below 40 GiB during the build.
- Plan about 2.5 hours of wall clock at `-j8` with the compiler cache off (the earlier build measured sync 31 min, tree work 11 min, build 94 min, package 2 min on one host; this host class is not otherwise recorded). The build identity is taken once from the host clock when the build block starts (§5); the recipe has no time-of-day condition.
- Before syncing, confirm that you are separately licensed and authorized to obtain and use the Samsung proprietary files this device needs. The repository records the source set and names 13 files by path, size and SHA-256; it does not carry them and does not grant a license to them. You supply those 13 files yourself in `PRIVATE_INPUT_DIR`. Do not add ADB keys, private repositories, credentials or private paths to this checkout.
- This guide deliberately has no install or flash steps.
- The cr8a18 source set sets USB debugging off on fresh data (`persist.sys.usb.config=mtp`), requires ADB host authorization and supplies no pre-authorized host key. Rooted debugging is separate: it defaults to off when no setting is saved. Where supported, the owner must explicitly enable **Rooted debugging** in Developer options. Existing saved settings are not reset by the source change. These are source defaults, not device test results.

## Evidence boundary

This experiment uses these pinned sources and separate inputs:

- **Three satay78 device and kernel forks**, each pinned by full commit SHA as the manifest `revision`, with the device-qualified build tag `crdroid-8-gteslte-cr8a18` as `upstream`:
  - `kernel/samsung/universal3475` `350b87f36dea10dd20c905bfe094c319c9e47b4b`
  - `device/samsung/gteslte` `02d719efd191a5e669db16ff72d9bb310c06f357`
  - `device/samsung/universal3475-common` `1a2a060ef7945b9f02f4d935c9b769228eda9c2f`

  The annotated tag must peel to these commits; no patch applies to them.
- **`packages/modules/adb`** from [`satay78/android_packages_modules_adb`](https://github.com/satay78/android_packages_modules_adb) at `4b6d42b69472bd84c2d359f72a92ca04f18c88f2`, tree `fdc9517f107e66148305bd157c18f7b2fa8d8251`. This preserves the legacy USB transport changes and omits the later change that turned rooted debugging on by default. No patch applies to this project.
- **`vendor/samsung`** at `78e1613093a31d6206fb76cb70c569487df78720`, fetched from `satay78/proprietary_vendor_samsung` (branch `lineage-19.1`, which lists that commit).
- **`vendor/samsung/gteslte`** at `85b273169fc6c1a7eb784af0be31bbd12a0025e8` (tag `lineage-17.1-rev3` of [`satay78/proprietary_vendor_samsung_gteslte`](https://github.com/satay78/proprietary_vendor_samsung_gteslte), tree `ca423de52b0c5a3a15ebcc206e4fbab6a8e27c06`), the same public base the 17.1 recipe uses. It is the reverted public tip and holds no stock T377W binaries. It is assembled in §3.
- **25 text patches over 11 projects**: 24 over ten public crDroid, LineageOS, AOSP and Exynos projects, plus one vendor makefile patch. Each is the `git format-patch --zero-commit` output of one commit, applied with `git apply --index` and not committed. License and provenance per patch: [`PATCH-LICENSES.md`](../../../PATCH-LICENSES.md). `vendor/lineage` takes 13 patches, ending in the identity change `CR_VERSION := 8.20-satay78`, the ADB-authentication change and patch 0013, which takes the date in `LINEAGE_VERSION` from `BUILD_DATETIME`. After patches 0001 to 0012 the `vendor/lineage` tree is `b58d7dc49f1862288a624e1e76d2eaf78a7782b3`; with 0013 it is `3ed7888ef5370cf6ab677165dd6e7c496179d95b`, the `expected_tree` of all 13 rows.
- **13 named private files** you supply (§3).

Every other project is a public upstream pin in the manifest (1,157 projects in all; the manifest has no private or SSH remote). This recipe uses no private bundles, keys or private checkout input. The device-qualified build tag identifies only the three device and kernel pins, not the ADB revision or the complete source set.

cr8a18 supersedes cr8rel-a17 as the source set. cr8rel-a17 used the rooted-debugging override and is not a reference artifact for this recipe. The unchanged vendor tree pin below is an input check, not a build result.

**W3 vendor row.** Public base `85b27316` + the vendor makefile patch + the 64 deletes of §3 + the 13 named files = tree `02ef7c4746044ac9a928a39f69dafb030ec5d1a0` (`git write-tree` of the assembled work tree in a scratch index), 87 files; `git ls-tree -r` of that tree has SHA-256 `bf4a68dc34863effa8269f7fe9a24f0384f9a42c3e8ff4b20e038f2dc90cb2b2`; the per-file path, mode, size and SHA-256 of all 87 files are the vendor listing above. `verify.py vendor` checks the tree and every listing row.

## 1. Bootstrap a fresh public tree

Run §§1 to 4 in one noninteractive Bash shell from this repository's root; §1 exports the paths later blocks use. `PRIVATE_INPUT_DIR=/absolute/path` is required, has no default, must be outside `WORKSPACE`, and holds the 13 files of §3 at the relative paths in the table. `WORKSPACE=/absolute/path` must be new and absent. `BUILD_JOBS=N` overrides the build parallelism (default 8, the recorded value).

```bash
set -euo pipefail
export GIT_TERMINAL_PROMPT=0
export REVIVAL_ROOT="$(pwd -P)"
MANIFEST="$REVIVAL_ROOT/manifests/crdroid-8/gteslte-cr8a16-pinned.xml"
SERIES="$REVIVAL_ROOT/manifests/crdroid-8/gteslte-cr8a16-series.tsv"
LISTING="$REVIVAL_ROOT/manifests/crdroid-8/gteslte-cr8a16-vendor-tree.tsv"
VENDOR_PATCH="$REVIVAL_ROOT/patches/crdroid-8/gteslte-cr8a16/vendor/samsung/gteslte/0001-gteslte-crDroid-8-T377W-vendor-makefiles.patch"
export WORKSPACE="${WORKSPACE:?Set WORKSPACE to a new absent absolute directory}"
export PRIVATE_INPUT_DIR="${PRIVATE_INPUT_DIR:?Set PRIVATE_INPUT_DIR to the directory with the 13 named files}"
export BUILD_JOBS="${BUILD_JOBS:-8}"

for v in WORKSPACE PRIVATE_INPUT_DIR; do
  case "${!v}" in /*) ;; *) printf '%s must be absolute\n' "$v" >&2; exit 1 ;; esac
done
if [[ ! "$BUILD_JOBS" =~ ^[1-9][0-9]*$ ]]; then
  printf 'BUILD_JOBS must be a positive integer\n' >&2
  exit 1
fi
case "$PRIVATE_INPUT_DIR/" in "$WORKSPACE"/*) printf 'PRIVATE_INPUT_DIR must be outside WORKSPACE\n' >&2; exit 1 ;; esac
if [ -e "$WORKSPACE" ] || [ -L "$WORKSPACE" ]; then
  printf 'WORKSPACE must be absent and not a symlink\n' >&2
  exit 1
fi
for f in "$MANIFEST" "$SERIES" "$LISTING" "$VENDOR_PATCH" "$REVIVAL_ROOT/tools/verify.py"; do
  if [ ! -f "$f" ] || [ -L "$f" ]; then
    printf 'input must be a regular file: %s\n' "${f##*/}" >&2
    exit 1
  fi
done
sum_is() { test "$(sha256sum "$1" | awk '{print $1}')" = "$2"; }
sum_is "$MANIFEST" 'e17e3ee7882c4f42ca882326b3c94aab8f8e9b80ee62b94f4b840f12b470fa4e'
sum_is "$SERIES" '82c137b099cc16b5c59b36f72b2b26c8a100c082bd5c04c7c45aa03b41aec0d7'
sum_is "$LISTING" 'f88dce681edbc7d6f40af115b4faaa632644ecb700fd74af5d2d8dfd177f2e07'
sum_is "$VENDOR_PATCH" '2a4a53174700ff8ee2bafdb47859676a619276e262b17495588e2795ead7ed7c'

# Metadata, patch hashes, expected trees, and the 13 private files by size and SHA-256.
python3 "$REVIVAL_ROOT/tools/verify.py" inputs gteslte-crdroid8 --private-input-dir "$PRIVATE_INPUT_DIR"

mkdir "$WORKSPACE"
cd "$WORKSPACE"
repo init -u 'https://github.com/crdroidandroid/android.git' \
  -b '12.1' --depth=1 --git-lfs --no-clone-bundle
# The pin was cut from this manifests revision; fail closed if the base moved.
test "$(git -C .repo/manifests rev-parse HEAD)" = '0b3f43640294ac8a52c34f93ce7e094c7d783522'
cp "$MANIFEST" .repo/manifests/gteslte-cr8a16-pinned.xml
repo init -m gteslte-cr8a16-pinned.xml
repo sync -c --no-tags --no-clone-bundle -j8 --retry-fetches=5

# The pinned manifest is the whole input: no local manifest may exist.
if [ -L .repo/local_manifests ]; then
  printf 'Refusing symlinked local manifests\n' >&2
  exit 1
fi
if [ -d .repo/local_manifests ] && [ -n "$(find .repo/local_manifests -mindepth 1 -print -quit)" ]; then
  printf 'Refusing non-empty local manifests\n' >&2
  exit 1
fi
```

The pinned manifest is selected with `repo init -m`; it is a complete manifest, not an overlay. If `repo sync` fails on a rate limit (for example HTTP 429 from the AOSP mirror), rerun the failing projects with `-j1`; never continue after a failed sync, and never substitute a branch for a pin.

## 2. Verify the checkout and apply the patches

`verify.py checkout` checks that all 1,157 manifest projects are present at their pinned commits with their public fetch and push URLs and a clean work tree. It checks the unpatched ADB tree and requires each annotated build tag to peel to its pinned commit. Every ordered patch set must yield the recorded `expected_tree` in a temporary index. Only then does `--apply` run `git apply --index` in the real work trees (no commit) and check each patched tree again. This includes the vendor makefile patch in `vendor/samsung/gteslte`.

```bash
set -euo pipefail
cd "$REVIVAL_ROOT"
python3 tools/verify.py checkout gteslte-crdroid8 --workspace "$WORKSPACE" --apply
cd "$WORKSPACE"
```

The `ls-remote` tag check needs network access to the three fork repositories. A failure stops the run; there is no success claim after a partial run.

## 3. Assemble the vendor tree

After §2, `vendor/samsung/gteslte` is the public base with the four makefiles patched and staged: `Android.bp`, `Android.mk`, `BoardConfigVendor.mk` and `gteslte-vendor.mk`. The assembly then deletes 64 public paths and copies in the 13 named files. The 64 paths are the public base files that the assembled tree does not have; one of them, `proprietary/lib/hw/sensors.universal3475.so`, reappears at `proprietary/vendor/lib/hw/sensors.universal3475.so` (and likewise `camera.vendor.exynos5.so`), so both locations are in the lists below.

Named private input (13 files; not public inputs). Each `PRIVATE_INPUT_DIR` source path is the destination path below, relative to `vendor/samsung/gteslte/`; for example `$PRIVATE_INPUT_DIR/proprietary/lib/libsec-ril.so`.

| # | Destination under `vendor/samsung/gteslte/` | Action | Size (bytes) | SHA-256 |
|---|---|---|---:|---|
| 1 | `proprietary/lib/libprotobuf-cpp-fl26.so` | new file | 714224 | `dddf8a39d72e370ac341d1f4fd96e49c82b976c2c135a2c5c347ac674995f243` |
| 2 | `proprietary/lib/libsec-ril.so` | replaces a tracked file | 3278317 | `064bfce5561dd8dd4c3f5a6529c376a030cf883540a723fe647513d9bf5b6e33` |
| 3 | `proprietary/lib/libsensorservice.so` | new file | 208180 | `dca0c1684d3045c123abfe2756ab35b8a92213fa336b8c2a994d121ee42bb6e5` |
| 4 | `proprietary/vendor/app/mcRegistry/07010000000000000000000000000000.tlbin` | replaces a tracked file | 20209 | `2bd239b2677bdb928db01524f5229b0317961e370ea344ff0a4968a333eba5f0` |
| 5 | `proprietary/vendor/app/mcRegistry/07060000000000000000000000000000.tlbin` | replaces a tracked file | 9985 | `f54578919abc14e81a4a604f4bff15e962d1001118b4093ce0644d2931013a81` |
| 6 | `proprietary/vendor/app/mcRegistry/08130000000000000000000000000000.tlbin` | replaces a tracked file | 6621 | `3d5126686ab5f059f217549de796d7f46914e55c7bd56b9699c953a0be02e3e3` |
| 7 | `proprietary/vendor/etc/wifi/nvram_mfg.txt` | replaces a tracked file | 2430 | `1339342289b5d3e4563a47ec66813033a2828aa090fa33e8677a8362dcb0337c` |
| 8 | `proprietary/vendor/etc/wifi/nvram_net.txt` | replaces a tracked file | 2439 | `d993daff4f5ebdef4068c56256f2c0f3b75410d331ed5967a1710d77dba61860` |
| 9 | `proprietary/vendor/lib/hw/camera.vendor.exynos5.so` | new file | 34648 | `82f5e4c6657ceb483b044c3453dcb744492033d8e011f361fd886285bf101b65` |
| 10 | `proprietary/vendor/lib/hw/sensors.universal3475.so` | new file | 38560 | `a8b70ab814ef0b865a50584ac330bb5f65186981c692540d9be866a42f9f60b8` |
| 11 | `proprietary/vendor/lib/libbt-vendor.so` | new file | 38896 | `86e280df6bfd18ed2438b6b44435a1a3f27221a9522c1be7b36bc88963bcb1b7` |
| 12 | `proprietary/vendor/lib/soundfx/libLifevibes_lvverx.so` | new file | 347660 | `5c7dbad3575b371277f65b620b91b0436259e0ce83076963d0f895a994659637` |
| 13 | `proprietary/vendor/lib/soundfx/libLifevibes_lvvetx.so` | new file | 495016 | `bf045cce01eb7e6368d466eabc686cda04e2683254ecea3827adf3a01d028030` |

The SHA-256 is the check. The repository does not say where to obtain these files; that is for you to establish under the license you hold.

```bash
set -euo pipefail
VENDOR_DIR="$WORKSPACE/vendor/samsung/gteslte"
test "$(git -C "$VENDOR_DIR" rev-parse HEAD)" = '85b273169fc6c1a7eb784af0be31bbd12a0025e8'
EXPECTED_STATUS='M  Android.bp
M  Android.mk
M  BoardConfigVendor.mk
M  gteslte-vendor.mk'
test "$(git -C "$VENDOR_DIR" status --porcelain --untracked-files=all)" = "$EXPECTED_STATUS"
test "$(git -C "$VENDOR_DIR" write-tree)" = 'e01310413d96af7aca56e603016e2b6fd5c32639'

# Delete the 64 public base paths that the assembled tree does not carry. Each must exist.
DELETES=(
  proprietary/etc/firmware/audience-es804-data.bin
  proprietary/etc/firmware/audience-es804-fw.bin
  proprietary/etc/firmware/plmn_delta.bin
  proprietary/etc/firmware/plmn_se13.bin
  proprietary/etc/plmn_delta.bin
  proprietary/etc/plmn_se13.bin
  proprietary/lib/hw/camera.vendor.exynos5.so
  proprietary/lib/hw/sensors.universal3475.so
  proprietary/lib/libcutils_symbol.so
  proprietary/lib/libexynoscameraexternal.so
  proprietary/lib/libsec-ril-dsds.so
  proprietary/vendor/bin/cbd
  proprietary/vendor/bin/sswap
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_NARROWBAND_BLUETOOTH_SCO_HEADSET.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_NARROWBAND_BLUETOOTH_SCO_HEADSET_NREC_ON.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_NARROWBAND_EARPIECE.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_NARROWBAND_SPEAKER.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_NARROWBAND_WIRED_HEADPHONE.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_NARROWBAND_WIRED_HEADSET.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_WIDEBAND_BLUETOOTH_SCO_HEADSET.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_WIDEBAND_BLUETOOTH_SCO_HEADSET_NREC_ON.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_WIDEBAND_EARPIECE.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_WIDEBAND_SPEAKER.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_WIDEBAND_WIRED_HEADPHONE.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Rx_ControlParams_WIDEBAND_WIRED_HEADSET.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_NARROWBAND_BLUETOOTH_SCO_HEADSET.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_NARROWBAND_BLUETOOTH_SCO_HEADSET_NREC_ON.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_NARROWBAND_EARPIECE.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_NARROWBAND_SPEAKER.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_NARROWBAND_WIRED_HEADPHONE.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_NARROWBAND_WIRED_HEADSET.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_WIDEBAND_BLUETOOTH_SCO_HEADSET.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_WIDEBAND_BLUETOOTH_SCO_HEADSET_NREC_ON.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_WIDEBAND_EARPIECE.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_WIDEBAND_SPEAKER.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_WIDEBAND_WIRED_HEADPHONE.txt
  proprietary/vendor/etc/nxp/VideoTelephony/Tx_ControlParams_WIDEBAND_WIRED_HEADSET.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_NARROWBAND_BLUETOOTH_SCO_HEADSET.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_NARROWBAND_BLUETOOTH_SCO_HEADSET_NREC_ON.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_NARROWBAND_EARPIECE.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_NARROWBAND_SPEAKER.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_NARROWBAND_WIRED_HEADPHONE.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_NARROWBAND_WIRED_HEADSET.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_WIDEBAND_BLUETOOTH_SCO_HEADSET.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_WIDEBAND_BLUETOOTH_SCO_HEADSET_NREC_ON.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_WIDEBAND_EARPIECE.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_WIDEBAND_SPEAKER.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_WIDEBAND_WIRED_HEADPHONE.txt
  proprietary/vendor/etc/nxp/WifiCalling/Rx_ControlParams_WIDEBAND_WIRED_HEADSET.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_NARROWBAND_BLUETOOTH_SCO_HEADSET.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_NARROWBAND_BLUETOOTH_SCO_HEADSET_NREC_ON.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_NARROWBAND_EARPIECE.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_NARROWBAND_SPEAKER.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_NARROWBAND_WIRED_HEADPHONE.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_NARROWBAND_WIRED_HEADSET.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_WIDEBAND_BLUETOOTH_SCO_HEADSET.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_WIDEBAND_BLUETOOTH_SCO_HEADSET_NREC_ON.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_WIDEBAND_EARPIECE.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_WIDEBAND_SPEAKER.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_WIDEBAND_WIRED_HEADPHONE.txt
  proprietary/vendor/etc/nxp/WifiCalling/Tx_ControlParams_WIDEBAND_WIRED_HEADSET.txt
  proprietary/vendor/etc/wifi/nvram_mfg.txt_FD
  proprietary/vendor/etc/wifi/nvram_net.txt_FD
  proprietary/vendor/firmware/ram_patch.fw
)
test "${#DELETES[@]}" -eq 64
for rel in "${DELETES[@]}"; do
  if [ ! -f "$VENDOR_DIR/$rel" ] || [ -L "$VENDOR_DIR/$rel" ]; then
    printf 'Expected a regular file to delete: %s\n' "$rel" >&2
    exit 1
  fi
  rm -- "$VENDOR_DIR/$rel"
done

# copy_checked KIND SIZE SHA256 PATH: KIND replace overwrites a tracked file, new must not exist.
copy_checked() {
  local kind="$1" size="$2" sha="$3" rel="$4"
  local source="$PRIVATE_INPUT_DIR/$rel" dest="$VENDOR_DIR/$rel"
  if [ ! -f "$source" ] || [ -L "$source" ]; then
    printf 'Input must be a regular non-symlink file: %s\n' "$rel" >&2
    return 1
  fi
  test "$(stat -c %s "$source")" = "$size"
  test "$(sha256sum "$source" | awk '{print $1}')" = "$sha"
  case "$kind" in
    replace) test -f "$dest" && test ! -L "$dest" ;;
    new)
      if [ -e "$dest" ] || [ -L "$dest" ]; then
        printf 'Refusing existing destination: %s\n' "$rel" >&2
        return 1
      fi
      mkdir -p "${dest%/*}"
      ;;
    *) return 1 ;;
  esac
  cp -- "$source" "$dest"
  test "$(sha256sum "$dest" | awk '{print $1}')" = "$sha"
}
copy_checked new 714224 dddf8a39d72e370ac341d1f4fd96e49c82b976c2c135a2c5c347ac674995f243 \
  proprietary/lib/libprotobuf-cpp-fl26.so
copy_checked replace 3278317 064bfce5561dd8dd4c3f5a6529c376a030cf883540a723fe647513d9bf5b6e33 \
  proprietary/lib/libsec-ril.so
copy_checked new 208180 dca0c1684d3045c123abfe2756ab35b8a92213fa336b8c2a994d121ee42bb6e5 \
  proprietary/lib/libsensorservice.so
copy_checked replace 20209 2bd239b2677bdb928db01524f5229b0317961e370ea344ff0a4968a333eba5f0 \
  proprietary/vendor/app/mcRegistry/07010000000000000000000000000000.tlbin
copy_checked replace 9985 f54578919abc14e81a4a604f4bff15e962d1001118b4093ce0644d2931013a81 \
  proprietary/vendor/app/mcRegistry/07060000000000000000000000000000.tlbin
copy_checked replace 6621 3d5126686ab5f059f217549de796d7f46914e55c7bd56b9699c953a0be02e3e3 \
  proprietary/vendor/app/mcRegistry/08130000000000000000000000000000.tlbin
copy_checked replace 2430 1339342289b5d3e4563a47ec66813033a2828aa090fa33e8677a8362dcb0337c \
  proprietary/vendor/etc/wifi/nvram_mfg.txt
copy_checked replace 2439 d993daff4f5ebdef4068c56256f2c0f3b75410d331ed5967a1710d77dba61860 \
  proprietary/vendor/etc/wifi/nvram_net.txt
copy_checked new 34648 82f5e4c6657ceb483b044c3453dcb744492033d8e011f361fd886285bf101b65 \
  proprietary/vendor/lib/hw/camera.vendor.exynos5.so
copy_checked new 38560 a8b70ab814ef0b865a50584ac330bb5f65186981c692540d9be866a42f9f60b8 \
  proprietary/vendor/lib/hw/sensors.universal3475.so
copy_checked new 38896 86e280df6bfd18ed2438b6b44435a1a3f27221a9522c1be7b36bc88963bcb1b7 \
  proprietary/vendor/lib/libbt-vendor.so
copy_checked new 347660 5c7dbad3575b371277f65b620b91b0436259e0ce83076963d0f895a994659637 \
  proprietary/vendor/lib/soundfx/libLifevibes_lvverx.so
copy_checked new 495016 bf045cce01eb7e6368d466eabc686cda04e2683254ecea3827adf3a01d028030 \
  proprietary/vendor/lib/soundfx/libLifevibes_lvvetx.so

# The assembled tree must equal the recorded tree, file for file.
cd "$REVIVAL_ROOT"
python3 tools/verify.py vendor gteslte-crdroid8 --workspace "$WORKSPACE" --private-input-dir "$PRIVATE_INPUT_DIR"
cd "$WORKSPACE"
```

`verify.py vendor` hashes every file against the listing, then writes the tree of the whole `vendor/samsung/gteslte` work tree (tracked and untracked files) into a scratch index and requires `02ef7c4746044ac9a928a39f69dafb030ec5d1a0`. It does not touch the checkout. A mismatch stops the run.

## 4. Pre-build checks

These checks come from the earlier build and must all pass before the build block runs. They create no key and no `vendor/extra/adb_keys`.

```bash
set -euo pipefail
cd "$WORKSPACE"
for name in PRODUCT_ADB_KEYS ANDROID_ADB_KEYS ADB_VENDOR_KEYS TARGET_UNOFFICIAL_BUILD_ID BUILD_NUMBER BUILD_DATETIME BUILD_USERNAME BUILD_HOSTNAME KBUILD_BUILD_USER KBUILD_BUILD_HOST KBUILD_BUILD_TIMESTAMP SELINUX_IGNORE_NEVERALLOWS; do
  if [ "${!name+x}" = x ]; then
    printf 'refused input in the environment: %s\n' "$name" >&2
    exit 1
  fi
done
if [ "${ADB_PREAUTH+x}" = x ] && [ "$ADB_PREAUTH" != 0 ]; then
  printf 'nonzero ADB_PREAUTH is refused\n' >&2
  exit 1
fi

# The build identity (CR_VERSION) and the Wi-Fi overlay come from the patches and the pinned forks.
grep -qx 'CR_VERSION := 8.20-satay78' vendor/lineage/config/version.mk
test "$(grep -c 'ro.adb.secure' vendor/lineage/config/common.mk)" = 1
grep -q 'ro.adb.secure=1$' vendor/lineage/config/common.mk
grep -q 'FrameworksResOverlayUniversal3475' device/samsung/universal3475-common/device-common.mk

# No vendor/extra directory exists: no pre-authorized key can enter the build there.
test ! -e vendor/extra

# No key file and no PRODUCT_ADB_KEYS assignment in the device or vendor inputs.
if [ -n "$(find device/samsung vendor/samsung \( -name .git -prune \) -o \( -iname adb_keys -o -iname '*adbkey*' \) -print)" ]; then
  printf 'adb key file present\n' >&2
  exit 1
fi
if grep -rIl --exclude-dir=.git PRODUCT_ADB_KEYS device/samsung vendor/samsung; then
  printf 'PRODUCT_ADB_KEYS mentioned in device/samsung or vendor/samsung\n' >&2
  exit 1
fi
```

## 5. Build with the UTC-pinned build identity

The identity is taken once, at the start of the block, from a single host-clock read: `BDT` is that epoch and must be exactly ten digits, `BUILD_DATETIME` is `BDT`, `D` is its UTC date, `BUILD_NUMBER` is `satay78.<D>`, `KBUILD_BUILD_TIMESTAMP` is derived from `BDT` alone, with the day of the month unpadded (`Fri Jan 1 00:00:00 UTC 2027`, never `Fri Jan  1 ...`), and must round-trip to it, and build user and host are `satay78`. `D`, `BUILD_NUMBER` and the timestamp text come only from `BDT`; the clock is not read again, and `BDT` is written to `build-identity.txt` for §6. `CR_VERSION` `8.20-satay78` comes from the `vendor/lineage` patch, so the expected `LINEAGE_VERSION` is exactly `crDroidAndroid-12.1-<D>-gteslte-v8.20-satay78`. Patch 0013 takes the date in that string from `BUILD_DATETIME` in the environment, with no wall-clock fallback: the build fails if it is unset or not ten digits, so the package date does not depend on when the build runs. The block has no scheduling guard: it does not look at the time of day or at the time left in the UTC day, and it fails closed instead. It sets `TZ=UTC` (the build runs under `env -i`), stops before the build unless `LINEAGE_VERSION` equals the full expected value, and after the build checks separately the identity properties in the target-files `SYSTEM/build.prop` and the OTA metadata of the install package against `BDT`, `BUILD_NUMBER` and the same expected value. Any disagreement stops the run. This differs from the earlier recipes, which pinned `BUILD_DATETIME` to the recorded time of a release build. The compiler cache is off. The block builds `target-files-package` and `otatools-package`, then cuts the install package from that target-files with the AOSP test key. It is a build-only experiment, unsigned for release.

```bash
set -euo pipefail
export WORKSPACE BUILD_JOBS
env -i ADB_PREAUTH=0 HOME="${HOME:?}" USER="${USER:-}" LOGNAME="${LOGNAME:-}" SHELL=/bin/bash \
  PATH="$PATH" WORKSPACE="$WORKSPACE" BUILD_JOBS="$BUILD_JOBS" bash -s <<'BASH'
set -eo pipefail
umask 0022
export TZ=UTC
cd "$WORKSPACE"
# The one clock read of the build; every identity value below is derived from BDT alone.
BDT=$(date -u +%s)
if [[ ! "$BDT" =~ ^[1-9][0-9]{9}$ ]]; then
  printf 'invalid BDT: %s\n' "$BDT" >&2
  exit 1
fi
D=$(LC_ALL=C date -u -d "@$BDT" +%Y%m%d)
if [[ ! "$D" =~ ^[0-9]{8}$ ]] || [ "$(LC_ALL=C date -u -d "@$BDT" +%s)" != "$BDT" ]; then
  printf 'BDT does not round-trip: %s\n' "$BDT" >&2
  exit 1
fi
BNUM="satay78.$D"
KTS=$(LC_ALL=C TZ=UTC date -u -d "@$BDT" '+%a %b %-d %H:%M:%S UTC %Y')
test "$(LC_ALL=C date -u -d "$KTS" +%s)" = "$BDT"
if [[ ! "$KTS" =~ ^(Mon|Tue|Wed|Thu|Fri|Sat|Sun)\ (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\ ([1-9]|[12][0-9]|3[01])\ [0-9]{2}:[0-9]{2}:[0-9]{2}\ UTC\ [0-9]{4}$ ]]; then
  printf 'KBUILD_BUILD_TIMESTAMP is not the canonical unpadded form: %s\n' "$KTS" >&2
  exit 1
fi
LV="crDroidAndroid-12.1-$D-gteslte-v8.20-satay78"
OUT_DIR="$WORKSPACE/out"
if [ -e "$OUT_DIR" ] || [ -L "$OUT_DIR" ]; then
  printf 'Refusing non-fresh OUT_DIR\n' >&2
  exit 1
fi
if [ -e "$WORKSPACE/build-identity.txt" ] || [ -L "$WORKSPACE/build-identity.txt" ]; then
  printf 'Refusing existing build-identity.txt\n' >&2
  exit 1
fi
printf '%s\n' "$BDT" > "$WORKSPACE/build-identity.txt"
printf 'identity: BUILD_DATETIME=%s D=%s BUILD_NUMBER=%s KBUILD_BUILD_TIMESTAMP=%s LINEAGE_VERSION=%s\n' "$BDT" "$D" "$BNUM" "$KTS" "$LV"
export OUT_DIR BUILD_DATETIME="$BDT" BUILD_NUMBER="$BNUM" KBUILD_BUILD_TIMESTAMP="$KTS"

set +e
source build/envsetup.sh || exit 1
lunch lineage_gteslte-userdebug || exit 1
set -e
GOT_LV="$(get_build_var LINEAGE_VERSION)"
if [ "$GOT_LV" != "$LV" ]; then
  printf 'LINEAGE_VERSION is %s, expected %s\n' "$GOT_LV" "$LV" >&2
  exit 1
fi
# After envsetup and lunch: vendor/lineage/build/envsetup.sh exports BUILD_USERNAME=nobody and BUILD_HOSTNAME=android-build.
export BUILD_USERNAME=satay78 BUILD_HOSTNAME=satay78 ALLOW_NINJA_ENV=true
export CCACHE_DISABLE=1 USE_CCACHE=0
test "$(get_build_var BUILD_USERNAME)" = satay78
test "$(get_build_var BUILD_HOSTNAME)" = satay78
test -z "$(get_build_var PRODUCT_ADB_KEYS)"
test -z "$(find .repo/local_manifests -mindepth 1 -type f -print -quit 2>/dev/null)"

mka target-files-package otatools-package "-j$BUILD_JOBS"

Q="$OUT_DIR/target/product/gteslte"
TF="$Q/obj/PACKAGING/target_files_intermediates/lineage_gteslte-target_files-$BNUM.zip"
Z="$Q/crDroidAndroid-12.1-$D-gteslte-v8.20-satay78.zip"
test -f "$TF" && test -d "${TF%.zip}" && test ! -e "$Z"
# kv_is TEXT KEY WANT: KEY is assigned exactly once in TEXT, to exactly WANT.
kv_is() {
  printf '%s\n' "$1" | awk -v k="$2" -v w="$3" 'index($0, k "=") == 1 { n++; if (substr($0, length(k) + 2) == w) ok++ } END { exit !(n == 1 && ok == 1) }' ||
    { printf 'check failed: %s is not assigned exactly once to the expected value\n' "$2" >&2; return 1; }
}
# Reported properties of the target-files, checked before the install package exists.
SYSP="$(cat "${TF%.zip}/SYSTEM/build.prop")"
kv_is "$SYSP" ro.build.date.utc "$BDT"
kv_is "$SYSP" ro.build.version.incremental "$BNUM"
kv_is "$SYSP" ro.crdroid.build.version "$LV"
kv_is "$SYSP" ro.crdroid.display.version 'crDroidAndroid-12.1-gteslte-v8.20-satay78'
kv_is "$SYSP" ro.modversion '8.20-satay78'
kv_is "$SYSP" ro.build.user satay78
kv_is "$SYSP" ro.build.host satay78
PATH="$OUT_DIR/host/linux-x86/bin/:system/extras/ext4_utils/:$OUT_DIR/soong/host/linux-x86/bin/:$PATH" \
  "$OUT_DIR/host/linux-x86/bin/ota_from_target_files" --verbose \
  --extracted_input_target_files "${TF%.zip}" --path "$OUT_DIR/host/linux-x86" --backup=true \
  -k build/make/target/product/security/testkey "$TF" "$Z"
test -s "$Z"
# OTA metadata of the install package, checked on its own against BDT and BNUM.
test "${Z##*/}" = "$LV.zip"
META="$(unzip -p "$Z" META-INF/com/android/metadata)"
kv_is "$META" post-timestamp "$BDT"
kv_is "$META" post-build-incremental "$BNUM"
kv_is "$META" pre-device gteslte,gtesltetmo,gtesltebmc
BASH
```

## 6. Check the produced artifacts

```bash
set -euo pipefail
cd "$WORKSPACE"
BDT="$(cat build-identity.txt)"
if [[ ! "$BDT" =~ ^[1-9][0-9]{9}$ ]]; then
  printf 'invalid build-identity.txt\n' >&2
  exit 1
fi
D=$(LC_ALL=C date -u -d "@$BDT" +%Y%m%d)
KTS=$(LC_ALL=C TZ=UTC date -u -d "@$BDT" '+%a %b %-d %H:%M:%S UTC %Y')
PRODUCT_OUT="$WORKSPACE/out/target/product/gteslte"
test -d "$PRODUCT_OUT" && test ! -L "$PRODUCT_OUT"
test -f "$PRODUCT_OUT/boot.img" && test -f "$PRODUCT_OUT/recovery.img"
ZIP="$PRODUCT_OUT/crDroidAndroid-12.1-$D-gteslte-v8.20-satay78.zip"
test -f "$ZIP"
for n in boot recovery; do
  test "$(unzip -p "$ZIP" "$n.img" | sha256sum | awk '{print $1}')" = "$(sha256sum "$PRODUCT_OUT/$n.img" | awk '{print $1}')"
done
# The kernel carries the pinned build timestamp in the two driver strings the build-stamp commit changed.
VMLINUX="$PRODUCT_OUT/obj/KERNEL_OBJ/vmlinux"
for s in 'Compiled in drivers/net/wireless/bcmdhd_1_77 on ' 'MobiCore Driver, Build: '; do
  all=$(grep -a -o -F "$s" "$VMLINUX" | wc -l)
  stamped=$(grep -a -o -F "$s$KTS" "$VMLINUX" | wc -l)
  test "$all" -ge 1 && test "$all" = "$stamped"
done
# No key material in the package.
if unzip -Z1 "$ZIP" | grep -i -E 'adb_keys|adbkey'; then
  printf 'key-like entry in the package\n' >&2
  exit 1
fi
printf 'Artifacts:\n'
stat -c '%n %s bytes' "$ZIP" "$PRODUCT_OUT/boot.img" "$PRODUCT_OUT/recovery.img"
sha256sum "$ZIP" "$PRODUCT_OUT/boot.img" "$PRODUCT_OUT/recovery.img"
```

## Validated result and evidence record

No cr8a18 r10 build result is recorded: r9 compiled successfully and G6 failed on padding before compare, and r10 has no rebuild or comparison yet. W3 runs this guide on a clean host using this repository and the 13 named private files. A build result does not establish boot, hardware behavior, release signing or recovery. Record device results only for the exact artifact tested.

```text
Device / codename: SM-T377W (gteslte)
Android / ROM / round: Android 12.1 / crDroid 8 / cr8a18 r10 build-only experiment (UTC-pinned build identity; not a release; no r8 result credited)
Source access: restricted or unavailable: 13 named stock/vendor files
Manifest and revisions: manifests/crdroid-8/gteslte-cr8a16-pinned.xml (SHA-256 e17e3ee7882c4f42ca882326b3c94aab8f8e9b80ee62b94f4b840f12b470fa4e); series SHA-256 82c137b099cc16b5c59b36f72b2b26c8a100c082bd5c04c7c45aa03b41aec0d7; vendor base 85b273169fc6c1a7eb784af0be31bbd12a0025e8; patch order: series order, applied with git apply --index
Vendor assembly: not run for cr8a18; expected tree 02ef7c4746044ac9a928a39f69dafb030ec5d1a0, 87 files
Build result: r9 compiled successfully; r10 not rebuilt
Artifact: none credited
Output match: not compared; r9 G6 failed on padding before compare, r10 has no comparison yet, no matching cr8a18 reference artifact
Runtime: not tested
Open checks: r10 rebuild and comparison, W3 rebuild, boot and hardware
Recovery: not tested
```

## Diagnostics and evidence boundary

- **`verify.py inputs` rejects a private file:** the size or SHA-256 differs from the table in §3. Do not substitute another file or edit the listing.
- **`verify.py checkout` fails the tag check:** the annotated build tag `crdroid-8-gteslte-cr8a18` is missing from a fork or does not peel to the pinned commit. Stop; do not fetch a branch instead.
- **`verify.py checkout` fails on a dirty tree:** the workspace is not fresh. Start again in a new `WORKSPACE`.
- **`verify.py vendor` fails:** compare the assembled tree with the listing by path, mode, size and SHA-256 (the tool names the first differing file). A leftover file from an earlier attempt also fails it; reassemble in a fresh workspace.
- **The build stops on a missing Samsung blob:** check that §3 completed, including `verify.py vendor`, in this workspace. Never substitute files other than the 13 named ones.
- **The build identity block stops on `invalid BDT`, `BDT does not round-trip` or `Refusing existing build-identity.txt`:** the clock read was not ten digits or did not round-trip, or the workspace already holds a build identity. Start again in a new `WORKSPACE`.
- **The build identity block stops on `LINEAGE_VERSION is ..., expected ...`:** the date in the built version differs from `BDT` or the version is not `crDroidAndroid-12.1-<D>-gteslte-v8.20-satay78`. Nothing was built yet. Do not edit the expected value; start again in a new `WORKSPACE`.
- **A `kv_is` check stops the block after the build:** a property or OTA metadata value differs from `BDT`, `BUILD_NUMBER` or the expected `LINEAGE_VERSION`, or is assigned more than once. Keep the output; the package is not usable for any claim.

## Credits and licenses

This recipe stands on other people's work. crDroid Android Project and LineageOS (the platform, `vendor/lineage`, device and hardware projects), AOSP, and the `samsungexynos3475` and `Exynos3475` projects whose device, kernel, hardware and vendor trees the satay78 forks continue. The vendor base is `satay78/proprietary_vendor_samsung_gteslte`. The `hardware/lineage/interfaces` patch is lavenly's patch, the commit `ac00955c0999ad03350d05228c6d6b87a5fc1233` recorded in `samsungexynos3475/android_patches` `ee9f4a9` (lineage-19.1), imported unchanged. Patch 0001 of `device/lineage/sepolicy` copies LineageOS 19.1 policy unchanged. Per-commit credits for the three forks are in their build-tag messages. Named upstream bases there include `Exynos3475/android_kernel_samsung_exynos3475` `79398b21fcd7` by lzzy12, the `samsungexynos3475` kernel `lineage-19.1_ext4-backport` at `3192493dc1a3` (committed by lavenly), the device tree base `299683b8c32d` ("init lineage 17") by Ivy, `LineageOS/android_hardware_lineage_compat` `004fc532309b` by dianlujitao, and the common tree base `c420214f5c40` by lavenly.

The patches in this repository are licensed under the license of the files they modify; see [`PATCH-LICENSES.md`](../../../PATCH-LICENSES.md). That file grants no right to any Samsung proprietary file, and the 13 named files are not in this repository.
