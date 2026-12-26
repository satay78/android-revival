# LineageOS 23.2 r12: Google Pixel 2 XL (`taimen`)

This is a build-only recipe. It does not unlock, wipe, flash, sign, or test a phone. Read the [Android 16 overview](../../android-16.md) and [Android Revival guide](../../../README.md) first. It consumes the pinned manifest [`taimen-r12-pinned.xml`](../../../manifests/lineage-23.2/taimen-r12-pinned.xml), the one-row-per-patch [`taimen-r12-series.tsv`](../../../manifests/lineage-23.2/taimen-r12-series.tsv), the text patches under `patches/lineage-23.2/taimen-r12/`, and [`tools/verify.py`](../../../tools/verify.py).

## Evidence boundary

This recipe rebuilds the unofficial LineageOS 23.2 r12 release candidate for taimen from public source. It is unsigned and key-free. A successful build is not evidence of booting, hardware support, signing, or release readiness; device results belong to the release notes of the build that was tested, not to this recipe.

The source set has three parts:

- Three satay78 forks, each pinned by full commit SHA as the manifest `revision`, with the build tag `lineage-23.2-taimen-r12` as `upstream`:
  - `device/google/taimen` `46791006a0c38190de3addeb661caccbbdd30297`
  - `device/google/wahoo` `53189b21e5f4956ac7832e734cb0a6c82ccc63b0`
  - `kernel/google/wahoo` `8eab3ae101e523b54b8558092ef17f32a4a331d9`
- Two marlin trees that taimen builds against, pinned to public satay78 commits (no tag): `device/google/marlin` `76566228e1a21d20a868941c26c6aafdbea2dd33` and `kernel/google/marlin` `9d2dbf76635ba8fa44e8838b700da08887251bdd`.
- 21 text patches over 18 projects, each the `git format-patch --zero-commit` output of one source commit. Each project stays at its upstream base commit and receives its patches with `git apply --index`; no commit is made. License and provenance per patch: [`PATCH-LICENSES.md`](../../../PATCH-LICENSES.md).

Every other project comes from LineageOS or AOSP at the manifest's upstream base commit. This recipe has no private bundles, keys, `vendor/extra` input, or private checkout input. It does not redistribute binaries. The manifest's `TheMuppets/proprietary_vendor_google_*` projects are fetched from their public sources under their own licensing; this repository grants no right to those files. The `vendor/google/taimen` patch removes one makefile line only.

## Host and public inputs

Use a Linux x86_64 host with the LineageOS build prerequisites, `repo`, Git, Git LFS, Python 3, and the Android compression and boot-image tools the build needs. Keep at least 350 GiB free before starting and stop if free space falls below 40 GiB. Choose a **new, absent, absolute** `WORKSPACE`; the recipe refuses an existing workspace. Keep this repository's checkout separate from the workspace.

The manifest, series and patches are authoritative at the reviewed commit. Do not hand-edit them while running this recipe. `tools/verify.py` derives project coverage and expected URLs from the XML and checks the series header, patch order, patch SHA-256, source-commit fields and expected trees, the three fork pins and the two marlin pins.

The build identity is the release candidate's: `TARGET_UNOFFICIAL_BUILD_ID=satay78`, build number `satay78.<yyyymmdd>`, build user and host `satay78`, kernel banner `satay78@satay78`, and `BUILD_DATETIME=1798188701` (2026-12-25T08:51:41Z). `ro.bpf.kver_override=4.9.0` and `PRODUCT_ENABLE_UFFD_GC := false` come from `device/google/wahoo`; `WITH_AVB := true` and `persist.sys.usb.config=mtp,adb` come from `device/google/taimen`. Do not add `vendor/extra`, `PRODUCT_ADB_KEYS`, an adb key, `ANDROID_ADB_KEYS`, `ADB_VENDOR_KEYS`, `WITH_AVB` or an AVB key in the environment, or credentials.

The kernel is Linux 4.4.302. `scripts/setlocalversion` adds no suffix only when an annotated tag sits at the kernel HEAD, so §3 fetches the build tag into the kernel project; without it the kernel release reads `4.4.302-g8eab3ae101e5` and differs from the release candidate.

The release candidate was built with the workspace at `/home/ubuntu/android/taimen-r12-relcand` and `OUT_DIR=out-rel-candidate`. Absolute paths reach kernel strings and build IDs, so a byte comparison with that build needs the same workspace path and `OUT_DIR`.

## 1. Bootstrap a fresh public tree

Run §§1–4 in one noninteractive Bash shell. Start §1 from this repository's root; it exports the paths used by §§2–4. `repo init` and `repo sync` must complete; do not swallow Git errors or continue after a failed sync.

