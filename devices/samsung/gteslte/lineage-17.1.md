# LineageOS 17.1 clean build: SM-T377W (`gteslte`)

This is a build-only recipe for the Samsung Galaxy Tab E 8.0 LTE SM-T377W. From the integration clone root, provide the two public manifest files named below, then run the seven Bash blocks in order: materialize a fresh workspace, sync and check the annotated tag, verify every project, supply the named private input (including the device tree's SM-T377W Wi-Fi input set) and apply the vendor patch, apply the HWC patches, build, and inspect the artifacts and the packed SM-T377W Wi-Fi files. It does not flash a device or claim support for another variant.

The platform lock is the public LineageOS `lineage-17.1` manifest at `c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56`. The overlay pins the device, common, kernel, vendor, toolchain, and Exynos hardware projects. The device project is pinned by the release tag on the `satay78` fork; the device tree release branch sits on upstream [`Lost-Entrepreneur439/android_device_samsung_gteslte`](https://github.com/Lost-Entrepreneur439/android_device_samsung_gteslte) `lineage-17.1` at `d3e042b0a1354d5c712903bb106cd61830c3643a`, the merge of pull request #1 ("gteslte: select Wi-Fi firmware and NVRAM by bootloader model"). The annotated `lineage-17.1-gteslte-satay78-20261225` tag is checked against public GitHub remotes by the sync block; it is not, by itself, a hardware or build-support claim. The public vendor projects fetched by the overlay XML are [`Exynos3475/android_vendor_samsung`](https://github.com/Exynos3475/android_vendor_samsung) and [`satay78/proprietary_vendor_samsung_gteslte`](https://github.com/satay78/proprietary_vendor_samsung_gteslte). Any proprietary Samsung material remains separately licensed and authorized; the 2026-12-22 validation used no extra local input beyond the public manifest inputs. Do not fetch an old local checkout or a private repository.
The lock also carries the tested platform pins for ManagedProvisioning (`0d05d437d0fa53ad7badaf068f9260be5f671b54`) and Mms (`ae83f3c2233efd63724b0339c8e2fb14a45042a5`); do not reintroduce the historical incompatible Mms pin.

## Before you start

- Use a Linux x86_64 host with Bash, Git, Python 3, the Android `repo` launcher, Git LFS, and the normal LineageOS/Android build prerequisites. The recorded operator host was Ubuntu 22.04.5 with `repo` 2.75, Git 2.34.1, and Git LFS 3.0.2; confirm `git lfs version` succeeds. No additional package requirements are asserted here.
- Leave substantial free disk space. The recorded clean sync occupied about 68 GiB; the build reservation was about 80 GiB, not a measurement of final output size. Keep roughly 250 GiB free so a failed build does not consume the floor. The recorded host had at least 25 GiB available memory and built with 16 jobs.
- Before syncing, confirm that you are separately licensed and authorized to obtain and use the Samsung proprietary input required by this device. The repository records the source set but does not grant that license or carry private credentials. This revision also needs a named private input, the 6 SM-T377W stock files listed in [Supply the named private input and apply the vendor patch](#supply-the-named-private-input-and-apply-the-vendor-patch), plus the five T377W Wi-Fi files of the device tree's SM-T377W Wi-Fi input set, which the recipe copies from those same stock files into `.local/vendor-wifi/gteslte/SM-T377W/T377WVLS3BTJ1/` in the workspace; you extract the stock files yourself from SM-T377W stock firmware T377WVLS3BTJ1, and this repository does not carry them. Do not add ADB keys, private repositories, or private paths to this checkout. Add no patch other than these three, which the recipe applies: `0001-gteslte-t377w-vendor-makefiles.patch` (SHA-256 `d42d2c3f589697d174af5733876f3f1ac4d600b6f7a11a63587ac4a78d636a93`), `0001-libvppdisplay-skip-non-gralloc-handles-when-restorin.patch` (SHA-256 `c4d19d0109fbe6e61d636e0a165da869dd730ac644abb8c5e748fa654c84348b`) and `0001-exynos3475-hwc-let-the-primary-display-use-the-G2-se.patch` (SHA-256 `f0222d5483f8a203d3078bfcf49288591c0d322847a346ab4c910f2f16941875`).
- This guide deliberately does not include install or flash steps.

## Materialize a fresh source workspace

Run the seven blocks below as one non-interactive Bash sequence from the same clone-root shell, in order. Public HTTPS fetches must not prompt for credentials, and any failed public-only sync or tag check stops the sequence; there is no private, local-clone, or project-list fallback. For manifest-only transfer input, set `MANIFEST_DIR=/absolute/path` (default: `$INTEGRATION_ROOT/manifests/lineage-17.1`); it must contain regular, non-symlink `r1-pinned.xml` and `gteslte.xml`. `WORKSPACE=/absolute/path` overrides the fresh workspace (default: `$HOME/android-revival-gteslte-17.1-r1`), and `BUILD_JOBS=N` overrides the positive build parallelism (default: `16`). The guard refuses an existing directory or symlink, so choose a new workspace name rather than reusing an old Android tree. The private-input block also reads `VENDOR_PATCH=/absolute/path` (default: `$INTEGRATION_ROOT/patches/lineage-17.1/gteslte/vendor/samsung/gteslte/0001-gteslte-t377w-vendor-makefiles.patch`) and requires `PRIVATE_INPUT_DIR=/absolute/path` (no default, outside `WORKSPACE`); set both before the sequence starts. See [Supply the named private input and apply the vendor patch](#supply-the-named-private-input-and-apply-the-vendor-patch). The HWC patch block reads `HWC_PATCH_DIR=/absolute/path` (default: `$INTEGRATION_ROOT/patches/lineage-17.1/gteslte/hardware/samsung_slsi`); see [Apply the HWC patches](#apply-the-hwc-patches).

```bash
set -e -o pipefail
export GIT_TERMINAL_PROMPT=0
INTEGRATION_ROOT="$(pwd -P)"
MANIFEST_DIR="${MANIFEST_DIR:-$INTEGRATION_ROOT/manifests/lineage-17.1}"
case "$MANIFEST_DIR" in
  /*) ;;
  *) printf 'MANIFEST_DIR must be absolute: %s\n' "$MANIFEST_DIR" >&2; exit 1 ;;
esac
test -d "$MANIFEST_DIR"
PLATFORM_INPUT="$MANIFEST_DIR/r1-pinned.xml"
OVERLAY_INPUT="$MANIFEST_DIR/gteslte.xml"
for manifest_input in "$PLATFORM_INPUT" "$OVERLAY_INPUT"; do
  if [ ! -f "$manifest_input" ] || [ -L "$manifest_input" ]; then
    printf 'Manifest input must be a regular non-symlink file: %s\n' "${manifest_input##*/}" >&2
    exit 1
  fi
done
test -s "$PLATFORM_INPUT"
test -s "$OVERLAY_INPUT"

BUILD_JOBS="${BUILD_JOBS:-16}"
if [[ ! "$BUILD_JOBS" =~ ^[1-9][0-9]*$ ]]; then
  printf 'BUILD_JOBS must be a positive integer\n' >&2
  exit 1
fi

assert_no_adb_preauth_inputs() {
  local variable
  for variable in PRODUCT_ADB_KEYS ANDROID_ADB_KEYS ADB_VENDOR_KEYS; do
    if [ "${!variable+x}" = x ]; then
      printf 'Refusing caller or lunch-derived %s environment input\n' "$variable" >&2
      return 1
    fi
  done
  if [ "${ADB_PREAUTH:-0}" != 0 ]; then
    printf 'Refusing enabled ADB_PREAUTH environment input\n' >&2
    return 1
  fi
  export ADB_PREAUTH=0
}
assert_no_adb_preauth_inputs

PLATFORM_SHA256='06faa6da35be270eba181354cc7bb70fa75b968c401d2f6bd19100befbca8ffb'
OVERLAY_SHA256='517937b07c6e59d5d0dc9d71d765bcf436dbf6481ee12ed678be794e6d6a7398'
test "$(sha256sum "$PLATFORM_INPUT" | awk '{print $1}')" = "$PLATFORM_SHA256"
test "$(sha256sum "$OVERLAY_INPUT" | awk '{print $1}')" = "$OVERLAY_SHA256"

WORKSPACE="${WORKSPACE:-$HOME/android-revival-gteslte-17.1-r1}"
case "$WORKSPACE" in
  /*) ;;
  *) printf 'WORKSPACE must be an absolute path: %s\n' "$WORKSPACE" >&2; exit 1 ;;
esac
if [ -e "$WORKSPACE" ] || [ -L "$WORKSPACE" ]; then
  printf 'Refusing existing workspace: %s\n' "$WORKSPACE" >&2
  exit 1
fi
mkdir "$WORKSPACE"
cd "$WORKSPACE"

repo init -u 'https://github.com/LineageOS/android.git' \
  -b 'lineage-17.1' --depth=1 --git-lfs

# Materialize the exact platform lock in the manifest checkout; never edit it in place.
PLATFORM_LOCK="$WORKSPACE/.repo/manifests/r1-pinned.xml"
if [ -e "$PLATFORM_LOCK" ] || [ -L "$PLATFORM_LOCK" ]; then
  cmp -s "$PLATFORM_INPUT" "$PLATFORM_LOCK" || {
    printf 'Existing platform lock differs: %s\n' "$PLATFORM_LOCK" >&2
    exit 1
  }
else
  cp "$PLATFORM_INPUT" "$PLATFORM_LOCK"
fi
test "$(sha256sum "$PLATFORM_INPUT" | awk '{print $1}')" = \
  '06faa6da35be270eba181354cc7bb70fa75b968c401d2f6bd19100befbca8ffb'
test "$(sha256sum "$PLATFORM_LOCK" | awk '{print $1}')" = \
  '06faa6da35be270eba181354cc7bb70fa75b968c401d2f6bd19100befbca8ffb'
# Select the materialized lock, not the moving branch manifest.
repo init -m r1-pinned.xml
# The lock was cut from this public manifest revision; fail closed if the base moved.
test "$(git -C "$WORKSPACE/.repo/manifests" rev-parse HEAD)" = \
  'c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56'

mkdir -p "$WORKSPACE/.repo/local_manifests"
cp "$OVERLAY_INPUT" "$WORKSPACE/.repo/local_manifests/gteslte.xml"
cmp -s "$OVERLAY_INPUT" "$WORKSPACE/.repo/local_manifests/gteslte.xml"
```

## Sync, including the annotated tag

Do not use `--force-sync`: a fresh workspace must not overwrite an existing project. Do not use `--no-tags` here. The common project is pinned to `ec9e7a3d1e0a28e43cedb54fbeecd24a42865dd1`. The same tag-only shallow fetch was validated on a fresh public-only workspace on 2026-12-22 with the earlier `lineage-17.1-gteslte-r1-clean` tag; the rev4 evidence record below states the result for this revision. It has no branch, private, local-clone, or project-list fallback: if the public tag fetch or verification fails, stop. The command uses only public HTTPS remotes named by the manifests. `repo sync -c` is intentional because the resolved manifest may carry an unused `private` upstream remote with zero consumers; it is not a prerequisite and must not be added to the checkout.

```bash
repo sync -c --no-clone-bundle -j8

TAG='lineage-17.1-gteslte-satay78-20261225'
for spec in \
  'device/samsung/gteslte 77f98fc4be66fbefec35f030b1916e769ee24c41' \
  'device/samsung/universal3475-common ec9e7a3d1e0a28e43cedb54fbeecd24a42865dd1' \
  'kernel/samsung/exynos3475 aebae461d8bd1c3c030fef6e10499e3cad4af0ef'; do
  path="${spec%% *}"
  sha="${spec##* }"
  git -C "$WORKSPACE/$path" fetch --depth=1 github \
    "refs/tags/$TAG:refs/tags/$TAG"
  test "$(git -C "$WORKSPACE/$path" cat-file -t "refs/tags/$TAG")" = tag
  test "$(git -C "$WORKSPACE/$path" rev-parse "refs/tags/$TAG^{}")" = "$sha"
done
```

The tag checks are intentionally against the live public remotes, not a local fetch from another Android tree. If sync fails while resolving a pinned revision, stop and inspect the remote and tag; do not substitute `--force-sync` or a private/local repository.

## Verify every project and the linkfile

The check collects every project path and full `HEAD` with `repo forall`, then compares that output directly with the two input XML files using Python's standard XML parser. It does not trust `REPO_LREV` as the only source of truth. The expected current lock resolves 786 platform projects plus 11 overlay projects, 797 total.

```bash
set -e -o pipefail
HEAD_CHECK="$WORKSPACE/.head-check.tsv"
repo forall -e -c '
  if [ -z "${REPO_PATH:-}" ]; then
    printf "Missing REPO_PATH\n" >&2
    exit 1
  fi
  if ! head="$(git rev-parse --verify HEAD)"; then
    printf "Cannot resolve HEAD for %s\n" "$REPO_PATH" >&2
    exit 1
  fi
  printf "%s\t%s\n" "$REPO_PATH" "$head"
' > "$HEAD_CHECK"

python3 - "$PLATFORM_INPUT" "$OVERLAY_INPUT" "$HEAD_CHECK" <<'PY'
import sys
import xml.etree.ElementTree as ET

expected = {}
for filename in sys.argv[1:3]:
    for project in ET.parse(filename).getroot().iter("project"):
        name = project.attrib.get("name", "")
        path = project.attrib.get("path") or name
        revision = project.attrib.get("revision")
        if not name or not path or not revision:
            raise SystemExit(f"{filename}: project missing name/path/revision")
        if path in expected:
            raise SystemExit(f"{filename}: duplicate project path: {path}")
        expected[path] = revision

actual = {}
with open(sys.argv[3], encoding="utf-8") as stream:
    for lineno, line in enumerate(stream, 1):
        fields = line.rstrip("\n").split("\t")
        if len(fields) != 2 or not fields[0] or not fields[1]:
            raise SystemExit(f"{sys.argv[3]}:{lineno}: invalid project record")
        path, head = fields
        if path in actual:
            raise SystemExit(f"{sys.argv[3]}:{lineno}: duplicate project path: {path}")
        actual[path] = head

missing = sorted(set(expected) - set(actual))
unexpected = sorted(set(actual) - set(expected))
mismatched = sorted(
    (path, actual[path], expected[path])
    for path in expected.keys() & actual.keys()
    if actual[path] != expected[path]
)
if missing or unexpected or mismatched:
    raise SystemExit(
        f"manifest mismatch: missing={missing}, unexpected={unexpected}, "
        f"head/revision={mismatched}"
    )
if len(expected) != 797 or len(actual) != len(expected):
    raise SystemExit(f"project count mismatch: expected={len(expected)}, actual={len(actual)}")
print(f"Verified {len(actual)}/{len(expected)} project HEADs against the input revisions.")
PY

test -L "$WORKSPACE/kernel/samsung/universal3475"
test "$(readlink "$WORKSPACE/kernel/samsung/universal3475")" = exynos3475
test -d "$WORKSPACE/kernel/samsung/exynos3475"

# The vendor pin is the reverted public tip; its tree must equal the upstream tree.
test "$(git -C "$WORKSPACE/vendor/samsung/gteslte" rev-parse HEAD)" = \
  '85b273169fc6c1a7eb784af0be31bbd12a0025e8'
test "$(git -C "$WORKSPACE/vendor/samsung/gteslte" rev-parse 'HEAD^{tree}')" = \
  'ca423de52b0c5a3a15ebcc206e4fbab6a8e27c06'

# The two HWC projects stay at their upstream pins; their trees are the patch bases.
test "$(git -C "$WORKSPACE/hardware/samsung_slsi/exynos" rev-parse 'HEAD^{tree}')" = \
  'bf76636e9ecdfe8011c72cdf60c38fe898cdcca7'
test "$(git -C "$WORKSPACE/hardware/samsung_slsi/exynos3475" rev-parse 'HEAD^{tree}')" = \
  'b6a5398c7e5b2af721646bdb6802ef87fdee67fe'
```

The three linkfile checks prove the overlay's kernel `linkfile` materialized as `kernel/samsung/universal3475 -> exynos3475`; they do not authorize replacing it with a hand-made symlink. The verifier rejects missing fields and duplicate paths instead of silently discarding or overwriting records.

The two vendor checks prove that `vendor/samsung/gteslte` is at the reverted public tip `85b273169fc6c1a7eb784af0be31bbd12a0025e8` of `satay78/proprietary_vendor_samsung_gteslte` `lineage-17.1` and that its tree is `ca423de52b0c5a3a15ebcc206e4fbab6a8e27c06`, the tree of the upstream `Lost-Entrepreneur439/proprietary_vendor_samsung_gteslte` `lineage-17.1` tip `f1c4e0981ccc5f2bb77fa9886cc4d6edad381e86`. The reverted public tree keeps the maintainer's upstream Samsung files unchanged. This recipe changes files in it only in the next step, inside your own workspace.

The two hardware tree checks prove that `hardware/samsung_slsi/exynos` (`Exynos3475/android_hardware_samsung_slsi_exynos` at `8f1c28e36f05f8c4516b13a06bd9525d072074a8`) and `hardware/samsung_slsi/exynos3475` (`Exynos3475/android_hardware_samsung_slsi_exynos3475` at `bae71359525e180951307e70d783f9fab67ae7eb`) are unmodified upstream trees before the HWC patches apply.

## Supply the named private input and apply the vendor patch

Run this block in the same shell after the verification block. It needs two inputs:

- `VENDOR_PATCH=/absolute/path` (default: `$INTEGRATION_ROOT/patches/lineage-17.1/gteslte/vendor/samsung/gteslte/0001-gteslte-t377w-vendor-makefiles.patch`), a regular, non-symlink file with SHA-256 `d42d2c3f589697d174af5733876f3f1ac4d600b6f7a11a63587ac4a78d636a93`. It changes only `Android.mk` (defines the prebuilt `libbt-vendor-stock`, installed as `libbt-vendor.so`, unstripped, overriding `libbt-vendor`) and `gteslte-vendor.mk` (corrects the Soong namespace `vendor/samsung/gtestle` to `vendor/samsung/gteslte` and adds `PRODUCT_COPY_FILES` for the five `_t377w` Wi-Fi files). It is applied with `git apply --index`, and the resulting index tree must be `f00c769a5d3d6068ceaadfe030a7b5eafdeac371`.
- `PRIVATE_INPUT_DIR=/absolute/path` (required, no default, outside `WORKSPACE`): your own copy of the 6 files below, at their stock paths relative to the root of the `system` partition in the T377WVLS3BTJ1 `system.img` (on the device, `/system/` plus that path). For example, `$PRIVATE_INPUT_DIR/etc/wifi/bcmdhd_apsta.bin`.

Named private input (6 SM-T377W stock files, firmware T377WVLS3BTJ1; not public inputs):

| # | Destination under `vendor/samsung/gteslte/` | Stock source path (`system` partition) | Size (bytes) | SHA-256 | SHA-1 |
|---|---|---|---:|---|---|
| 1 | `proprietary/vendor/etc/wifi/bcmdhd_apsta_t377w.bin` | `etc/wifi/bcmdhd_apsta.bin` | 480674 | `b333ffe8fc3c1f72cd45fc56b8a9a964f8415b4f0dcb4609cb46677c3039ffd6` | `7a1f422c3183480ff27b0c79baa09c7760328e99` |
| 2 | `proprietary/vendor/etc/wifi/bcmdhd_mfg_t377w.bin` | `etc/wifi/bcmdhd_mfg.bin` | 519751 | `abcf0cc81b84d9778a9cb8b4f0ababa18f81e0add79f8d156d29885903add5d4` | `632d8c284a3b28cac81bb510419994747403eb5c` |
| 3 | `proprietary/vendor/etc/wifi/bcmdhd_sta_t377w.bin` | `etc/wifi/bcmdhd_sta.bin` | 618596 | `7f00a16adbdac496c09dbc0fac1114d279cc6a192179b6e35c473d5e3224c3c3` | `0743acbaff6c9a95a4432fcf7172125a1c538bc7` |
| 4 | `proprietary/vendor/etc/wifi/nvram_mfg_t377w.txt` | `etc/wifi/nvram_mfg.txt` | 2430 | `1339342289b5d3e4563a47ec66813033a2828aa090fa33e8677a8362dcb0337c` | `2c82dbe6b5f2a568f39581ba888e161fb9e9d7bb` |
| 5 | `proprietary/vendor/etc/wifi/nvram_net_t377w.txt` | `etc/wifi/nvram_net.txt` | 2439 | `d993daff4f5ebdef4068c56256f2c0f3b75410d331ed5967a1710d77dba61860` | `18b0d2cd558d8944bd2cf8fa09d19ba4f990c23b` |
| 6 | `proprietary/vendor/lib/libbt-vendor.so` | `vendor/lib/libbt-vendor.so` | 38896 | `86e280df6bfd18ed2438b6b44435a1a3f27221a9522c1be7b36bc88963bcb1b7` | `ef9b15022eb5caa127a54cfa320f7a154c075335` |

The SHA-256 is the check; the SHA-1 is listed for comparison with older records. The `_t377w` names are this recipe's destination names, not stock names.

Device-tree SM-T377W Wi-Fi input set (private, not public inputs): the device tree's `device.mk` reads the folder `.local/vendor-wifi/gteslte/SM-T377W/T377WVLS3BTJ1/`, relative to the build root (here `$WORKSPACE`). When that folder exists it must hold all five files below, or the build stops with `Incomplete SM-T377W Wi-fi input set`. The build then packs the five files at `/vendor/etc/wifi/gteslte/SM-T377W/` and installs `/vendor/etc/init/init.gteslte.t377w.rc`, which binds them over the five shared Wi-Fi files in `/vendor/etc/wifi/` when the bootloader version starts with `T377W`. Without the folder the build still succeeds, but the image carries only the shared default Wi-Fi files, which do not work on the SM-T377W. The block below copies the five files from `PRIVATE_INPUT_DIR`, under their stock names, into that folder and checks every SHA-256 before the build; the artifact check after the build checks the five packed files.

| # | File in `$WORKSPACE/.local/vendor-wifi/gteslte/SM-T377W/T377WVLS3BTJ1/` | Stock source path (`system` partition) | Packed at (on the device) | SHA-256 |
|---|---|---|---|---|
| 7 | `bcmdhd_apsta.bin` | `etc/wifi/bcmdhd_apsta.bin` (row 1) | `/vendor/etc/wifi/gteslte/SM-T377W/bcmdhd_apsta.bin` | `b333ffe8fc3c1f72cd45fc56b8a9a964f8415b4f0dcb4609cb46677c3039ffd6` |
| 8 | `bcmdhd_mfg.bin` | `etc/wifi/bcmdhd_mfg.bin` (row 2) | `/vendor/etc/wifi/gteslte/SM-T377W/bcmdhd_mfg.bin` | `abcf0cc81b84d9778a9cb8b4f0ababa18f81e0add79f8d156d29885903add5d4` |
| 9 | `bcmdhd_sta.bin` | `etc/wifi/bcmdhd_sta.bin` (row 3) | `/vendor/etc/wifi/gteslte/SM-T377W/bcmdhd_sta.bin` | `7f00a16adbdac496c09dbc0fac1114d279cc6a192179b6e35c473d5e3224c3c3` |
| 10 | `nvram_mfg.txt` | `etc/wifi/nvram_mfg.txt` (row 4) | `/vendor/etc/wifi/gteslte/SM-T377W/nvram_mfg.txt` | `1339342289b5d3e4563a47ec66813033a2828aa090fa33e8677a8362dcb0337c` |
| 11 | `nvram_net.txt` | `etc/wifi/nvram_net.txt` (row 5) | `/vendor/etc/wifi/gteslte/SM-T377W/nvram_net.txt` | `d993daff4f5ebdef4068c56256f2c0f3b75410d331ed5967a1710d77dba61860` |

These five files come from the same stock firmware, T377WVLS3BTJ1, as rows 1 to 6.

Public camera input (not private): the same block copies two J2 camera files from the public project the overlay already pins at `vendor/samsung`, `Exynos3475/android_vendor_samsung` at `12a1fb3e1fb16099f1382b64227de2114daefa36`. They overwrite two tracked files of the reverted tree.

| Destination under `vendor/samsung/gteslte/` | Source in the workspace | Size (bytes) | SHA-256 |
|---|---|---:|---|
| `proprietary/lib/hw/camera.vendor.exynos5.so` | `vendor/samsung/j2lte/proprietary/lib/hw/camera.vendor.exynos5.so` | 13748 | `f559a84b09fff8a6e118a346c06b60bbd07535464f5f455c71b476a7b558a2a0` |
| `proprietary/lib/libexynoscameraexternal.so` | `vendor/samsung/j2lte/proprietary/lib/libexynoscameraexternal.so` | 177720 | `f702fc8d20c8afafc7094a8393ede3ee03bab500c1f8a97540fc6f78fd7f2051` |

This revision does not supply copies at `proprietary/vendor/lib/hw/camera.vendor.exynos5.so` or `proprietary/vendor/lib/libexynoscameraexternal.so`; no makefile line in the vendor project references those two paths. Leaving them out is subject to the next recipe build proving the installed file set unchanged.

```bash
set -e -o pipefail
VENDOR_DIR="$WORKSPACE/vendor/samsung/gteslte"
DONOR_DIR="$WORKSPACE/vendor/samsung/j2lte"
VENDOR_PATCH="${VENDOR_PATCH:-$INTEGRATION_ROOT/patches/lineage-17.1/gteslte/vendor/samsung/gteslte/0001-gteslte-t377w-vendor-makefiles.patch}"
case "$VENDOR_PATCH" in
  /*) ;;
  *) printf 'VENDOR_PATCH must be absolute\n' >&2; exit 1 ;;
esac
if [ ! -f "$VENDOR_PATCH" ] || [ -L "$VENDOR_PATCH" ]; then
  printf 'Vendor patch must be a regular non-symlink file: %s\n' "${VENDOR_PATCH##*/}" >&2
  exit 1
fi
test "$(sha256sum "$VENDOR_PATCH" | awk '{print $1}')" = \
  'd42d2c3f589697d174af5733876f3f1ac4d600b6f7a11a63587ac4a78d636a93'
case "${PRIVATE_INPUT_DIR:-}" in
  /*) ;;
  *) printf 'PRIVATE_INPUT_DIR must be set to an absolute path\n' >&2; exit 1 ;;
esac
case "$PRIVATE_INPUT_DIR/" in
  "$WORKSPACE"/*) printf 'PRIVATE_INPUT_DIR must be outside WORKSPACE\n' >&2; exit 1 ;;
esac
test -d "$PRIVATE_INPUT_DIR"

# Start from the unmodified reverted public tree.
test "$(git -C "$VENDOR_DIR" rev-parse 'HEAD^{tree}')" = \
  'ca423de52b0c5a3a15ebcc206e4fbab6a8e27c06'
test -z "$(git -C "$VENDOR_DIR" status --porcelain --untracked-files=all)"

# Apply the vendor patch to the index and work tree, then check the index tree.
git -C "$VENDOR_DIR" apply --index --check "$VENDOR_PATCH"
git -C "$VENDOR_DIR" apply --index "$VENDOR_PATCH"
test "$(git -C "$VENDOR_DIR" write-tree)" = \
  'f00c769a5d3d6068ceaadfe030a7b5eafdeac371'

# copy_checked ROOT SOURCE SHA256 DESTINATION: check the source, copy, check the copy.
copy_checked() {
  local root="$1" source="$2" sha="$3" dest="$VENDOR_DIR/$4"
  if [ ! -f "$root/$source" ] || [ -L "$root/$source" ]; then
    printf 'Input must be a regular non-symlink file: %s\n' "$source" >&2
    return 1
  fi
  if [ "$(sha256sum "$root/$source" | awk '{print $1}')" != "$sha" ]; then
    printf 'Input SHA-256 mismatch: %s\n' "$source" >&2
    return 1
  fi
  test -d "${dest%/*}"
  cp "$root/$source" "$dest"
  test "$(sha256sum "$dest" | awk '{print $1}')" = "$sha"
}

# Public J2 camera files: these destinations are tracked files of the reverted tree.
for dest in proprietary/lib/hw/camera.vendor.exynos5.so \
  proprietary/lib/libexynoscameraexternal.so; do
  test -f "$VENDOR_DIR/$dest"
done
copy_checked "$DONOR_DIR" proprietary/lib/hw/camera.vendor.exynos5.so \
  'f559a84b09fff8a6e118a346c06b60bbd07535464f5f455c71b476a7b558a2a0' \
  proprietary/lib/hw/camera.vendor.exynos5.so
copy_checked "$DONOR_DIR" proprietary/lib/libexynoscameraexternal.so \
  'f702fc8d20c8afafc7094a8393ede3ee03bab500c1f8a97540fc6f78fd7f2051' \
  proprietary/lib/libexynoscameraexternal.so

# Named private input: these destinations must not exist yet. The reverted tree has
# no proprietary/vendor/lib directory, so create it.
test ! -e "$VENDOR_DIR/proprietary/vendor/lib"
mkdir "$VENDOR_DIR/proprietary/vendor/lib"
for dest in proprietary/vendor/etc/wifi/bcmdhd_apsta_t377w.bin \
  proprietary/vendor/etc/wifi/bcmdhd_mfg_t377w.bin \
  proprietary/vendor/etc/wifi/bcmdhd_sta_t377w.bin \
  proprietary/vendor/etc/wifi/nvram_mfg_t377w.txt \
  proprietary/vendor/etc/wifi/nvram_net_t377w.txt \
  proprietary/vendor/lib/libbt-vendor.so; do
  if [ -e "$VENDOR_DIR/$dest" ] || [ -L "$VENDOR_DIR/$dest" ]; then
    printf 'Refusing existing destination: %s\n' "$dest" >&2
    exit 1
  fi
done
copy_checked "$PRIVATE_INPUT_DIR" etc/wifi/bcmdhd_apsta.bin \
  'b333ffe8fc3c1f72cd45fc56b8a9a964f8415b4f0dcb4609cb46677c3039ffd6' \
  proprietary/vendor/etc/wifi/bcmdhd_apsta_t377w.bin
copy_checked "$PRIVATE_INPUT_DIR" etc/wifi/bcmdhd_mfg.bin \
  'abcf0cc81b84d9778a9cb8b4f0ababa18f81e0add79f8d156d29885903add5d4' \
  proprietary/vendor/etc/wifi/bcmdhd_mfg_t377w.bin
copy_checked "$PRIVATE_INPUT_DIR" etc/wifi/bcmdhd_sta.bin \
  '7f00a16adbdac496c09dbc0fac1114d279cc6a192179b6e35c473d5e3224c3c3' \
  proprietary/vendor/etc/wifi/bcmdhd_sta_t377w.bin
copy_checked "$PRIVATE_INPUT_DIR" etc/wifi/nvram_mfg.txt \
  '1339342289b5d3e4563a47ec66813033a2828aa090fa33e8677a8362dcb0337c' \
  proprietary/vendor/etc/wifi/nvram_mfg_t377w.txt
copy_checked "$PRIVATE_INPUT_DIR" etc/wifi/nvram_net.txt \
  'd993daff4f5ebdef4068c56256f2c0f3b75410d331ed5967a1710d77dba61860' \
  proprietary/vendor/etc/wifi/nvram_net_t377w.txt
copy_checked "$PRIVATE_INPUT_DIR" vendor/lib/libbt-vendor.so \
  '86e280df6bfd18ed2438b6b44435a1a3f27221a9522c1be7b36bc88963bcb1b7' \
  proprietary/vendor/lib/libbt-vendor.so

# The vendor project must now differ from the pinned tree by exactly these paths.
EXPECTED_STATUS='M  Android.mk
M  gteslte-vendor.mk
 M proprietary/lib/hw/camera.vendor.exynos5.so
 M proprietary/lib/libexynoscameraexternal.so
?? proprietary/vendor/etc/wifi/bcmdhd_apsta_t377w.bin
?? proprietary/vendor/etc/wifi/bcmdhd_mfg_t377w.bin
?? proprietary/vendor/etc/wifi/bcmdhd_sta_t377w.bin
?? proprietary/vendor/etc/wifi/nvram_mfg_t377w.txt
?? proprietary/vendor/etc/wifi/nvram_net_t377w.txt
?? proprietary/vendor/lib/libbt-vendor.so'
test "$(git -C "$VENDOR_DIR" status --porcelain --untracked-files=all)" = "$EXPECTED_STATUS"

# Device-tree SM-T377W Wi-Fi input set: the five Wi-Fi files under their stock names, in the
# folder the device tree reads relative to the build root. The folder must not exist yet.
WIFI_INPUT_DIR="$WORKSPACE/.local/vendor-wifi/gteslte/SM-T377W/T377WVLS3BTJ1"
WIFI_FILES='bcmdhd_apsta.bin bcmdhd_mfg.bin bcmdhd_sta.bin nvram_mfg.txt nvram_net.txt '
WIFI_SUMS='b333ffe8fc3c1f72cd45fc56b8a9a964f8415b4f0dcb4609cb46677c3039ffd6 bcmdhd_apsta.bin
abcf0cc81b84d9778a9cb8b4f0ababa18f81e0add79f8d156d29885903add5d4 bcmdhd_mfg.bin
7f00a16adbdac496c09dbc0fac1114d279cc6a192179b6e35c473d5e3224c3c3 bcmdhd_sta.bin
1339342289b5d3e4563a47ec66813033a2828aa090fa33e8677a8362dcb0337c nvram_mfg.txt
d993daff4f5ebdef4068c56256f2c0f3b75410d331ed5967a1710d77dba61860 nvram_net.txt'
if [ -e "$WORKSPACE/.local" ] || [ -L "$WORKSPACE/.local" ]; then
  printf 'Refusing existing destination: .local\n' >&2
  exit 1
fi
mkdir -p "$WIFI_INPUT_DIR"
while read -r wifi_sha wifi_name; do
  wifi_src="$PRIVATE_INPUT_DIR/etc/wifi/$wifi_name"
  if [ ! -f "$wifi_src" ] || [ -L "$wifi_src" ]; then
    printf 'Input must be a regular non-symlink file: etc/wifi/%s\n' "$wifi_name" >&2
    exit 1
  fi
  test "$(sha256sum "$wifi_src" | awk '{print $1}')" = "$wifi_sha"
  cp "$wifi_src" "$WIFI_INPUT_DIR/$wifi_name"
done <<<"$WIFI_SUMS"

# Pre-build check: the folder holds exactly the five files, each with its SHA-256.
test "$(find "$WIFI_INPUT_DIR" -mindepth 1 -printf '%f\n' | LC_ALL=C sort | tr '\n' ' ')" = \
  "$WIFI_FILES"
while read -r wifi_sha wifi_name; do
  test ! -L "$WIFI_INPUT_DIR/$wifi_name"
  test "$(sha256sum "$WIFI_INPUT_DIR/$wifi_name" | awk '{print $1}')" = "$wifi_sha"
done <<<"$WIFI_SUMS"
```

After this step `vendor/samsung/gteslte` is no longer a clean checkout. It has 4 modified tracked files (`Android.mk` and `gteslte-vendor.mk` from the patch, staged; the two camera files, unstaged) and 6 untracked files (the named private input, one of them in the new directory `proprietary/vendor/lib/`). `HEAD` stays at `85b273169fc6c1a7eb784af0be31bbd12a0025e8`. The post-build `repo status` evidence (R6) lists these modified tracked and untracked files under `vendor/samsung/gteslte`; for this revision that is the expected state, not a private checkout. Any other modified or untracked file there stops the sequence above.

The block also creates `$WORKSPACE/.local/vendor-wifi/gteslte/SM-T377W/T377WVLS3BTJ1/` with the five Wi-Fi files. It sits at the workspace root, outside every project checkout, and nothing in it is committed. The block stops if `.local` already exists, if a source file is missing or is a symlink, or if any SHA-256 differs.

## Apply the HWC patches

Run this block in the same shell after the private-input block. It applies two plain-diff patches, with no mail header, to the upstream pins of the two Exynos hardware projects with `git apply --index`, and checks each resulting index tree. `HWC_PATCH_DIR=/absolute/path` (default: `$INTEGRATION_ROOT/patches/lineage-17.1/gteslte/hardware/samsung_slsi`) must hold both files at the relative paths below; each must be a regular, non-symlink file with the SHA-256 shown. [PATCH-LICENSES.md](../../../PATCH-LICENSES.md) records the license and provenance of each patch.

| Project | Patch under `HWC_PATCH_DIR` | Change | SHA-256 | Base tree | Patched tree |
|---|---|---|---|---|---|
| `hardware/samsung_slsi/exynos` | `exynos/0001-libvppdisplay-skip-non-gralloc-handles-when-restorin.patch` | `libvppdisplay/ExynosDisplay.cpp`: skip non-gralloc handles when restoring source crops | `c4d19d0109fbe6e61d636e0a165da869dd730ac644abb8c5e748fa654c84348b` | `bf76636e9ecdfe8011c72cdf60c38fe898cdcca7` | `89fdb266b3c214cbc28bfa871cb11063c067b1f2` |
| `hardware/samsung_slsi/exynos3475` | `exynos3475/0001-exynos3475-hwc-let-the-primary-display-use-the-G2-se.patch` | `libhwcmodule/ExynosHWCModule.h`: deletes the `DISABLE_IDMA_SECURE` define (three lines), so the primary display can use the G2 (secure) DMA for its top layer | `f0222d5483f8a203d3078bfcf49288591c0d322847a346ab4c910f2f16941875` | `b6a5398c7e5b2af721646bdb6802ef87fdee67fe` | `6ba50a16b0ba444e43ee3a4fb0956dbacf40cc63` |

```bash
set -e -o pipefail
HWC_PATCH_DIR="${HWC_PATCH_DIR:-$INTEGRATION_ROOT/patches/lineage-17.1/gteslte/hardware/samsung_slsi}"
case "$HWC_PATCH_DIR" in
  /*) ;;
  *) printf 'HWC_PATCH_DIR must be absolute\n' >&2; exit 1 ;;
esac

# apply_checked PROJECT PATCH PATCH_SHA256 BASE_TREE RESULT_TREE
apply_checked() {
  local project="$WORKSPACE/$1" patch="$HWC_PATCH_DIR/$2"
  if [ ! -f "$patch" ] || [ -L "$patch" ]; then
    printf 'Patch must be a regular non-symlink file: %s\n' "${patch##*/}" >&2
    return 1
  fi
  test "$(sha256sum "$patch" | awk '{print $1}')" = "$3"
  test "$(git -C "$project" rev-parse 'HEAD^{tree}')" = "$4"
  test -z "$(git -C "$project" status --porcelain --untracked-files=all)"
  git -C "$project" apply --index --check "$patch"
  git -C "$project" apply --index "$patch"
  test "$(git -C "$project" write-tree)" = "$5"
}

apply_checked hardware/samsung_slsi/exynos \
  exynos/0001-libvppdisplay-skip-non-gralloc-handles-when-restorin.patch \
  'c4d19d0109fbe6e61d636e0a165da869dd730ac644abb8c5e748fa654c84348b' \
  'bf76636e9ecdfe8011c72cdf60c38fe898cdcca7' \
  '89fdb266b3c214cbc28bfa871cb11063c067b1f2'
apply_checked hardware/samsung_slsi/exynos3475 \
  exynos3475/0001-exynos3475-hwc-let-the-primary-display-use-the-G2-se.patch \
  'f0222d5483f8a203d3078bfcf49288591c0d322847a346ab4c910f2f16941875' \
  'b6a5398c7e5b2af721646bdb6802ef87fdee67fe' \
  '6ba50a16b0ba444e43ee3a4fb0956dbacf40cc63'

test "$(git -C "$WORKSPACE/hardware/samsung_slsi/exynos" status --porcelain --untracked-files=all)" = \
  'M  libvppdisplay/ExynosDisplay.cpp'
test "$(git -C "$WORKSPACE/hardware/samsung_slsi/exynos3475" status --porcelain --untracked-files=all)" = \
  'M  libhwcmodule/ExynosHWCModule.h'
```

After this step each HWC project carries one staged modification, and `HEAD` stays at the upstream pin (`8f1c28e36f05f8c4516b13a06bd9525d072074a8` and `bae71359525e180951307e70d783f9fab67ae7eb`). The post-build `repo status` lists both files; for this revision that is the expected state. Any other modified or untracked file in either project stops the sequence above.

## Build with a fresh output directory

Export `OUT_DIR` before sourcing `build/envsetup.sh`. It must not already exist. Both `WORKSPACE` and `OUT_DIR=/absolute/path` (default: `$WORKSPACE/los171-out-c`) may be set before running the blocks; the build ID and the file paths recorded in the output depend on them, so a rebuild compared with the release uses the release build's paths, named in the rev4 evidence record; the differences that remain are listed there. Never enable `set -u` around `envsetup.sh`: the recorded shell failure was `ZSH_VERSION: unbound variable`. `BUILD_JOBS` is a positive integer and defaults to the validated clean-build value of 16; the original incremental r1 used `-j8`, while the clean public-input validation used `-j16`. Lunch must complete before the second fail-closed ADB pre-auth scan, because lunch-derived product input is part of the safety boundary.

The block sets the release build identity, the same values the release build used, so a rebuild compares like with like: `TARGET_UNOFFICIAL_BUILD_ID=satay78`; `BUILD_DATETIME`, the release build's recorded build time in Unix seconds, `1798178906`; `BUILD_NUMBER=satay78.20261225`, where `20261225` is the UTC day of that time; and build user and host `satay78` for the platform and the kernel. The block checks that `BUILD_DATETIME` falls on the release day. The kernel version string carries the kernel build time, so the block sets `KBUILD_BUILD_TIMESTAMP` from `BUILD_DATETIME`; this makes the kernel version string match the release. Two kernel drivers, Wi-Fi and MobiCore, also record their own compile time; the block replays the strings the release kernel recorded, so a rebuild produces the same kernel bytes. The release itself was built without this replay. `BUILD_DATETIME` sets the build date properties and the time in the package metadata. LineageOS takes the date in the package name, `lineage-17.1-$BUILD_DATE_UTC-UNOFFICIAL-satay78-gteslte.zip`, and in its version properties from the build host's own UTC clock (`vendor/lineage/config/common.mk` uses `date -u +%Y%m%d`), not from `BUILD_DATETIME`. The package name therefore equals the release name only when the rebuild runs on the release's UTC day; on any other day that date is an expected difference. The host date is computed once, and the artifact check below asserts that the package name carries it. No fingerprint or description variable is set: the device tree keeps its stock Samsung override, `samsung/gtesltebmc/gtesltebmc:7.1.1/NMF26X/T377WVLU3BRG4:user/release-keys`. The block builds an unsigned (test-keys) package and names no key, key path or password; release signing is a separate step, described in [Release signing](#release-signing-not-part-of-this-recipe).

```bash
cd "$WORKSPACE"
OUT_DIR="${OUT_DIR:-$WORKSPACE/los171-out-c}"
if [ -e "$OUT_DIR" ] || [ -L "$OUT_DIR" ]; then
  printf 'Refusing non-fresh OUT_DIR: %s\n' "$OUT_DIR" >&2
  exit 1
fi
case "$OUT_DIR" in
  /*) ;;
  *) printf 'OUT_DIR must be an absolute path: %s\n' "$OUT_DIR" >&2; exit 1 ;;
esac
export OUT_DIR

# Release build identity, pinned to the release build's recorded build time.
export TARGET_UNOFFICIAL_BUILD_ID=satay78
export BUILD_DATETIME='1798178906'
case "$BUILD_DATETIME" in
  ''|*[!0-9]*) printf 'BUILD_DATETIME must be Unix seconds\n' >&2; exit 1 ;;
esac
# The kernel version string carries its build time; pin it to the release build time.
export KBUILD_BUILD_TIMESTAMP="$(LC_ALL=C date -u -d "@$BUILD_DATETIME")"
# Two kernel drivers record their own compile time; replay the strings
# the release kernel recorded (the release itself was built without this).
case "$WORKSPACE" in
  *[[:space:]]*|*[\'\"\\\$]*) printf 'WORKSPACE must not contain whitespace, a quote, a backslash or a dollar sign\n' >&2; exit 1 ;;
esac
KSTAMP_H="$WORKSPACE/release-kernel-stamps.h"
printf '#define __DATE__ "%s"\n#define __TIME__ "%s"\n#define __TIMESTAMP__ "%s"\n' \
  'Dec 25 2026' '06:12:24' 'Fri Dec 25 05:53:01 2026' > "$KSTAMP_H"
export KCPPFLAGS="-Wno-builtin-macro-redefined -include $KSTAMP_H"
RELEASE_DATE_UTC="$(date -u -d "@$BUILD_DATETIME" +%Y%m%d)"
test "$RELEASE_DATE_UTC" = '20261225'
export BUILD_NUMBER="satay78.$RELEASE_DATE_UTC"
# LineageOS names the package with the host's UTC day; computed once.
BUILD_DATE_UTC="$(date -u +%Y%m%d)"
export BUILD_USERNAME=satay78 BUILD_HOSTNAME=satay78
export KBUILD_BUILD_USER=satay78 KBUILD_BUILD_HOST=satay78

set +u
set +e
source build/envsetup.sh || exit 1
lunch lineage_gteslte-userdebug || exit 1
set -e

assert_no_product_adb_keys_assignments() {
  local grep_rc
  set +e
  grep -rIlE --exclude-dir=.git \
    '^[[:space:]]*(export[[:space:]]+)?(override[[:space:]]+)?PRODUCT_ADB_KEYS[[:space:]]*([:+?]?=)' \
    device/samsung vendor/samsung >/dev/null 2>/dev/null
  grep_rc=$?
  set -e
  case "$grep_rc" in
    0)
      printf 'Refusing PRODUCT_ADB_KEYS assignment in device/samsung or vendor/samsung\n' >&2
      return 1
      ;;
    1)
      return 0
      ;;
    *)
      printf 'PRODUCT_ADB_KEYS scan failed (grep rc %s); refusing to build\n' "$grep_rc" >&2
      return 1
      ;;
  esac
}

# Check lunch-derived variables and source assignments; never print key values.
assert_no_adb_preauth_inputs
assert_no_product_adb_keys_assignments
mka bacon "-j$BUILD_JOBS" || exit 1
set -e
```

## Check the produced artifacts

```bash
PRODUCT_OUT="$OUT_DIR/target/product/gteslte"
test -d "$PRODUCT_OUT"
test -f "$PRODUCT_OUT/boot.img"
test -f "$PRODUCT_OUT/recovery.img"
mapfile -t ZIPS < <(find "$PRODUCT_OUT" -maxdepth 1 -type f \
  -name "lineage-17.1-$BUILD_DATE_UTC-UNOFFICIAL-satay78-gteslte.zip" -print)
test "${#ZIPS[@]}" -eq 1
ZIP="${ZIPS[0]}"
printf 'Artifacts:\n'
stat -c '%n %s bytes' "$ZIP" "$PRODUCT_OUT/boot.img" "$PRODUCT_OUT/recovery.img"
sha256sum "$ZIP" "$PRODUCT_OUT/boot.img" "$PRODUCT_OUT/recovery.img"

# Post-build check: the five SM-T377W Wi-Fi files are packed under
# /vendor/etc/wifi/gteslte/SM-T377W/ (system/vendor/ in the product output) with the
# SHA-256 values of the input set, and the SM-T377W Wi-Fi init script is installed.
WIFI_PACKED="$PRODUCT_OUT/system/vendor/etc/wifi/gteslte/SM-T377W"
test -d "$WIFI_PACKED"
test "$(find "$WIFI_PACKED" -mindepth 1 -printf '%f\n' | LC_ALL=C sort | tr '\n' ' ')" = \
  "$WIFI_FILES"
while read -r wifi_sha wifi_name; do
  test ! -L "$WIFI_PACKED/$wifi_name"
  test "$(sha256sum "$WIFI_PACKED/$wifi_name" | awk '{print $1}')" = "$wifi_sha"
done <<<"$WIFI_SUMS"
test -f "$PRODUCT_OUT/system/vendor/etc/init/init.gteslte.t377w.rc"
printf 'SM-T377W Wi-Fi files packed: 5 of 5, SHA-256 match\n'
```

The historical r1 record identifies the 2026-12-20 `lineage-17.1-20261220-UNOFFICIAL-gteslte.zip` by SHA-256 `e394debc8fbbd1de0874e1b9d211795d074e467b6601c298723851c398e418b3`. Treat that filename, hash, and its recorded timestamp/path as comparison metadata only; they are not downloads or recipe inputs. The secondary clean reference is the 2026-12-21 `lineage-17.1-20261221-UNOFFICIAL-gteslte.zip`, SHA-256 `777cf43e7db0a7f6fc234efaddd6be1adfa45d0b98a838e0b687238f4adc444f`; it is comparison metadata, not a substitute input. For image comparison, unpack both available references and compare each system entry's type, mode, uid, gid, size, SELinux label, and SHA-256 (or link target); compare ELF sections while excluding build-id-only differences, and classify build-path/date/timestamp metadata differences separately. Compare boot header fields, dtb sets, kernel strings after documented path/date normalization, and ramdisk entries rather than requiring identical bytes. A generated `build.prop` includes the build username; do not expose that value. The two files unique to the original r1, `/adb_keys` and `recovery-resource.dat`, are absent from both the recipe output and the secondary clean reference; do not copy either into a fresh tree.

For rev4 the reference is the unsigned output of the release build, `lineage_gteslte-target_files-satay78.20261225.zip`, SHA-256 `4e3fa23538fe74bb70a4552637fc37709753bee8aff6095dc45212abea74efbe`; it is comparison metadata, not a recipe input. The comparison covers the package and `recovery.img`: the rebuild's `recovery.img` against the reference recovery image, and the release `lineage-17.1-20261225-UNOFFICIAL-satay78-gteslte-recovery.img` against both. Signing material from the single release signing is the expected class of difference between the release files and the unsigned outputs; any other difference counts as unexplained. The rev4 evidence record reports the package and `recovery.img` separately.

## Release signing (not part of this recipe)

The published release package is built from the same source set and signed once with the project's release keys. The keys are held outside every repository. Signing is a separate step that the maintainer runs; it is not part of this recipe, and the build block above names no key, key path or password. The release recovery image is signed with the same release keys. The release recovery also accepts packages signed with the LineageOS key.

Public verification material, the release certificate fingerprints (SHA-256 of each X.509 certificate; each subject is `CN=` the certificate name, then `OU=LineageOS 17.1 gteslte,O=satay78`): `releasekey` `15:D7:C2:9C:15:55:9A:AA:49:3B:BB:2B:EE:FC:28:DD:4B:E0:5C:20:24:4A:11:EC:8F:C8:2C:64:61:1A:F6:61`; `platform` `66:61:91:94:11:54:F7:0F:B5:19:8F:1C:2A:89:70:51:25:39:CA:94:03:E9:B5:76:EF:8A:F1:87:B7:F1:B5:F9`; `shared` `10:08:B9:F0:9A:B2:BE:E5:27:85:5E:FD:33:45:D7:3A:FE:DA:BF:9C:ED:9A:39:3F:0B:D7:F8:D3:21:27:60:C9`; `media` `91:D2:D0:59:BD:D6:F4:7A:96:7C:CE:05:62:DB:7B:73:80:B4:5C:BB:A2:1F:B7:79:45:F3:A6:06:06:55:CD:F7`; `networkstack` `BF:65:61:CB:30:AA:37:9B:49:44:AB:53:A2:0C:72:DB:61:66:83:A9:26:E7:0F:1F:43:24:00:B1:AB:3D:D5:B6`. This guide names certificate fingerprints only, never a key file or key location.

The unsigned output of a clean rebuild from this guide is compared with the unsigned output of the release build, `recovery.img` included; the release build's output is then signed once. The rev4 evidence record below reports that comparison.

Release files built from the same release tree, named by file name and SHA-256 only:

- `lineage-17.1-20261225-UNOFFICIAL-satay78-gteslte.zip`, SHA-256 `c2e9d59ce5f5cb44ef4cdda8c508b0fc592a7af3b4a00c16c8a3d3b0ce0a9baf`
- `lineage-17.1-20261225-UNOFFICIAL-satay78-gteslte-recovery.img`, SHA-256 `8e810e7b5cacf85e9db8ad3fa5ea6019c3c7fb373f7c356508b1c37a4864ae5f`
- `lineage-17.1-20261225-UNOFFICIAL-satay78-gteslte-recovery.tar.md5`, SHA-256 `4b9a855b03936223553073410e55f8dedd3a7205b26f1312fd575fc4e44bdf3d`

This repository carries none of these files and no link to them.

## Validated public-input result

This section records the rev2 validation; the rev3 and rev4 evidence records follow under [Diagnostics and evidence boundary](#diagnostics-and-evidence-boundary). It records the 2026-12-22 validation of recipe rev2 (vendor pin `81420d2b68d123895b5afc89c6f32dd43eb9d3e9`, no private input, no vendor patch); it is not evidence for this revision. The 2026-12-22 fresh public-only validation ran the five blocks without edits, including the tag-only shallow fetch, and completed `mka bacon -j16` with `rc=0`. It produced exactly one package, plus `boot.img` and `recovery.img`: `lineage-17.1-20261222-UNOFFICIAL-gteslte.zip` SHA-256 `347df9aad2251c1f7d082ba30c8478e845b1eb866f9a98b48475cfe0da12c0cd`, `boot.img` SHA-256 `70db00279f2fb4b94fb03434a0cc16d9543a467cb712cb492db4e4a26909f739`, and `recovery.img` SHA-256 `a87a1f4c611406b86c3de6135e0715d4400424be2cf0c30e7a910953e059dfa7`.

The inline manifest verifier reported 797/797 project HEADs and the kernel linkfile. Against the archived original r1 and the secondary clean reference, the comparison found 2,880 identical system-image entries, 957 entries with expected content differences, and 0 unexplained differences. The explained differences include the r1-only `/adb_keys`, the stale `/system/etc/recovery-resource.dat`, and expected build-path/date/signature or image metadata changes. This comparison is evidence about the recorded source and outputs; it is not a bit-identity claim.

The kernel localversion also differs as expected: the recipe build reports `3.10.108-lineageos`, while r1 and r1-clean report `3.10.108-lineageos-gdb193be0`. Both use kernel commit `db193be0` and `CONFIG_LOCALVERSION="-lineageos"`. `scripts/setlocalversion` adds `-g<sha>` only when `git describe --exact-match` fails, so the exact tag at HEAD removes the suffix. The practical effect is a different `uname -r` and firmware search-path string; no module path depends on it.

## Outer validation controls and retained pre/post conditions

The seven blocks contain the inline checks needed for the documented workflow: manifest hashes, tag object and peeled-commit checks, every project `HEAD`, the kernel linkfile, the vendor `HEAD` and tree, the vendor patch digest and patched tree, the two HWC base trees, patch digests and patched trees, the SHA-256 of every supplied input and the exact vendor status, the SM-T377W Wi-Fi input set before the build, lunch-derived ADB pre-auth checks, the `PRODUCT_ADB_KEYS` assignment scan, artifact presence/count checks, and the five packed SM-T377W Wi-Fi files after the build. They do not include the separate outer controls used for the 2026-12-22 validation.

Those outer controls were broader guards and archive comparison: free-space and guide-hash checks; credential and URL-rewrite hygiene; `GIT_ASKPASS` and broad `ADB*` environment-name checks; pre-build checks for `vendor/extra`, `adb_keys`/`*adbkey*` files, `PRODUCT_ADB_KEYS` mentions, and staged-key content across source and workspace files; post-build checks for key files or staged-key content in product output, public fetch URLs, and `repo status`; then archive comparison with the original r1 and secondary clean reference. These controls are validation context, not extra executable blocks in this guide.

Retain these practical no-key conditions around a local build: before syncing/building, caller ADB-key variables must be absent except `ADB_PREAUTH=0`, no lunch-derived ADB-key variables may be present, no key files or `PRODUCT_ADB_KEYS` assignments may exist in the device/vendor inputs, and no `vendor/extra` key input may be present; after building, no `adb_keys` or staged-key material may be present in the source or product output. They are pre/post conditions to check, not proof by themselves that a checkout is clean or that an output is safe. Do not copy the r1 key or any other local key into a fresh workspace.

## Diagnostics and evidence boundary

- **`repo sync` cannot resolve the common pin:** confirm the sync command did not contain `--no-tags`, then verify the live annotated tag check above. Never fetch from an old local checkout or use a private/list fallback; the tag-only shallow path was validated on 2026-12-22, and a failure remains terminal.
- **`vendor_property_contexts` reports undefined `telephony_config_prop` or `vendor_radio_prop`:** check that the common project is at `ec9e7a3d1e0a28e43cedb54fbeecd24a42865dd1`. In this revision the declarations come from common commit `ec9e7a3d1e0a28e43cedb54fbeecd24a42865dd1`, which the release tag includes. Re-run the manifest/HEAD check; do not add a `property.te` patch.
- **`build/envsetup.sh` reports `ZSH_VERSION` unbound:** `set -u` leaked into the shell. Start a new shell and use the build block exactly as shown, with `set +u` before sourcing.
- **The build stops on a missing Samsung blob or license-restricted input:** check that the named private input step completed, including its final status check, in this workspace. Then check the pinned public device, common, kernel, vendor, toolchain, and Exynos hardware projects and your permissions to obtain any separately licensed Samsung material. If the pinned public projects or required permissions are unavailable, stop; never substitute files other than the named private input, a private repository, credentials, or any patch not listed in [Before you start](#before-you-start).
- **The build stops with `Incomplete SM-T377W Wi-fi input set`, or the packed Wi-Fi check fails:** the folder `.local/vendor-wifi/gteslte/SM-T377W/T377WVLS3BTJ1/` in the workspace is incomplete, or the build did not pack the five files. Do not remove the folder to get past the error: without it the build uses the shared default Wi-Fi files, which do not work on the SM-T377W. Start again in a fresh workspace and check the private-input block's Wi-Fi steps.
- **`git apply --check` fails on a HWC project:** check the project `HEAD` and tree against the verify block; stop.
- **The linkfile check fails:** the overlay was not materialized or the project layout is not the manifest layout. Stop before building.

Rev3 evidence record, recorded by this project's own build run on 2026-12-24 (07:53 to 08:35 UTC); the build logs and the package are not published.

```text
Device / codename: SM-T377W (gteslte)
Android / ROM / round: Android 10 / LineageOS 17.1 / recipe rev3
Source access: restricted or unavailable: 6 named SM-T377W stock files
Manifest and revisions: manifests/lineage-17.1/gteslte.xml (SHA-256 c712f9fe0181a69b78e1cf5d2b518bd90cd4c0c5cd887d8ff3e72bc333757cf8); vendor HEAD 85b273169fc6c1a7eb784af0be31bbd12a0025e8 (tag lineage-17.1-rev3); patch order: 0001-gteslte-t377w-vendor-makefiles.patch only, applied to vendor/samsung/gteslte with git apply --index
Build result: built
Artifact: lineage-17.1-20261224-UNOFFICIAL-gteslte.zip, size 478336203 bytes, SHA-256 ce43c11cb2c4dcf01eb7bb0ee4aa9b0b17c0681f5966791c158c4b3219dce453
Output match: explained differences; 0 unexplained against the r1 package and against the recorded per-file lists of the previous revision's 2026-12-22 build; installed file set unchanged
Runtime: not tested; the package was not flashed
Open checks: no byte compare against the 2026-12-22 package (SHA-256 347df9aad2251c1f7d082ba30c8478e845b1eb866f9a98b48475cfe0da12c0cd), which was not available to the build run; flash, boot and hardware checks not run
Recovery: not tested
```

Rev4 evidence record, recorded by this project's own build run on 2026-12-27 (06:43 to 07:36 UTC), a clean rebuild that ran the seven blocks with the release-candidate tag `lineage-17.1-gteslte-satay78-rc-20261225` as `TAG`; that tag and the release tag peel to the same three commits. The build logs are not published. The release package is named by file name and SHA-256 only; this repository carries no download link.

```text
Device / codename: SM-T377W (gteslte)
Android / ROM / round: Android 10 / LineageOS 17.1 / satay78-20261225 (recipe rev4)
Source access: restricted or unavailable: 6 named SM-T377W stock files, plus the five T377W Wi-Fi files of the device-tree Wi-Fi input set (copied from 5 of the 6)
Manifest and revisions: manifests/lineage-17.1/gteslte.xml (SHA-256 517937b07c6e59d5d0dc9d71d765bcf436dbf6481ee12ed678be794e6d6a7398); tag lineage-17.1-gteslte-satay78-20261225 on device 77f98fc4be66fbefec35f030b1916e769ee24c41 (device tree release branch on upstream Lost-Entrepreneur439/android_device_samsung_gteslte lineage-17.1 d3e042b0a1354d5c712903bb106cd61830c3643a), common ec9e7a3d1e0a28e43cedb54fbeecd24a42865dd1, kernel aebae461d8bd1c3c030fef6e10499e3cad4af0ef; vendor HEAD 85b273169fc6c1a7eb784af0be31bbd12a0025e8 (tag lineage-17.1-rev3); patch order: 0001-gteslte-t377w-vendor-makefiles.patch (d42d2c3f589697d174af5733876f3f1ac4d600b6f7a11a63587ac4a78d636a93) on vendor/samsung/gteslte, then 0001-libvppdisplay-skip-non-gralloc-handles-when-restorin.patch (c4d19d0109fbe6e61d636e0a165da869dd730ac644abb8c5e748fa654c84348b) on hardware/samsung_slsi/exynos, then 0001-exynos3475-hwc-let-the-primary-display-use-the-G2-se.patch (f0222d5483f8a203d3078bfcf49288591c0d322847a346ab4c910f2f16941875) on hardware/samsung_slsi/exynos3475; each with git apply --index
Build paths: WORKSPACE /home/ubuntu/android/los171-s6dry; OUT_DIR /home/ubuntu/android/los171-s6dry/los171-out
Build identity: TARGET_UNOFFICIAL_BUILD_ID=satay78; BUILD_DATETIME=1798178906 (the release build's recorded build time); BUILD_NUMBER=satay78.20261225; build user and host satay78; stock Samsung fingerprint override kept
Build result: built; the guide run ended rc=0 and verified 797/797 project HEADs
Artifact: lineage-17.1-20261225-UNOFFICIAL-satay78-gteslte.zip, size 484713995 bytes, SHA-256 c2e9d59ce5f5cb44ef4cdda8c508b0fc592a7af3b4a00c16c8a3d3b0ce0a9baf (signed release package; unsigned reference lineage_gteslte-target_files-satay78.20261225.zip, SHA-256 4e3fa23538fe74bb70a4552637fc37709753bee8aff6095dc45212abea74efbe); lineage-17.1-20261225-UNOFFICIAL-satay78-gteslte-recovery.img from the same release tree, SHA-256 8e810e7b5cacf85e9db8ad3fa5ea6019c3c7fb373f7c356508b1c37a4864ae5f; lineage-17.1-20261225-UNOFFICIAL-satay78-gteslte-recovery.tar.md5 from the same recovery image, SHA-256 4b9a855b03936223553073410e55f8dedd3a7205b26f1312fd575fc4e44bdf3d
Output match: explained differences, 0 unexplained against the unsigned output of the release build, 24 of 24 proofs passed (zip and recovery.img)
Remaining differences: in the install zip, mcDriverDaemon compile time (1 file), boot animation PNG dates (480 files), the recovery SHA-1 in install-recovery.sh (1 file) and the system image rebuilt from these differences (1 file); in the install zip and recovery.img, the host build date token of the rebuild day 20261227 (2 files) and recovery.img carrying that token (4 files); target-files only, f2fs mkfs fields (2 files); not shipped, staging tar header times (2 files). Release files against the unsigned output of the release build: the signed-vs-unsigned check of 2026-12-28 passed.
Runtime: hardware-tested on one SM-T377W (2026-12-28 and 2026-12-29 UTC): booted Enforcing, Wi-Fi validated; identity ro.lineage.version 17.1-20261225-UNOFFICIAL-satay78-gteslte, ro.build.tags release-keys, ro.build.type userdebug, ro.adb.secure 1; sys.boot_completed 1; kernel 3.10.108-lineageos, #1 SMP PREEMPT Fri Dec 25 06:08:26 UTC 2026; after Format data the test host stayed adb-unauthorized until the on-device Allow prompt was accepted; the five T377W Wi-Fi files bound 5 of 5 with matching SHA-256; Wi-Fi joined and validated, then revalidated 9 s after boot completed on a reboot; unplugged asleep trial (one suspend): validated 6 s after Wi-Fi enable, 0 wakes; 0 EXT4-fs errors, 0 tombstones, 0 ANRs, 0 fatal signals; 2 cameras listed; baseband T377WVLS3BTJ1 with the RIL daemon running; notification shade timing pair within its thresholds except two disclosed deviations (drag frames 201 against 184 to 198 in one repetition; parse drag fps 44.7 against 52 in one run, from a post-release gap in the measured window)
Open checks: calls, SMS and mobile data not tested (no SIM fitted); Bluetooth, GPS, camera capture and audio not tested on this package; the on-device census script was not run (a helper was missing)
Recovery: device result for the release recovery image: tested for this exact artifact and variant, twice on 2026-12-28. Tested with Heimdall: the image was written to RECOVERY and the RECOVERY partition prefix MD5 equalled the image; after Format data, Apply from ADB sideload verified the whole-file signature of the release package (result 0) and installed it (status 0), while the host adb printed an error at about 47%. The Odin file holds the same recovery image; restore run: passed 2026-12-28, stock firmware flashed with Heimdall, then the release recovery flashed with Heimdall and the release package installed by ADB sideload after Format data, with the identity checks passing
```

The rev4 record reports runtime results only for the exact signed release package it names.

The earlier `r1` artifact booted on one SM-T377W with SELinux **Permissive**. That bounded evidence belongs to the original, incremental build and is not a test of this clean source set; no radio or camera result is claimed here. The 2026-12-22 clean public-input build (vendor pin `81420d2b68d123895b5afc89c6f32dd43eb9d3e9`) was built only and was not flashed or booted. This recipe makes no claim of a fresh public-only hardware test, bit identity with `r1`, or support for another device variant.
