# crDroid 8 (Android 12.1) unofficial build: SM-T377W (`gteslte`)

This is a build-only recipe for the Samsung Galaxy Tab E 8.0 LTE SM-T377W. It rebuilds an unofficial crDroid 8 package (Android 12.1) from public sources, one named private input and a short series of text patches. It does not flash a device, sign a package or claim support for another variant. The package is unofficial, carries the AOSP test key only, and has no ADB pre-authorization key. Read the [Tab E overview](README.md) first; the earlier [LineageOS 17.1 recipe](lineage-17.1.md) is the model for this one.

**Status: draft, untested as a recipe.** The commands below have not been run end to end. The proof that a stranger can rebuild from this repository alone (the W3 proof) is still to run; the evidence record at the end holds placeholders until it does. An earlier build from the same sources by another route (git bundles, see the evidence boundary) exists, but it is not evidence for this recipe.

It consumes four recorded inputs and one tool:

- the pinned manifest [`gteslte-cr8a16-pinned.xml`](../../../manifests/crdroid-8/gteslte-cr8a16-pinned.xml) (SHA-256 `7510cc22273a9ab490c5abbeda4d4c8f25bd99c455656bd3c58c506f44665ef8`);
- the series [`gteslte-cr8a16-series.tsv`](../../../manifests/crdroid-8/gteslte-cr8a16-series.tsv) (SHA-256 `077d12d94728f8d19dbc569fdaeb0c9b700021583f5faefda15c0e2f848a0653`), one row per patch, with the text patches under `patches/crdroid-8/gteslte-cr8a16/`;
- the vendor tree listing [`gteslte-cr8a16-vendor-tree.tsv`](../../../manifests/crdroid-8/gteslte-cr8a16-vendor-tree.tsv) (SHA-256 `f88dce681edbc7d6f40af115b4faaa632644ecb700fd74af5d2d8dfd177f2e07`): path, mode, size and SHA-256 of all 87 files of the assembled `vendor/samsung/gteslte`;
- [`tools/verify.py`](../../../tools/verify.py), mode `gteslte-crdroid8`.

## Before you start

- Use a Linux x86_64 host with Bash, Git, Git LFS, Python 3, the Android `repo` launcher, `debugfs`, `cpio`, `zip`, `unzip`, `tar`, `flock`, `findmnt`, and the usual LineageOS/AOSP 12.1 build prerequisites. No package list beyond these is asserted here.
- Keep about 240 GiB free in the workspace filesystem before starting (the recorded earlier build estimated 200 GiB plus a 40 GiB floor; that is an estimate, not a measurement of final output size) and stop if free space falls below 40 GiB during the build.
- Plan about 2.5 hours of wall clock at `-j8` with the compiler cache off (the earlier build measured sync 31 min, tree work 11 min, build 94 min, package 2 min on one host; this host class is not otherwise recorded). The build date is taken once at build start and must stay on one UTC day to the end of the build, so the build block refuses to start with less than 150 minutes left before UTC midnight.
- Before syncing, confirm that you are separately licensed and authorized to obtain and use the Samsung proprietary files this device needs. The repository records the source set and names 13 files by path, size and SHA-256; it does not carry them and does not grant a license to them. You supply those 13 files yourself in `PRIVATE_INPUT_DIR`. Do not add ADB keys, private repositories, credentials or private paths to this checkout.
- This guide deliberately has no install or flash steps.
- Release builds ship with USB debugging off (`persist.sys.usb.config=mtp`); ADB stays off until the user turns it on in the device settings.

## Evidence boundary

The source set has five parts:

- **Three satay78 forks**, each pinned by full commit SHA as the manifest `revision`, with the build tag `crdroid-8-cr8a17` as `upstream`:
  - `kernel/samsung/universal3475` `350b87f36dea10dd20c905bfe094c319c9e47b4b`
  - `device/samsung/gteslte` `02d719efd191a5e669db16ff72d9bb310c06f357`
  - `device/samsung/universal3475-common` `1a2a060ef7945b9f02f4d935c9b769228eda9c2f`

  These commits sit on the tag; no patch applies to them.
