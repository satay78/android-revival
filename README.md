# Android Revival

Android Revival documents ports of newer Android releases to older phones and tablets. This repository contains source manifests and test notes, not installable ROMs.

## Compatibility matrix

**Test snapshot: 2026-12-21, except the LineageOS 17.1 recipe build on 2026-12-22.** Results describe local builds. **Built only** means a package was produced but not tested on the device. **Booted** does not imply full hardware support.

| Device | Android / ROM | Revision and observed result | Caveat |
| --- | --- | --- | --- |
| [Samsung Galaxy Tab E 8.0 LTE SM-T377W (`gteslte`)](devices/samsung/gteslte/README.md) | Android 13 / LineageOS 20 | `round12d` booted; Wi-Fi and mic tested | Cellular unverified. Public manifest: `round10b`, not `round12d`. |
| SM-T377W | Android 12L / LineageOS 19.1 | `r15` built only | `r13` booted, with a radio daemon loop. |
| SM-T377W | Android 10 / LineageOS 17.1 | [Public recipe](devices/samsung/gteslte/lineage-17.1.md); artifact SHA-256 `347df9aad2251c1f7d082ba30c8478e845b1eb866f9a98b48475cfe0da12c0cd`, built only | Fresh 2026-12-22 result was not boot-tested and is not bit-identical to the historical r1 output; `r1` boot evidence is separate. |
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

The [Tab E guide](devices/samsung/gteslte/README.md) documents the existing Android 13 / LineageOS 20 public overlay in [`manifests/lineage-20.0/gteslte.xml`](manifests/lineage-20.0/gteslte.xml): the target overlay is pinned at `round10b`, while the Android base follows moving [LineageOS/android](https://github.com/LineageOS/android) `lineage-20.0`. This overlay is a pinned source subset, not a full reproduction of the local Android 13 work. Vendor prerequisites and additional changes are described in the guide; proprietary inputs are not included.

The separate [LineageOS 17.1 public recipe](devices/samsung/gteslte/lineage-17.1.md) uses both [`manifests/lineage-17.1/gteslte.xml`](manifests/lineage-17.1/gteslte.xml) and [`manifests/lineage-17.1/r1-pinned.xml`](manifests/lineage-17.1/r1-pinned.xml). Its inline checks verify the annotated component tags and the complete checkout against those manifests without relying on a private or local-only checkout. Fresh validation on 2026-12-22 produced the artifact with SHA-256 `347df9aad2251c1f7d082ba30c8478e845b1eb866f9a98b48475cfe0da12c0cd`; it built successfully but was not boot-tested, and comparison found explained differences rather than bit identity. The recipe does not grant a license for Samsung proprietary input; obtain and use any required input separately under its own terms. No proprietary input is included here.

Phone changes are local only; there is no public phone checkout. New component tags use the form `<rom>-<version>-<device>-<round>`; earlier Samsung tags remain as named, and no phone tag is implied.
