# Android Revival

Android Revival is a public source project for overlays targeting older Android devices. Its first available overlay is for the Samsung Galaxy Tab E 8.0 LTE **SM-T377W** (`gteslte`). It sits alongside the upstream [LineageOS/android](https://github.com/LineageOS/android) tree; the upstream repository supplies the moving Android 13 / LineageOS 20 base, while this project supplies target-specific source revisions.

## Scope

- **Target:** SM-T377W only (`gteslte`). Other Galaxy Tab E variants and other devices are outside this checkout's stated scope.
- **Base:** Android 13 / LineageOS 20, initialized from upstream `lineage-20.0`.
- **Overlay:** three satay78 projects are pinned to commits tagged `lineage-20.0-round10b` plus six pinned `samsungexynos3475` hardware components.

- **Manifest:** [`manifests/lineage-20.0/gteslte.xml`](manifests/lineage-20.0/gteslte.xml).
- **Device checkout guide:** [`devices/samsung/gteslte/README.md`](devices/samsung/gteslte/README.md).

No vendor projects or proprietary blobs are included. This repository is a source overlay and makes no build, boot, flashing, or runtime guarantee.
