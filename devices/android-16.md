# Android 16 port notes

The phone ports are preserved in local Git commits. Public component tags exist, but this repository has no complete public phone recipe or phone checkout. For taimen, `lineage-23.2-taimen-r7` anchors the tagged `device/google/taimen`, `device/google/wahoo`, and `kernel/google/wahoo` projects only. The r10 hardware result is a separate local round and is not a claim that r10 is publicly reproducible.

The device and kernel ports are separate from shared framework patches.

Measured snapshot: 2026-12-22 through 20:10 UTC. Runtime results below are tied to the exact ROM round named in each bullet. Build and package checks are not boot evidence.

**Dec 23, 2026 correction to the Dec 22 snapshot:** r10's scripted Wi-Fi join failed; a later manual Wi-Fi validation was reported separately. r10 used test-keys with AVB verification and dm-verity disabled, so it is not secure daily-driver evidence. The newer crDroid 12 r8 and Bliss 19.6.1 r9 builds are build-only; the tested rounds remain crDroid r7 and Bliss r8.

## Pixel 2 XL (taimen)

- **LineageOS 23.2 r10** is the latest measured LineageOS round. It booted to the active slot with `boot_completed=1` and SELinux Enforcing. The netd early-start fix held with 0 netd aborts; the lmkd and camera-provider fixes held; the controlled interrupted camera dump left the provider alive. eBPF reported 87 matching programs and Weaver was available. The crash sweep found no crash, ANR, watchdog or fatal-signal lines in this run.
- r10 hardware checks covered a front-camera photo in a lit room, speaker loopback and an earpiece loopback. The rear-camera photo was taken with the rear lens against the table, so it is not a useful rear-camera quality result. The scripted Wi-Fi join failed; a later manual Wi-Fi validation was reported separately. SIM calls, SMS and mobile data remain untested. r10 removes `com.google.android.ims`; this is not an IMS or cellular-support claim. It used test-keys with AVB verification and dm-verity disabled, so it is not secure daily-driver evidence.
- Historical **r7** booted with SELinux Enforcing; its wake test confirmed the `netd` startup and `epoll_pwait2` fixes. Separately, **r6** validated Wi-Fi before a data reset, and touch, fingerprint HAL, front and rear camera, video, speaker, Bluetooth discovery and NFC checks passed. Fingerprint enrolment was not completed by hand, sensor coverage was partial, and the app-launch soak was not repeated for r7.
- **Bliss 19.6.1 r8** booted with SELinux Enforcing. The run validated Wi-Fi and internet access, rear and front photos in a lit-room follow-up, speaker and earpiece loopback whose media level varied with volume, Bluetooth discovery and NFC. Call level was not tested. It had no crash, ANR, watchdog or fatal-signal lines. A Bliss screen-on reclaim burst killed cached applications, so the 13-app launch run and the reclaim behavior should not be conflated.
- **crDroid 12 r7** booted with SELinux Enforcing. The run passed the camera, speaker and earpiece loopback whose media level varied with volume, Bluetooth discovery, NFC and Wi-Fi validation, with eBPF and Weaver available, 0 crash/ANR/watchdog/fatal-signal lines and no observed kills during the 13-app launch set. Call level was not tested. No soak or thermal run was performed. The front-camera photo was taken in a lit room, so the earlier r6 dark-room limitation is retired for this round.
- **crDroid 12 r8** and **Bliss 19.6.1 r9** completed build/package checks but were not installed or device-tested. No release-candidate label is claimed for either build.

## Pixel XL (marlin)

- **LineageOS 23.2 r4** is the latest recorded package. Package checks passed, including boot size and the `getdents` policy. No Pixel XL device test was run; clean-build comparison is build evidence only.
- r3 was the previous recorded package; r2 lacked `getdents`. These package and policy checks do not establish runtime compatibility.

## Mi MIX 3 4G (perseus)

- **LineageOS 23.2 r3** is the latest build-only round. Package checks passed. The earlier r2 package added `getdents` and had matching package layout, loader and kernel-configuration checks against r1.
- No Mi MIX 3 device was available, so there is no boot, SELinux, connectivity or hardware evidence. Do not infer the regular 4G `perseus` result from 5G `andromeda` work or from an install-only/package check.

## First validation steps

1. On each device, boot the exact package, confirm boot completion over `adb`, record `getenforce`, and collect crash logs for `netd` and any IMS component present in that round.
2. On taimen, use the latest exact round, rerun the wake and app-launch checks after any new build, validate Wi-Fi with the intended network, then repeat camera, video, speaker, earpiece, Bluetooth, NFC, touch, fingerprint and sensor checks before making a broader compatibility claim. Test SIM calls, SMS and mobile data separately.
3. On marlin, first establish boot completion, `adb` access, and SELinux enforcing, then run the package's camera, audio, connectivity, and input smoke tests.
4. On perseus, first establish boot completion, `adb` access, and SELinux enforcing, then run the package's camera, audio, connectivity, and input smoke tests.
