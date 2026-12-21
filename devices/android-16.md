# Android 16 port notes

The phone ports are preserved in local Git commits. This repository does not yet contain a phone manifest or a complete build recipe. A clean rebuild still needs the exact source revisions for the device and kernel ports, the shared framework patch set, the Android base, and separately sourced proprietary inputs.

The device and kernel ports are separate from shared framework patches.

## Pixel 2 XL (taimen)

- LineageOS 23.2 r7 booted with SELinux enforcing. In the wake test, the `netd` startup abort and `epoll_pwait2` log flood were gone after dropping early `netd` start and falling back to `epoll_pwait` on `ENOSYS`.
- Google IMS crashes were still observed. No cellular claim is made.
- Separately, r6 validated Wi-Fi before a data reset, and touch, fingerprint, front and rear camera, video, speaker, Bluetooth discovery, and NFC checks passed. Sensor coverage was partial. The app-launch soak passed on r6 and was not repeated for r7.
- Bliss 19.6.1 r5 and crDroid 12.14 r4b each booted. The crDroid package says r4; the successful rebuild is called r4b. For each, rear camera, speaker, Bluetooth discovery, and NFC checks passed; earpiece loopback signal was weak. Wi-Fi connectivity and a front photo in good light remained unverified. Google IMS crashes were observed, and no soak was run.

## Pixel XL (marlin)

- LineageOS 23.2 r3 package checks passed, including boot size and the `getdents` policy. No device test was run.
- The r2 package was missing `getdents`.

## Mi MIX 3 4G (perseus)

- LineageOS 23.2 r2 adds `getdents`. Package layout, loader, and kernel configuration were checked.
- There is no boot or hardware evidence for this device.

## First validation steps

1. On each device, boot the exact package, confirm boot completion over `adb`, record `getenforce`, and collect crash logs for `netd` and Google IMS.
2. On taimen, repeat the r7 wake test and app-launch soak, connect to Wi-Fi, rerun the camera, video, speaker, earpiece, Bluetooth, NFC, touch, fingerprint, and sensor checks, then test SIM calls, SMS, and mobile data before claiming cellular connectivity.
3. On marlin, first establish boot completion, `adb` access, and SELinux enforcing, then run the package's camera, audio, connectivity, and input smoke tests.
4. On perseus, first establish boot completion, `adb` access, and SELinux enforcing, then run the package's camera, audio, connectivity, and input smoke tests.
