# Android Revival

Android Revival documents ports of newer Android releases to older phones and tablets. This repository contains source manifests and test notes, not installable ROMs.

For contribution and reproducibility guidance, see [CONTRIBUTING.md](CONTRIBUTING.md) and [RELEASE.md](RELEASE.md).

## Compatibility matrix

**Test snapshot: 2026-12-22; evidence cutoff 20:10 UTC.** Results describe local builds and device checks. **Built only** means a package was produced but not tested on the device. **Booted** does not imply full hardware support.

**Dec 23, 2026 correction to the Dec 22 snapshot:** r10's scripted Wi-Fi join failed; a later manual Wi-Fi validation was reported separately. r10 uses test-keys with AVB verification and dm-verity disabled, so it is not secure daily-driver evidence. The newer Pixel crDroid 12 r8 and Bliss 19.6.1 r9 builds are build-only; the tested rows retain crDroid r7 and Bliss r8. For Tab E, the explicit `round12g`, `r3t2`, and `6.28-h` device cycles now supersede older build-only/boot-only descriptions, while Android 14 `a14r25` reached the setup wizard and `a14r26b` failed to boot from a camera JNI mismatch; no camera success or a14r26c/spike result is claimed.

| Device | Android / ROM | Revision and observed result | Caveat |
| --- | --- | --- | --- |
| [Samsung Galaxy Tab E 8.0 LTE SM-T377W (`gteslte`)](devices/samsung/gteslte/README.md) | Android 13 / LineageOS 20 | `round12g` booted Enforcing; Wi-Fi validated; video and microphone measured; rear preview opened but no photo was saved | Front camera was not reached; rear-photo, shade, GPS and Bluetooth-restart checks remain open. Cellular remains unverified. Public manifest: `round10b`, not `round12f` or `round12g`. |
| SM-T377W | Android 12L / LineageOS 19.1 | `r19` built only; `r18` booted Enforcing with rear-camera photo, video, microphone, Bluetooth and modem checks | Wi-Fi was not tested. Front-camera app coverage and a GPS fix remain open; r13's radio-daemon loop is historical. |
| SM-T377W | Android 10 / LineageOS 17.1 | [Public recipe](devices/samsung/gteslte/lineage-17.1.md); artifact SHA-256 `347df9aad2251c1f7d082ba30c8478e845b1eb866f9a98b48475cfe0da12c0cd`, built only; separate `r3t2` booted Enforcing | `r3t2` validated Wi-Fi and modem state, but camera/video/mic were not reached; GPS had no fix and torch failed. The public recipe build remains build-only. |
| SM-T377W | Android 14 / LineageOS 21 | `a14r25` booted to the setup wizard and held stable system checks; `a14r26b` failed to boot with a camera JNI mismatch | This is not full hardware qualification. Earlier `a14r14` failed to remain reachable after reboot; `a14r15` and `a14r16` were build-only. No camera success or a14r26c/spike result is claimed. |
| SM-T377W | Android 10 / crDroid 6.28 | `6.28-h` booted Permissive; Wi-Fi validated and modem running | Camera, video and microphone were not reached; GPS had no fix. Earlier `6.28-g` booted with an outdoor GPS pass and failed video recording; that evidence is for `6.28-g`, not `6.28-h`. |
| SM-T377W | Android 12L / crDroid 8 | `cr8a14` built only; `cr8a13` booted Enforcing with rear-camera photo, video, microphone, Bluetooth and modem checks | `cr8a14` was not installed. On `cr8a13`, Wi-Fi was not tested; front-camera app coverage and a GPS fix remain open. |
| SM-T377W | Android 13 / crDroid 9 | `cr9a5b` built only; `cr9a4b` booted Enforcing with camera and validated Wi-Fi | `cr9a4` failed in a system_server JNI crash loop. `cr9a5b` was not installed; no current release-candidate label is claimed. |
| [Google Pixel 2 XL (`taimen`)](devices/android-16.md#pixel-2-xl-taimen) | Android 16 / LineageOS 23.2 | `r10` booted Enforcing; netd, camera-provider and eBPF checks passed | r10 removed `com.google.android.ims`; this is not an IMS or cellular result. The scripted Wi-Fi join failed, while a later manual validation was reported separately. SIM, calls and mobile data were not validated. r10 uses test-keys with AVB verification and dm-verity disabled; it is not secure daily-driver evidence. |
| Pixel 2 XL | Android 16 / crDroid 12.14 | `r8` built only; the tested earlier round was `r7` | On r7, earpiece media level varied with volume; call level was not tested. No soak or thermal run was performed. |
| Pixel 2 XL | Android 16 / Bliss 19.6.1 | `r9` built only; the tested earlier round was `r8` | On r8, earpiece media level varied with volume; call level was not tested. A screen-on reclaim event killed cached apps in one session; SIM testing was not performed. |
| [Google Pixel XL (`marlin`)](devices/android-16.md#pixel-xl-marlin) | Android 16 / LineageOS 23.2 | `r4` built only | No device tests. |
| [Xiaomi Mi MIX 3 4G (`perseus`)](devices/android-16.md#mi-mix-3-4g-perseus) | Android 16 / LineageOS 23.2 | `r3` built only | No device tests; the phone was unavailable. |

## Source and verification notes

The [Tab E guide](devices/samsung/gteslte/README.md) documents the existing Android 13 / LineageOS 20 public overlay in [`manifests/lineage-20.0/gteslte.xml`](manifests/lineage-20.0/gteslte.xml): the target overlay is pinned at `round10b`, while the Android base follows moving [LineageOS/android](https://github.com/LineageOS/android) `lineage-20.0`. This overlay is a pinned source subset, not a full reproduction of the local Android 13 work. Vendor prerequisites and additional changes are described in the guide; proprietary inputs are not included.

The separate [LineageOS 17.1 public recipe](devices/samsung/gteslte/lineage-17.1.md) uses both [`manifests/lineage-17.1/gteslte.xml`](manifests/lineage-17.1/gteslte.xml) and [`manifests/lineage-17.1/r1-pinned.xml`](manifests/lineage-17.1/r1-pinned.xml). Its inline checks verify the annotated component tags and the complete checkout against those manifests without relying on a private or local-only checkout. Fresh validation on 2026-12-22 produced the artifact with SHA-256 `347df9aad2251c1f7d082ba30c8478e845b1eb866f9a98b48475cfe0da12c0cd`; it built successfully but was not boot-tested, and comparison found explained differences rather than bit identity. The recipe does not grant a license for Samsung proprietary input; obtain and use any required input separately.

Public phone component tags exist, but this repository has no complete public phone recipe or phone checkout. For taimen, `lineage-23.2-taimen-r7` anchors the tagged `device/google/taimen`, `device/google/wahoo`, and `kernel/google/wahoo` projects only; the r10 hardware result is a separate local round and is not a claim that r10 is publicly reproducible.