```bash
set -euo pipefail
export GIT_TERMINAL_PROMPT=0
export REVIVAL_ROOT="$(pwd -P)"
export MANIFEST="$REVIVAL_ROOT/manifests/lineage-23.2/taimen-r12-pinned.xml"
export SERIES="$REVIVAL_ROOT/manifests/lineage-23.2/taimen-r12-series.tsv"
export PATCH_ROOT="$REVIVAL_ROOT/patches/lineage-23.2/taimen-r12"
export WORKSPACE="${WORKSPACE:?Set WORKSPACE to a new absent absolute directory}"

case "$WORKSPACE" in /*) ;; *) printf 'WORKSPACE must be absolute\n' >&2; exit 1 ;; esac
for f in "$MANIFEST" "$SERIES" "$REVIVAL_ROOT/tools/verify.py"; do
  if [ ! -f "$f" ] || [ -L "$f" ]; then
    printf 'input must be a regular file: %s\n' "$f" >&2
    exit 1
  fi
done
if [ ! -d "$PATCH_ROOT" ] || [ -L "$PATCH_ROOT" ]; then
  printf 'patch root must be a regular directory\n' >&2
  exit 1
fi
if [ -e "$WORKSPACE" ] || [ -L "$WORKSPACE" ]; then
  printf 'WORKSPACE must be absent and not a symlink\n' >&2
  exit 1
fi
python3 "$REVIVAL_ROOT/tools/verify.py" inputs taimen
mkdir "$WORKSPACE"
cd "$WORKSPACE"

repo init -u 'https://github.com/LineageOS/android.git' \
  -b 'lineage-23.2' --depth=1 --git-lfs --no-clone-bundle
cp "$MANIFEST" .repo/manifests/taimen-r12-pinned.xml
repo init -m taimen-r12-pinned.xml
repo sync -c --no-tags --no-clone-bundle -j8

if [ -L .repo/local_manifests ]; then
  printf 'Refusing symlinked local manifest input\n' >&2
  exit 1
fi
if [ -d .repo/local_manifests ]; then
  if [ -n "$(find .repo/local_manifests -mindepth 1 -maxdepth 1 -print -quit)" ]; then
    printf 'Refusing nonempty local manifest input\n' >&2
    exit 1
  fi
fi
```

## 2. Verify the checkout and apply the patches

`verify.py checkout` checks that every manifest project is present at its pinned commit with its public fetch and push URL and a clean worktree, that each fork's build tag peels to its pinned SHA, and that the complete ordered patch set applies in temporary indexes and yields each `expected_tree`. Only then does `--apply` run `git apply --index` on the real worktrees and check each tree again. A failure stops the run; there is no success claim after a partial run.

```bash
set -euo pipefail
cd "$REVIVAL_ROOT"
python3 tools/verify.py checkout taimen --workspace "$WORKSPACE" --apply
cd "$WORKSPACE"
```

The final `git write-tree` value in each patched project is the applied-tree check, and `git diff --quiet` proves the working files match the index. The forks and the marlin trees are not patched.

## 3. Put the kernel at its annotated build tag

```bash
set -euo pipefail
cd "$WORKSPACE"
KTAG=lineage-23.2-taimen-r12
KSHA=8eab3ae101e523b54b8558092ef17f32a4a331d9
git -C kernel/google/wahoo fetch --no-tags https://github.com/satay78/android_kernel_google_wahoo.git \
  "refs/tags/$KTAG:refs/tags/$KTAG"
test "$(git -C kernel/google/wahoo cat-file -t "refs/tags/$KTAG")" = tag
test "$(git -C kernel/google/wahoo rev-parse "refs/tags/$KTAG^{commit}")" = "$KSHA"
test "$(git -C kernel/google/wahoo rev-parse HEAD)" = "$KSHA"
test "$(git -C kernel/google/wahoo describe --exact-match)" = "$KTAG"
test -z "$(git -C kernel/google/wahoo status -uno --porcelain)"
```

## 4. Key-free build with the release identity

This is the only build path described here. It creates no `vendor/extra` and no adb key. The pre-build checks after `lunch` must all pass before `m` runs.

