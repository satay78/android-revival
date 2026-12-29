# Android Revival

Android Revival documents ports of newer Android releases to older phones and tablets.
This repository contains source manifests, build guides and test notes, not installable ROMs.

## Devices

| Device | Android / ROM | Status | Guide |
| --- | --- | --- | --- |
| Samsung Galaxy Tab E 8.0 LTE SM-T377W (`gteslte`) | Android 10 / LineageOS 17.1 | Release build | [LineageOS 17.1 guide](devices/samsung/gteslte/lineage-17.1.md) |
| Samsung Galaxy Tab E 8.0 LTE SM-T377W (`gteslte`) | Android 10 / crDroid 6.28 | Boots; camera not reached | [Tab E guide](devices/samsung/gteslte/README.md) |
| Samsung Galaxy Tab E 8.0 LTE SM-T377W (`gteslte`) | Android 12L / LineageOS 19.1 | Boots; Wi-Fi not tested | [Tab E guide](devices/samsung/gteslte/README.md) |
| Samsung Galaxy Tab E 8.0 LTE SM-T377W (`gteslte`) | Android 12L / crDroid 8 | Boots; Wi-Fi works; front video fails | [Tab E guide](devices/samsung/gteslte/README.md) |
| Samsung Galaxy Tab E 8.0 LTE SM-T377W (`gteslte`) | Android 13 / LineageOS 20 | Boots; camera partial | [Tab E guide](devices/samsung/gteslte/README.md) |
| Samsung Galaxy Tab E 8.0 LTE SM-T377W (`gteslte`) | Android 13 / crDroid 9 | Boots; camera and Wi-Fi work | [Tab E guide](devices/samsung/gteslte/README.md) |
| Samsung Galaxy Tab E 8.0 LTE SM-T377W (`gteslte`) | Android 14 / LineageOS 21 | Boots to setup wizard | [Tab E guide](devices/samsung/gteslte/README.md) |
| Google Pixel 2 XL (`taimen`) | Android 16 / LineageOS 23.2 | Boots; cellular not tested | [Android 16 guide](devices/android-16.md#pixel-2-xl-taimen) |
| Google Pixel 2 XL (`taimen`) | Android 16 / crDroid 12.14 | Boots | [Android 16 guide](devices/android-16.md#pixel-2-xl-taimen) |
| Google Pixel 2 XL (`taimen`) | Android 16 / Bliss 19.6.1 | Boots | [Android 16 guide](devices/android-16.md#pixel-2-xl-taimen) |
| Google Pixel XL (`marlin`) | Android 16 / LineageOS 23.2 | Built only | [Android 16 guide](devices/android-16.md#pixel-xl-marlin) |
| Xiaomi Mi MIX 3 4G (`perseus`) | Android 16 / LineageOS 23.2 | Built only | [Android 16 guide](devices/android-16.md#mi-mix-3-4g-perseus) |

**Built only** means a package was produced but not tested on the device. **Boots** does not mean full hardware support. [EVIDENCE.md](EVIDENCE.md) gives the round and the open checks behind each status.

## Build from source

The [Tab E LineageOS 17.1 guide](devices/samsung/gteslte/lineage-17.1.md) is a complete build recipe from public manifests. It also needs Samsung stock files that you obtain yourself; the guide names each one with its SHA-256. The [Tab E guide](devices/samsung/gteslte/README.md) and the [Android 16 guide](devices/android-16.md) describe the other ports and their public sources.

## Evidence

[EVIDENCE.md](EVIDENCE.md) records each round's result, the public source sets, their component pins and their release blockers.

## Changes

[CHANGELOG.md](CHANGELOG.md) lists updates and corrections, newest first.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). [RELEASE.md](RELEASE.md) sets the terms for reporting a result and for a release.

## Licences

[PATCH-LICENSES.md](PATCH-LICENSES.md) records the licence and provenance of each patch in this repository. The repository carries no Samsung proprietary file and grants no right to one.

## Maintainer

[satay78](https://github.com/satay78). Questions and reports: open an issue in this repository.