- **`vendor/samsung`** at `78e1613093a31d6206fb76cb70c569487df78720`, fetched from `satay78/proprietary_vendor_samsung` (branch `lineage-19.1`, which lists that commit).
- **`vendor/samsung/gteslte`** at `85b273169fc6c1a7eb784af0be31bbd12a0025e8` (tag `lineage-17.1-rev3` of [`satay78/proprietary_vendor_samsung_gteslte`](https://github.com/satay78/proprietary_vendor_samsung_gteslte), tree `ca423de52b0c5a3a15ebcc206e4fbab6a8e27c06`), the same public base the 17.1 recipe uses. It is the reverted public tip and holds no stock T377W binaries. It is assembled in §3.
- **24 text patches over 11 projects**: 23 over ten public crDroid, LineageOS, AOSP and Exynos projects, plus one vendor makefile patch. Each is the `git format-patch --zero-commit` output of one commit, applied with `git apply --index` and not committed. License and provenance per patch: [`PATCH-LICENSES.md`](../../../PATCH-LICENSES.md). `vendor/lineage` takes 12 patches, ending in the release identity `CR_VERSION := 8.20-satay78` and the ADB-authentication change.
- **13 named private files** you supply (§3).

Every other project is a public upstream pin in the manifest (1,157 projects in all; the manifest has no private remote and no ssh remote). This recipe has no private bundles, keys or private checkout input. The build tag `crdroid-8-cr8a17` is a name for the three fork pins; `verify.py checkout` fails if the tag is absent from a fork or does not peel to its pin.

An earlier build on 2026-12-26 produced `crDroidAndroid-12.1-20261226-gteslte-v8.20-satay78.zip` (734,452,933 bytes, SHA-256 `e2480e719666b129b28465a978671218ddd81c41718f7639eaa7a45fe1188fe6`) from the same projects, applied as git bundles instead of these patches, with the private vendor repository as the vendor tree. Treat that file as comparison metadata only. This recipe differs from it in the vendor route (public base, one patch, 64 deletes and 13 named files instead of a private vendor repository plus one private commit), and the W3 proof must show the assembled vendor tree equal to the one that build used.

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
sum_is "$MANIFEST" '7510cc22273a9ab490c5abbeda4d4c8f25bd99c455656bd3c58c506f44665ef8'
sum_is "$SERIES" '077d12d94728f8d19dbc569fdaeb0c9b700021583f5faefda15c0e2f848a0653'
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

`verify.py checkout` checks that all 1,157 manifest projects are present at their pinned commits with their public fetch and push URLs and a clean work tree; that each fork's build tag peels to its pinned commit; and that every project's ordered patch set applies in a temporary index and yields the recorded `expected_tree`. Only then does `--apply` run `git apply --index` in the real work trees (no commit) and check each tree again. This includes the vendor makefile patch in `vendor/samsung/gteslte`.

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

# The release identity and the Wi-Fi overlay come from the patches and the pinned forks.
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

## 5. Build with the release identity

The identity is taken once, at build start: `BUILD_DATETIME` is the epoch then, `D` is its UTC date, `BUILD_NUMBER` is `satay78.<D>`, `KBUILD_BUILD_TIMESTAMP` is derived from the epoch, and build user and host are `satay78`. `CR_VERSION` `8.20-satay78` comes from the `vendor/lineage` patch. The package date comes from the host clock at build time, so the build must finish on the same UTC day; a rebuild on another day differs from any earlier build in the date-derived names and properties. The block sets `TZ=UTC` (the build runs under `env -i`) and asserts that `LINEAGE_VERSION` carries the same date as `BUILD_NUMBER`. This is a deviation from the earlier recipes, which pinned `BUILD_DATETIME` to the recorded time of a release build: crDroid 8 takes the date in `LINEAGE_VERSION` from the host clock, so a pinned older epoch cannot agree with it. The compiler cache is off. The block builds `target-files-package` and `otatools-package`, then cuts the install package from that target-files with the AOSP test key. It is unsigned for release.

```bash
set -euo pipefail
export WORKSPACE BUILD_JOBS
env -i ADB_PREAUTH=0 HOME="${HOME:?}" USER="${USER:-}" LOGNAME="${LOGNAME:-}" SHELL=/bin/bash \
  PATH="$PATH" WORKSPACE="$WORKSPACE" BUILD_JOBS="$BUILD_JOBS" bash -s <<'BASH'
set -eo pipefail
umask 0022
export TZ=UTC
cd "$WORKSPACE"
now=$(date -u +%s)
left=$(( ((now / 86400 + 1) * 86400 - now) / 60 ))
if [ "$left" -lt 150 ]; then
  printf 'HOLD: %s minutes to UTC midnight, need at least 150\n' "$left" >&2
  exit 3
fi
BDT=$(date -u +%s)
D=$(LC_ALL=C date -u -d "@$BDT" +%Y%m%d)
BNUM="satay78.$D"
KTS=$(LC_ALL=C TZ=UTC date -u -d "@$BDT" '+%a %b %e %H:%M:%S UTC %Y')
test "$(LC_ALL=C date -u -d "$KTS" +%s)" = "$BDT"
OUT_DIR="$WORKSPACE/out"
if [ -e "$OUT_DIR" ] || [ -L "$OUT_DIR" ]; then
  printf 'Refusing non-fresh OUT_DIR\n' >&2
  exit 1
fi
printf '%s\n' "$BDT" > "$WORKSPACE/build-identity.txt"
export OUT_DIR BUILD_DATETIME="$BDT" BUILD_NUMBER="$BNUM" KBUILD_BUILD_TIMESTAMP="$KTS"

set +e
source build/envsetup.sh || exit 1
lunch lineage_gteslte-userdebug || exit 1
set -e
case "$(get_build_var LINEAGE_VERSION)" in
  *"$D"*) ;;
  *) printf 'LINEAGE_VERSION does not carry %s\n' "$D" >&2; exit 1 ;;
esac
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
PATH="$OUT_DIR/host/linux-x86/bin/:system/extras/ext4_utils/:$OUT_DIR/soong/host/linux-x86/bin/:$PATH" \
  "$OUT_DIR/host/linux-x86/bin/ota_from_target_files" --verbose \
  --extracted_input_target_files "${TF%.zip}" --path "$OUT_DIR/host/linux-x86" --backup=true \
  -k build/make/target/product/security/testkey "$TF" "$Z"
test -s "$Z"
BASH
```

## 6. Check the produced artifacts

```bash
set -euo pipefail
cd "$WORKSPACE"
BDT="$(cat build-identity.txt)"
D=$(LC_ALL=C date -u -d "@$BDT" +%Y%m%d)
KTS=$(LC_ALL=C TZ=UTC date -u -d "@$BDT" '+%a %b %e %H:%M:%S UTC %Y')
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

No result is recorded yet. The W3 proof runs this guide on a clean host with this repository's checkout and the 13 named files only, and its result replaces the placeholders below. A build result says nothing about booting, hardware, signing or release readiness; device results belong to the release notes of the build that was tested.

```text
Device / codename: SM-T377W (gteslte)
Android / ROM / round: Android 12.1 / crDroid 8 / cr8a16 recipe
Source access: restricted or unavailable: 13 named stock/vendor files
Manifest and revisions: manifests/crdroid-8/gteslte-cr8a16-pinned.xml (SHA-256 7510cc22273a9ab490c5abbeda4d4c8f25bd99c455656bd3c58c506f44665ef8); series SHA-256 077d12d94728f8d19dbc569fdaeb0c9b700021583f5faefda15c0e2f848a0653; vendor base 85b273169fc6c1a7eb784af0be31bbd12a0025e8; patch order: series order, applied with git apply --index
Vendor assembly: <W3: tree written by verify.py vendor; expected 02ef7c4746044ac9a928a39f69dafb030ec5d1a0, 87 files>
Build result: <W3: built | failed | not run>
Artifact: <W3: package name, size in bytes, SHA-256>
Output match: <W3: comparison with the 2026-12-26 package; explained and unexplained differences>
Runtime: <W3: not tested unless a device was flashed and booted>
Open checks: <W3: kernel release string, date-derived differences, flash/boot/hardware checks not run>
Recovery: <W3: not tested>
```

## Diagnostics and evidence boundary

- **`verify.py inputs` rejects a private file:** the size or SHA-256 differs from the table in §3. Do not substitute another file or edit the listing.
- **`verify.py checkout` fails the tag check:** the build tag `crdroid-8-cr8a17` is missing from a fork or does not peel to the pinned commit. Stop; do not fetch a branch instead.
- **`verify.py checkout` fails on a dirty tree:** the workspace is not fresh. Start again in a new `WORKSPACE`.
- **`verify.py vendor` fails:** compare the assembled tree with the listing by path, mode, size and SHA-256 (the tool names the first differing file). A leftover file from an earlier attempt also fails it; reassemble in a fresh workspace.
- **The build stops on a missing Samsung blob:** check that §3 completed, including `verify.py vendor`, in this workspace. Never substitute files other than the 13 named ones.
- **The build identity block holds:** `left` minutes to UTC midnight was under 150. Start the block again after midnight UTC; nothing was created before that check except the workspace.

## Credits and licenses

This recipe stands on other people's work. crDroid Android Project and LineageOS (the platform, `vendor/lineage`, device and hardware projects), AOSP, and the `samsungexynos3475` and `Exynos3475` projects whose device, kernel, hardware and vendor trees the satay78 forks continue. The vendor base is `satay78/proprietary_vendor_samsung_gteslte`. The `hardware/lineage/interfaces` patch is lavenly's patch, the commit `ac00955c0999ad03350d05228c6d6b87a5fc1233` recorded in `samsungexynos3475/android_patches` `ee9f4a9` (lineage-19.1), imported unchanged. Patch 0001 of `device/lineage/sepolicy` copies LineageOS 19.1 policy unchanged. Per-commit credits for the three forks are in their build-tag messages. Named upstream bases there include `Exynos3475/android_kernel_samsung_exynos3475` `79398b21fcd7` by lzzy12, the `samsungexynos3475` kernel `lineage-19.1_ext4-backport` at `3192493dc1a3` (committed by lavenly), the device tree base `299683b8c32d` ("init lineage 17") by Ivy, `LineageOS/android_hardware_lineage_compat` `004fc532309b` by dianlujitao, and the common tree base `c420214f5c40` by lavenly.

The patches in this repository are licensed under the license of the files they modify; see [`PATCH-LICENSES.md`](../../../PATCH-LICENSES.md). That file grants no right to any Samsung proprietary file, and the 13 named files are not in this repository.
