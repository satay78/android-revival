# LineageOS 17.1 clean build: SM-T377W (`gteslte`)

This is a build-only recipe for the Samsung Galaxy Tab E 8.0 LTE SM-T377W. From the integration clone root, provide the two public manifest files named below, then run the six Bash blocks in order: materialize a fresh workspace, sync and check the annotated tag, verify every project, supply the named private input and apply the vendor patch, build, and inspect the artifacts. It does not flash a device or claim support for another variant.

The platform lock is the public LineageOS `lineage-17.1` manifest at `c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56`. The overlay pins the device, common, kernel, vendor, toolchain, and Exynos hardware projects. The annotated `lineage-17.1-gteslte-r1-clean` tag is checked against public GitHub remotes by the sync block; it is not, by itself, a hardware or build-support claim. The public vendor projects fetched by the overlay XML are [`Exynos3475/android_vendor_samsung`](https://github.com/Exynos3475/android_vendor_samsung) and [`satay78/proprietary_vendor_samsung_gteslte`](https://github.com/satay78/proprietary_vendor_samsung_gteslte). Any proprietary Samsung material remains separately licensed and authorized; the 2026-12-22 validation used no extra local input beyond the public manifest inputs. Do not fetch an old local checkout or a private repository.
The lock also carries the tested platform pins for ManagedProvisioning (`0d05d437d0fa53ad7badaf068f9260be5f671b54`) and Mms (`ae83f3c2233efd63724b0339c8e2fb14a45042a5`); do not reintroduce the historical incompatible Mms pin.

## Before you start

- Use a Linux x86_64 host with Bash, Git, Python 3, the Android `repo` launcher, Git LFS, and the normal LineageOS/Android build prerequisites. The recorded operator host was Ubuntu 22.04.5 with `repo` 2.75, Git 2.34.1, and Git LFS 3.0.2; confirm `git lfs version` succeeds. No additional package requirements are asserted here.
- Leave substantial free disk space. The recorded clean sync occupied about 68 GiB; the build reservation was about 80 GiB, not a measurement of final output size. Keep roughly 250 GiB free so a failed build does not consume the floor. The recorded host had at least 25 GiB available memory and built with 16 jobs.
- Before syncing, confirm that you are separately licensed and authorized to obtain and use the Samsung proprietary input required by this device. The repository records the source set but does not grant that license or carry private credentials. This revision also needs a named private input, the 6 SM-T377W stock files listed in [Supply the named private input and apply the vendor patch](#supply-the-named-private-input-and-apply-the-vendor-patch); you extract them yourself from SM-T377W stock firmware T377WVLS3BTJ1, and this repository does not carry them. Do not add ADB keys, private repositories, or private paths to this checkout. Add no patch other than `0001-gteslte-t377w-vendor-makefiles.patch` (SHA-256 `d42d2c3f589697d174af5733876f3f1ac4d600b6f7a11a63587ac4a78d636a93`), which that step applies.
- This guide deliberately does not include install or flash steps.

## Materialize a fresh source workspace

Run the six blocks below as one non-interactive Bash sequence from the same clone-root shell, in order. Public HTTPS fetches must not prompt for credentials, and any failed public-only sync or tag check stops the sequence; there is no private, local-clone, or project-list fallback. For manifest-only transfer input, set `MANIFEST_DIR=/absolute/path` (default: `$INTEGRATION_ROOT/manifests/lineage-17.1`); it must contain regular, non-symlink `r1-pinned.xml` and `gteslte.xml`. `WORKSPACE=/absolute/path` overrides the fresh workspace (default: `$HOME/android-revival-gteslte-17.1-r1`), and `BUILD_JOBS=N` overrides the positive build parallelism (default: `16`). The guard refuses an existing directory or symlink, so choose a new workspace name rather than reusing an old Android tree. The private-input block also reads `VENDOR_PATCH=/absolute/path` (default: `$INTEGRATION_ROOT/patches/lineage-17.1/gteslte/vendor/samsung/gteslte/0001-gteslte-t377w-vendor-makefiles.patch`) and requires `PRIVATE_INPUT_DIR=/absolute/path` (no default, outside `WORKSPACE`); set both before the sequence starts. See [Supply the named private input and apply the vendor patch](#supply-the-named-private-input-and-apply-the-vendor-patch).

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
OVERLAY_SHA256='c712f9fe0181a69b78e1cf5d2b518bd90cd4c0c5cd887d8ff3e72bc333757cf8'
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

Do not use `--force-sync`: a fresh workspace must not overwrite an existing project. Do not use `--no-tags` here. The common project is pinned to `0a911abc707e278b936356dd22ee57fea2fd0ec6`, and the tag-only shallow fetch below was validated on a fresh public-only workspace on 2026-12-22. It has no branch, private, local-clone, or project-list fallback: if the public tag fetch or verification fails, stop. The command uses only public HTTPS remotes named by the manifests. `repo sync -c` is intentional because the resolved manifest may carry an unused `private` upstream remote with zero consumers; it is not a prerequisite and must not be added to the checkout.

```bash
repo sync -c --no-clone-bundle -j8

TAG='lineage-17.1-gteslte-r1-clean'
for spec in \
  'device/samsung/gteslte c4ec85a3cf530254ab6860ae09c55c9c41031049' \
  'device/samsung/universal3475-common 0a911abc707e278b936356dd22ee57fea2fd0ec6' \
  'kernel/samsung/exynos3475 db193be0c00c27a37d96e2f7063214ba8b5ee9cd'; do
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
```

The three linkfile checks prove the overlay's kernel `linkfile` materialized as `kernel/samsung/universal3475 -> exynos3475`; they do not authorize replacing it with a hand-made symlink. The verifier rejects missing fields and duplicate paths instead of silently discarding or overwriting records.

The two vendor checks prove that `vendor/samsung/gteslte` is at the reverted public tip `85b273169fc6c1a7eb784af0be31bbd12a0025e8` of `satay78/proprietary_vendor_samsung_gteslte` `lineage-17.1` and that its tree is `ca423de52b0c5a3a15ebcc206e4fbab6a8e27c06`, the tree of the upstream `Lost-Entrepreneur439/proprietary_vendor_samsung_gteslte` `lineage-17.1` tip `f1c4e0981ccc5f2bb77fa9886cc4d6edad381e86`. The reverted public tree keeps the maintainer's upstream Samsung files unchanged. This recipe changes files in it only in the next step, inside your own workspace.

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
```

After this step `vendor/samsung/gteslte` is no longer a clean checkout. It has 4 modified tracked files (`Android.mk` and `gteslte-vendor.mk` from the patch, staged; the two camera files, unstaged) and 6 untracked files (the named private input, one of them in the new directory `proprietary/vendor/lib/`). `HEAD` stays at `85b273169fc6c1a7eb784af0be31bbd12a0025e8`. The post-build `repo status` evidence (R6) lists these modified tracked and untracked files under `vendor/samsung/gteslte`; for this revision that is the expected state, not a private checkout. Any other modified or untracked file there stops the sequence above.

## Build with a fresh output directory

Export `OUT_DIR` before sourcing `build/envsetup.sh`. It must not already exist. Never enable `set -u` around `envsetup.sh`: the recorded shell failure was `ZSH_VERSION: unbound variable`. `BUILD_JOBS` is a positive integer and defaults to the validated clean-build value of 16; the original incremental r1 used `-j8`, while the clean public-input validation used `-j16`. Lunch must complete before the second fail-closed ADB pre-auth scan, because lunch-derived product input is part of the safety boundary.

```bash
cd "$WORKSPACE"
OUT_DIR="$WORKSPACE/los171-out-c"
if [ -e "$OUT_DIR" ] || [ -L "$OUT_DIR" ]; then
  printf 'Refusing non-fresh OUT_DIR: %s\n' "$OUT_DIR" >&2
  exit 1
fi
export OUT_DIR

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
  -name 'lineage-17.1-*-UNOFFICIAL-gteslte.zip' -print)
test "${#ZIPS[@]}" -eq 1
ZIP="${ZIPS[0]}"
printf 'Artifacts:\n'
stat -c '%n %s bytes' "$ZIP" "$PRODUCT_OUT/boot.img" "$PRODUCT_OUT/recovery.img"
sha256sum "$ZIP" "$PRODUCT_OUT/boot.img" "$PRODUCT_OUT/recovery.img"
```

The historical r1 record identifies the 2026-12-20 `lineage-17.1-20261220-UNOFFICIAL-gteslte.zip` by SHA-256 `e394debc8fbbd1de0874e1b9d211795d074e467b6601c298723851c398e418b3`. Treat that filename, hash, and its recorded timestamp/path as comparison metadata only; they are not downloads or recipe inputs. The secondary clean reference is the 2026-12-21 `lineage-17.1-20261221-UNOFFICIAL-gteslte.zip`, SHA-256 `777cf43e7db0a7f6fc234efaddd6be1adfa45d0b98a838e0b687238f4adc444f`; it is comparison metadata, not a substitute input. For image comparison, unpack both available references and compare each system entry's type, mode, uid, gid, size, SELinux label, and SHA-256 (or link target); compare ELF sections while excluding build-id-only differences, and classify build-path/date/timestamp metadata differences separately. Compare boot header fields, dtb sets, kernel strings after documented path/date normalization, and ramdisk entries rather than requiring identical bytes. A generated `build.prop` includes the build username; do not expose that value. The two files unique to the original r1, `/adb_keys` and `recovery-resource.dat`, are absent from both the recipe output and the secondary clean reference; do not copy either into a fresh tree.

## Validated public-input result

This section records the 2026-12-22 validation of the previous revision (vendor pin `81420d2b68d123895b5afc89c6f32dd43eb9d3e9`, no private input, no vendor patch); it is not evidence for this revision. The 2026-12-22 fresh public-only validation ran the five blocks without edits, including the tag-only shallow fetch, and completed `mka bacon -j16` with `rc=0`. It produced exactly one package, plus `boot.img` and `recovery.img`: `lineage-17.1-20261222-UNOFFICIAL-gteslte.zip` SHA-256 `347df9aad2251c1f7d082ba30c8478e845b1eb866f9a98b48475cfe0da12c0cd`, `boot.img` SHA-256 `70db00279f2fb4b94fb03434a0cc16d9543a467cb712cb492db4e4a26909f739`, and `recovery.img` SHA-256 `a87a1f4c611406b86c3de6135e0715d4400424be2cf0c30e7a910953e059dfa7`.

The inline manifest verifier reported 797/797 project HEADs and the kernel linkfile. Against the archived original r1 and the secondary clean reference, the comparison found 2,880 identical system-image entries, 957 entries with expected content differences, and 0 unexplained differences. The explained differences include the r1-only `/adb_keys`, the stale `/system/etc/recovery-resource.dat`, and expected build-path/date/signature or image metadata changes. This comparison is evidence about the recorded source and outputs; it is not a bit-identity claim.

The kernel localversion also differs as expected: the recipe build reports `3.10.108-lineageos`, while r1 and r1-clean report `3.10.108-lineageos-gdb193be0`. Both use kernel commit `db193be0` and `CONFIG_LOCALVERSION="-lineageos"`. `scripts/setlocalversion` adds `-g<sha>` only when `git describe --exact-match` fails, so the exact tag at HEAD removes the suffix. The practical effect is a different `uname -r` and firmware search-path string; no module path depends on it.

## Outer validation controls and retained pre/post conditions

The six blocks contain the inline checks needed for the documented workflow: manifest hashes, tag object and peeled-commit checks, every project `HEAD`, the kernel linkfile, the vendor `HEAD` and tree, the vendor patch digest and patched tree, the SHA-256 of every supplied input and the exact vendor status, lunch-derived ADB pre-auth checks, the `PRODUCT_ADB_KEYS` assignment scan, and artifact presence/count checks. They do not include the separate outer controls used for the 2026-12-22 validation.

Those outer controls were broader guards and archive comparison: free-space and guide-hash checks; credential and URL-rewrite hygiene; `GIT_ASKPASS` and broad `ADB*` environment-name checks; pre-build checks for `vendor/extra`, `adb_keys`/`*adbkey*` files, `PRODUCT_ADB_KEYS` mentions, and staged-key content across source and workspace files; post-build checks for key files or staged-key content in product output, public fetch URLs, and `repo status`; then archive comparison with the original r1 and secondary clean reference. These controls are validation context, not extra executable blocks in this guide.

Retain these practical no-key conditions around a local build: before syncing/building, caller ADB-key variables must be absent except `ADB_PREAUTH=0`, no lunch-derived ADB-key variables may be present, no key files or `PRODUCT_ADB_KEYS` assignments may exist in the device/vendor inputs, and no `vendor/extra` key input may be present; after building, no `adb_keys` or staged-key material may be present in the source or product output. They are pre/post conditions to check, not proof by themselves that a checkout is clean or that an output is safe. Do not copy the r1 key or any other local key into a fresh workspace.

## Diagnostics and evidence boundary

- **`repo sync` cannot resolve the common pin:** confirm the sync command did not contain `--no-tags`, then verify the live annotated tag check above. Never fetch from an old local checkout or use a private/list fallback; the tag-only shallow path was validated on 2026-12-22, and a failure remains terminal.
- **`vendor_property_contexts` reports undefined `telephony_config_prop` or `vendor_radio_prop`:** check whether the common project is at `0a911abc707e278b936356dd22ee57fea2fd0ec6`. Re-run the manifest/HEAD check; do not add an unrecorded `property.te` patch.
- **`build/envsetup.sh` reports `ZSH_VERSION` unbound:** `set -u` leaked into the shell. Start a new shell and use the build block exactly as shown, with `set +u` before sourcing.
- **The build stops on a missing Samsung blob or license-restricted input:** check that the named private input step completed, including its final status check, in this workspace. Then check the pinned public device, common, kernel, vendor, toolchain, and Exynos hardware projects and your permissions to obtain any separately licensed Samsung material. If the pinned public projects or required permissions are unavailable, stop; never substitute files other than the named private input, a private repository, credentials, or any patch other than `0001-gteslte-t377w-vendor-makefiles.patch`.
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

The earlier `r1` artifact booted on one SM-T377W with SELinux **Permissive**. That bounded evidence belongs to the original, incremental build and is not a test of this clean source set; no radio or camera result is claimed here. The 2026-12-22 clean public-input build (vendor pin `81420d2b68d123895b5afc89c6f32dd43eb9d3e9`) was built only and was not flashed or booted. This recipe makes no claim of a fresh public-only hardware test, bit identity with `r1`, or support for another device variant.