```bash
set -euo pipefail
for name in PRODUCT_ADB_KEYS ANDROID_ADB_KEYS ADB_VENDOR_KEYS WITH_AVB AVB_CUSTOM_KEY_PATH AVB_CUSTOM_ALGORITHM TARGET_KERNEL_ADDITIONAL_FLAGS; do
  if [ "${!name+x}" = x ]; then
    printf 'refused input in the environment: %s\n' "$name" >&2
    exit 1
  fi
done
if [ "${ADB_PREAUTH+x}" = x ] && [ "$ADB_PREAUTH" != 0 ]; then
  printf 'nonzero ADB_PREAUTH is refused\n' >&2
  exit 1
fi
export WORKSPACE REVIVAL_ROOT
env -i ADB_PREAUTH=0 HOME="${HOME:?}" USER="${USER:-}" LOGNAME="${LOGNAME:-}" SHELL=/bin/bash \
  PATH="$PATH" WORKSPACE="$WORKSPACE" REVIVAL_ROOT="$REVIVAL_ROOT" bash -s <<'BASH'
set -euo pipefail
umask 0022
cd "$WORKSPACE"
if [ -e vendor/extra ] || [ -L vendor/extra ]; then
  printf 'refusing vendor/extra\n' >&2
  exit 1
fi
BDT=1798188701
export OUT_DIR=out-rel-candidate
if [ -e "$OUT_DIR" ] || [ -L "$OUT_DIR" ]; then
  printf 'refusing non-fresh OUT_DIR\n' >&2
  exit 1
fi
MH="$(set -o pipefail; REPO_TRACE=0 python3 .repo/repo/repo manifest -o - -r | sha256sum | cut -d' ' -f1)"
if ! [[ "$MH" =~ ^[0-9a-f]{64}$ ]]; then
  printf 'MANIFEST_TOKEN_FAIL\n' >&2
  exit 1
fi
KTS="$(LC_ALL=C date -u -d "@$BDT")"
export TARGET_UNOFFICIAL_BUILD_ID=satay78 BUILD_DATETIME=$BDT BUILD_NUMBER="satay78.$(date -u -d "@$BDT" +%Y%m%d)"
export BUILD_USERNAME=satay78 BUILD_HOSTNAME=satay78 KBUILD_BUILD_USER=satay78 KBUILD_BUILD_HOST=satay78
export TARGET_KERNEL_ADDITIONAL_FLAGS="KBUILD_BUILD_USER=satay78 KBUILD_BUILD_HOST=satay78 KBUILD_BUILD_TIMESTAMP=\"$KTS\""
export MANIFEST_EXCLUDES="relheads$MH"
set +u
source build/envsetup.sh
lunch lineage_taimen-bp4a-userdebug
set -u
var() { local r; set +u; r="$(get_build_var "$1")" || { set -u; return 1; }; set -u; printf '%s' "$r"; }
if [ -n "$(var PRODUCT_ADB_KEYS)" ]; then
  printf 'effective PRODUCT_ADB_KEYS is nonempty\n' >&2
  exit 1
fi
if [ "$(var TARGET_BUILD_VARIANT)" != userdebug ]; then
  printf 'build variant is not userdebug\n' >&2
  exit 1
fi
if grep -qE '(^|[[:space:]])--flags([[:space:]=]|$)' <<<"$(var BOARD_AVB_MAKE_VBMETA_IMAGE_ARGS)"; then
  printf 'vbmeta arguments carry a --flags token\n' >&2
  exit 1
fi
usb="$(for v in PRODUCT_PRODUCT_PROPERTIES PRODUCT_SYSTEM_EXT_PROPERTIES PRODUCT_SYSTEM_PROPERTIES PRODUCT_VENDOR_PROPERTIES PRODUCT_PROPERTY_OVERRIDES; do var "$v"; echo; done | tr ' ' '\n' | grep '^persist\.sys\.usb\.config=' || true)"
if [ "$usb" != persist.sys.usb.config=mtp,adb ]; then
  printf 'persist.sys.usb.config must be set once, to mtp,adb\n' >&2
  exit 1
fi
if [ "$(var TARGET_KERNEL_ADDITIONAL_FLAGS | tr -s ' ')" != "$(printf '%s' "$TARGET_KERNEL_ADDITIONAL_FLAGS" | tr -s ' ')" ]; then
  printf 'kernel identity does not reach the make configuration\n' >&2
  exit 1
fi
m target-files-package otatools-package bacon -j16

PRODUCT_OUT="$PWD/$OUT_DIR/target/product/taimen"
if [ -L "$PRODUCT_OUT" ] || [ ! -d "$PRODUCT_OUT" ]; then
  printf 'missing or symlinked product output\n' >&2
  exit 1
fi
python3 "$REVIVAL_ROOT/tools/verify.py" output taimen --product-out "$PRODUCT_OUT"
mapfile -t zips < <(find -P "$PRODUCT_OUT" -maxdepth 1 -type f -name 'lineage-23.2-*-UNOFFICIAL-satay78-taimen.zip' -print)
if [ "${#zips[@]}" -ne 1 ]; then
  printf 'expected exactly one ZIP, found %s\n' "${#zips[@]}" >&2
  exit 1
fi
for image in boot.img dtbo.img product.img system.img system_ext.img vbmeta.img vendor.img; do
  if [ ! -f "$PRODUCT_OUT/$image" ] || [ -L "$PRODUCT_OUT/$image" ]; then
    printf 'missing or symlinked output: %s\n' "$image" >&2
    exit 1
  fi
done
krel="$(cat "$PRODUCT_OUT/obj/KERNEL_OBJ/include/config/kernel.release")"
if [ "$krel" != 4.4.302 ]; then
  printf 'kernel release is %s, want 4.4.302\n' "$krel" >&2
  exit 1
fi
printf 'ZIP: %s\n' "${zips[0]}"
BASH
```

`LINEAGE_BUILD_DATE` follows the host clock, so a rebuild on another UTC day differs from the release candidate in the ZIP name and `ro.lineage.version` by the date only.

## 5. Limits

- The build is unsigned. Release signing is a separate step and is not described here.
- No device, hardware, cellular, signing or adb evidence is supplied by this recipe.
- Marlin trees are pinned for source parity of the shared code; they make no marlin hardware claim.
- This repository publishes source metadata and recipes, not binaries, keys or proprietary files.
