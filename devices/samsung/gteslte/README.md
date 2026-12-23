# SM-T377W (`gteslte`) device guide

[Back to Android Revival](../../../README.md)

Scope: Samsung Galaxy Tab E 8.0 LTE **SM-T377W** only. This page covers two separate source sets: the existing Android 13 / LineageOS 20 overlay below and the Android 10 / LineageOS 17.1 recipe. Neither is a ROM image, public release, official support statement, or claim about another device variant.

## LineageOS 17.1 clean-tree recipe

Use the [LineageOS 17.1 recipe](lineage-17.1.md) with [`../../../manifests/lineage-17.1/gteslte.xml`](../../../manifests/lineage-17.1/gteslte.xml) and platform lock [`../../../manifests/lineage-17.1/r1-pinned.xml`](../../../manifests/lineage-17.1/r1-pinned.xml). This is a separate Android 10 / LineageOS 17.1 source set, not a continuation or full reproduction of the Android 13 / LineageOS 20 overlay below. The recipe is self-contained: its inline checks verify the annotated component tags and every merged project checkout against those two manifests, without relying on a private or local-only checkout.

Fresh validation on 2026-12-22 produced artifact SHA-256 `347df9aad2251c1f7d082ba30c8478e845b1eb866f9a98b48475cfe0da12c0cd`. It built successfully, but was not boot-tested or flashed. Comparison found explained differences against the historical references; the artifact is not bit-identical to the earlier r1 output. The historical r1 boot evidence below belongs to that earlier test snapshot, not this recipe output. The recipe does not grant a license for Samsung proprietary input; obtain and use any required input separately under its own terms. No private or local-only prerequisite is assumed, and no proprietary input is included here.

## Existing Android 13 / LineageOS 20 overlay

This section describes only the existing public `round10b` overlay. It is a pinned source subset, not a full reproduction of the newer local `12f` or `12g` Android 13 work; the LineageOS 17.1 recipe above is a separate source set.

The manifest at [`../../../manifests/lineage-20.0/gteslte.xml`](../../../manifests/lineage-20.0/gteslte.xml) pins three `satay78` projects to exact SHA revisions tagged `lineage-20.0-round10b`, not to a moving branch:

