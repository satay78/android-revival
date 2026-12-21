# SM-T377W (`gteslte`) source checkout

This is the public Android 13 / LineageOS 20 overlay for the Samsung Galaxy Tab E 8.0 LTE **SM-T377W**. It is not a ROM image and does not claim to boot, build, flash, or support another device variant.

The manifest at [`../../../manifests/lineage-20.0/gteslte.xml`](../../../manifests/lineage-20.0/gteslte.xml) pins three satay78 projects to exact SHA revisions tagged `lineage-20.0-round10b`, not to a moving branch:

- `device/samsung/gteslte` (`f5ed985f3bedfaeea4fa8b58dd6370447621a0e3`)
- `device/samsung/universal3475-common` (`0d9f1ddc8d3c61937a63e3ae4e182ce4e76977ce`)
- `kernel/samsung/universal3475` (`077e293e43eb0bf11266b0e7c265fad37992cf6e`)


It also pins six public `samsungexynos3475` hardware components: `hardware/samsung`, `hardware/samsung_slsi-linaro/exynos`, `exynos5`, `openmax`, `graphics`, and `config`. The upstream Android base remains the moving `LineageOS/android` `lineage-20.0` branch. No vendor projects or proprietary blobs are declared here.

## Prerequisites

Install or provide on `PATH`:

- Git and the Android `repo` launcher
- Git LFS (`git lfs version` must work)
- Python 3, plus the normal LineageOS/Android build prerequisites if you intend to build later

A full source sync is expensive in network, time, and disk. Leave substantial free space before starting; a selective sync is provided below for source inspection.

## Fresh checkout

Run this fail-fast block from the integration repository root. It captures the manifest's absolute path, initializes a separate empty Android workspace, and refuses both an existing directory and a broken symlink.

```sh
(
  set -eu
  INTEGRATION_ROOT="$(git -C "$PWD" rev-parse --show-toplevel)"
  MANIFEST_PATH="$INTEGRATION_ROOT/manifests/lineage-20.0/gteslte.xml"
  test -f "$MANIFEST_PATH"
  printf '%s\n' "$MANIFEST_PATH"

  WORKSPACE="$HOME/lineage20-gteslte"
  mkdir -p "$HOME"
  if [ -e "$WORKSPACE" ] || [ -L "$WORKSPACE" ]; then
    printf 'Refusing existing workspace: %s\n' "$WORKSPACE" >&2
    exit 1
  fi
  mkdir "$WORKSPACE"
  cd "$WORKSPACE"
  repo init --depth=1 --git-lfs -u 'https://github.com/LineageOS/android.git' -b 'lineage-20.0'
  mkdir -p "$WORKSPACE/.repo/local_manifests"
  cp "$MANIFEST_PATH" "$WORKSPACE/.repo/local_manifests/gteslte.xml"

  set -- \
    'device/samsung/gteslte' \
    'device/samsung/universal3475-common' \
    'kernel/samsung/universal3475' \
    'hardware/samsung' \
    'hardware/samsung_slsi-linaro/exynos' \
    'hardware/samsung_slsi-linaro/exynos5' \
    'hardware/samsung_slsi-linaro/openmax' \
    'hardware/samsung_slsi-linaro/graphics' \
    'hardware/samsung_slsi-linaro/config'
  repo sync -c --no-tags --optimized-fetch -j8 "$@"

  for path do
    git -C "$WORKSPACE/$path" rev-parse HEAD
    git -C "$WORKSPACE/$path" status --short
  done
)
```

The nine printed `HEAD` values are for manual comparison with `gteslte.xml`; empty `status --short` output means those projects have no local edits. This selective sync is intended for source inspection, not a complete build checkout. To request the full upstream tree instead, remove `"$@"` from the `repo sync` command; expect substantially higher network, time, and disk cost. Do not add `--force-sync`.

## Inputs and caveats

This manifest is source-only. A build needs proprietary Samsung input supplied separately, because no vendor projects or blobs are included. The recorded LineageOS 20 work also identified these additional areas outside the three `satay78` trees and six hardware projects:

- hand-written changes in `frameworks/av`, `frameworks/libs/net`, and `vendor/lineage`;
- the changes used in round 10b in `system/sepolicy` and `frameworks/base` (previously labelled round-10);

- patch-set-derived changes from `samsungexynos3475/android_patches`, which are not reproduced by this manifest;
- older hardware baselines (`exynos` from LineageOS 18.1, `exynos5` and `openmax` from 17.1, and the pinned `config` revision) that may need forward-porting review;
- `packages/modules/adb`, `system/bpf`, and `system/netd` were intentionally not overridden.

The separate full **round 10b** test is not this checkout. It used additional local upstream changes and reached `sys.boot_completed=1` on one tablet, while the camera provider and `rild` still crash-looped. Treat that as a bounded test record, not evidence that this source tree builds or boots. No flashing instructions or release claim are made here.
