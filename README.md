# Android Revival

Android Revival documents ports of newer Android releases to older phones and tablets. This repository contains source manifests and test notes, not installable ROMs.

## Compatibility matrix

**Test snapshot: 2026-12-21.** Results describe local builds. **Built only** means a package was produced but not tested on the device. **Booted** does not imply full hardware support.

| Device | Android / ROM | Revision and observed result | Caveat |
| --- | --- | --- | --- |
| [Samsung Galaxy Tab E 8.0 LTE SM-T377W (`gteslte`)](devices/samsung/gteslte/README.md) | Android 13 / LineageOS 20 | `round12d` booted; Wi-Fi and mic tested | Cellular unverified. Public manifest: `round10b`, not `round12d`. |
| SM-T377W | Android 12L / LineageOS 19.1 | `r15` built only | `r13` booted, with a radio daemon loop. |
| SM-T377W | Android 10 / LineageOS 17.1 | `r2` built only | `r1` booted. |
| SM-T377W | Android 14 / LineageOS 21 | `a14r16` built only | `a14r14` failed to boot. |
| SM-T377W | Android 10 / crDroid 6.28-g | `6.28-g` booted; outdoor GPS passed | Video recording failed. |
| SM-T377W | Android 12L / crDroid 8 | `cr8a10` built only | `cr8a8` booted. |
| SM-T377W | Android 13 / crDroid 9 | Prep only | No build or boot result. |
| [Google Pixel 2 XL (`taimen`)](devices/android-16.md#pixel-2-xl-taimen) | Android 16 / LineageOS 23.2 | `r7` booted; startup fixes verified against `r6` | IMS crashes persist. Only `r6` underwent the broader hardware and soak tests. |
| Pixel 2 XL | Android 16 / crDroid 12.14 | `r4b` booted; rear camera tested | Wi-Fi and front photo were not confirmed. |
| Pixel 2 XL | Android 16 / Bliss 19.6.1 | `r5` booted; rear camera tested | Wi-Fi and front photo were not confirmed. |
| [Google Pixel XL (`marlin`)](devices/android-16.md#pixel-xl-marlin) | Android 16 / LineageOS 23.2 | `r3` built only | No device tests. |
| [Xiaomi Mi MIX 3 4G (`perseus`)](devices/android-16.md#mi-mix-3-4g-perseus) | Android 16 / LineageOS 23.2 | `r2` built only | No device tests. |

## Source and verification notes

The [Tab E guide](devices/samsung/gteslte/README.md) and [`manifests/lineage-20.0/gteslte.xml`](manifests/lineage-20.0/gteslte.xml) document the public source manifest: the target overlay is pinned at `round10b`, while the Android base follows moving [LineageOS/android](https://github.com/LineageOS/android) `lineage-20.0`. Vendor prerequisites and additional changes are described in the guide; proprietary inputs are not included.

Phone changes are local only; there is no public phone checkout. New component tags use the form `<rom>-<version>-<device>-<round>`; earlier Samsung tags remain as named, and no phone tag is implied.