- [`device/samsung/gteslte`](https://github.com/satay78/android_device_samsung_gteslte) (`f5ed985f3bedfaeea4fa8b58dd6370447621a0e3`)
- [`device/samsung/universal3475-common`](https://github.com/satay78/android_device_samsung_universal3475-common) (`0d9f1ddc8d3c61937a63e3ae4e182ce4e76977ce`)
- [`kernel/samsung/universal3475`](https://github.com/satay78/android_kernel_samsung_universal3475) (`077e293e43eb0bf11266b0e7c265fad37992cf6e`)

It also pins six public `samsungexynos3475` hardware components: `hardware/samsung`, `hardware/samsung_slsi-linaro/exynos`, `exynos5`, `openmax`, `graphics`, and `config`. The upstream Android base remains the moving `LineageOS/android` `lineage-20.0` branch. No vendor projects or proprietary blobs are declared here.

The public manifest is a pinned **10b subset**, not the full local build state. The component tag `lineage-20.0-round12d` exists in all three public `satay78` repositories listed above, but changing pins alone cannot reproduce the 12d local build.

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

## Local test results

These are local test builds, not public releases or official support claims. The public manifest above is the pinned 10b subset; other rows require local changes and/or different source states.

**Dec 23, 2026 correction to the Dec 22 snapshot:** Android 13 `round12g` and Android 10 `r3t2` now have explicit device cycles, while `6.28-h` has an explicit boot and limited check record. Android 14 `a14r25` reached the setup wizard, while `a14r26b` failed to boot because of a camera JNI mismatch. Camera success was not established for a14r26b, and no `a14r26c` or Android 16 spike result is claimed.

| Build | Observed result | Current limitation |
| --- | --- | --- |
| LineageOS 20 full 10b | Reached `sys.boot_completed=1`. | Camera provider and radio daemon (`rild`) crashed repeatedly. |
| LineageOS 20 full 12d | Booted with SELinux enforcing; Wi-Fi validated; mic recording confirmed; two cameras enumerate; modem responded. | SIM calls, SMS, and data are unverified; no GPS fix indoors and outdoor fix is unverified; sluggish launcher swipes were reported. |
| LineageOS 20 12f / 12g | 12g booted Enforcing with validated Wi-Fi, video and microphone checks; the rear preview opened but no photo was saved. | The front camera was not reached; rear-photo, shade, GPS and Bluetooth-restart checks remain open, and cellular is unverified. The public manifest remains `round10b`; 12g is not represented by that overlay. |
| LineageOS 19.1 r18 / r19 | r18 booted Enforcing with clean first-boot storage checks, rear-camera photo, video, microphone, Bluetooth and modem checks; r19 built only. | Wi-Fi was not tested. Front-camera app coverage, real-finger touch and a GPS fix remain open; the kernel reported 0 pinned eBPF programs. |
| LineageOS 17.1 r1 / r2 / r3t2 | r1 booted and Wi-Fi connected with permissive SELinux; r2 built only; r3t2 booted Enforcing with validated Wi-Fi and modem state. | The public recipe build was not boot-tested. In r3t2, camera/video/mic were not reached, GPS had no fix and torch failed. Historical r1 had a separate A003 first-boot incident. |
| LineageOS 21 a14r14 / a14r15 / a14r16 / a14r25 / a14r26b | a14r25 booted to the setup wizard and held stable system checks; a14r14 failed early at the BPF loader with no adb; a14r26b failed to boot because of a camera JNI mismatch. | a14r15 and a14r16 were build-only; this is not full hardware qualification. No camera success, a14r26c or Android 16 spike result is claimed. |
| crDroid 6.28-g / 6.28-h | 6.28-h booted Permissive with validated Wi-Fi and modem state; 6.28-g booted with Wi-Fi and an open-sky GPS fix. | On 6.28-h, camera/video/mic were not reached and GPS had no fix. The 6.28-g video encoder failed; its GPS and Wi-Fi evidence does not transfer to 6.28-h. |
| crDroid 8 cr8a13 / cr8a14 | cr8a13 booted Enforcing with rear-camera photo, video, microphone, Bluetooth and modem checks; cr8a14 built only. | cr8a14 was not installed. On cr8a13, Wi-Fi was not tested; front-camera app coverage, a GPS fix, the shim property and pinned eBPF programs remain open. |
| crDroid 9 cr9a4b / cr9a5b | cr9a4b booted Enforcing with clean first-boot storage checks, HAL1 camera and validated Wi-Fi; cr9a5b built only. | cr9a4 failed in a system_server JNI crash loop and flashlight remains failed on the tested line. cr9a5b was not installed; no current release-candidate label is claimed. |

## Inputs and caveats

This manifest is source-only. A build needs proprietary Samsung input supplied separately, because no vendor projects or blobs are included. The recorded LineageOS 20 work also identified these additional areas outside the three `satay78` trees and six hardware projects:

- hand-written changes in `frameworks/av`, `frameworks/libs/net`, and `vendor/lineage`;
- the changes used in round 10b in `system/sepolicy` and `frameworks/base`;
- patch-set-derived changes from `samsungexynos3475/android_patches`, which are not reproduced by this manifest;
- older hardware baselines (`exynos` from LineageOS 18.1, `exynos5` and `openmax` from 17.1, and the pinned `config` revision) that may need forward-porting review;
- `packages/modules/adb`, `system/bpf`, and `system/netd` were intentionally not overridden.

## Practical next checks

For a reader building a local checkout:

- Match all nine project `HEAD` values to the manifest, not just the three `satay78` projects.
- Record additional local source changes and proprietary vendor inputs separately from the public manifest.
- For the local 12g line, save a rear-camera photo, reach the front camera, rerun the shade test with the wizard record cleared, check GPS outdoors, and exercise Bluetooth framework restart; test SIM calls, SMS and mobile data separately. Do not treat the public `round10b` overlay as 12g.
- For LineageOS 19.1 and crDroid 8, validate Wi-Fi, front-camera app capture, GPS and radio-daemon stability on the exact round being tested.
- For LineageOS 17.1, keep the public recipe build-only boundary separate from the r3t2 device cycle, and clear the Snap prompt before camera, video and mic checks.
- For crDroid 6.28-h, clear the camera prompt, run camera/video/mic checks, repeat the A003 boot series and test GPS outdoors; keep 6.28-g evidence separate.
- For LineageOS 21, confirm boot completion and adb access on the exact build before any hardware claim.
- For crDroid 9, install and test a named build before making any current hardware or release-candidate claim.
