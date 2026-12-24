# Patch licenses

Each patch is licensed under the license of the file it modifies unless its row says otherwise.

This file records the license and provenance of the text patches in this repository. It grants no right to any proprietary vendor file or binary; the Samsung files a recipe names as private input are not in this repository.

## Tab E LineageOS 17.1

| Patch | SHA-256 | Modified files | Base | Author | Source commits | License |
|---|---|---|---|---|---|---|
| [`patches/lineage-17.1/gteslte/vendor/samsung/gteslte/0001-gteslte-t377w-vendor-makefiles.patch`](patches/lineage-17.1/gteslte/vendor/samsung/gteslte/0001-gteslte-t377w-vendor-makefiles.patch) | `d42d2c3f589697d174af5733876f3f1ac4d600b6f7a11a63587ac4a78d636a93` | `Android.mk`, `gteslte-vendor.mk` in [`Lost-Entrepreneur439/proprietary_vendor_samsung_gteslte`](https://github.com/Lost-Entrepreneur439/proprietary_vendor_samsung_gteslte) | [`f1c4e0981ccc5f2bb77fa9886cc4d6edad381e86`](https://github.com/Lost-Entrepreneur439/proprietary_vendor_samsung_gteslte/tree/f1c4e0981ccc5f2bb77fa9886cc4d6edad381e86) | James Cheng | `7ca32371e79790d438797ba1630b8efa7f30b995`, `6daa9b63866d18a174fa2da54332dd5ba2a07eff`, `fa22acd49b7f9f15419ce61b09e30754bd3235df`, `9d8565d9be09ef1346c7441c450b6f2fe99f0562`, `3e31ba41fccac767068f439ca03e39abb8c5abea` | Apache-2.0 |

Both modified files carry an Apache License, Version 2.0 header at the base commit: `Android.mk` lines 1-14 (Copyright (C) 2016 The CyanogenMod Project; Copyright (C) 2017-2021 The LineageOS Project) and `gteslte-vendor.mk` lines 1-13 (Copyright (C) 2017-2021 The LineageOS Project). The patch leaves those headers unchanged.
