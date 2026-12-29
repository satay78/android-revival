# Changelog

Updates and corrections to the published results and source sets, newest first.

## 2026-12-29

**2026-12-29 update:** the LineageOS 17.1 row now names recipe rev4 and its signed release package, `lineage-17.1-20261225-UNOFFICIAL-satay78-gteslte.zip`. The rev3 artifact, SHA-256 `ce43c11cb2c4dcf01eb7bb0ee4aa9b0b17c0681f5966791c158c4b3219dce453`, stays recorded in the [source-set evidence matrix](EVIDENCE.md#source-set-evidence-matrix) and in the guide.

## 2026-12-24

**Dec 24, 2026 update:** the LineageOS 17.1 row named the rev3 recipe build (2026-12-24); it now names recipe rev4 and the release tags `lineage-17.1-gteslte-satay78-20261225`. The previous revision's artifact, SHA-256 `347df9aad2251c1f7d082ba30c8478e845b1eb866f9a98b48475cfe0da12c0cd`, used a vendor pin that the current recipe no longer uses. The [source-set evidence matrix](EVIDENCE.md#source-set-evidence-matrix) records each public source set.

## 2026-12-23

**Dec 23, 2026 correction to the Dec 22 snapshot:** r10's scripted Wi-Fi join failed; a later manual Wi-Fi validation was reported separately. r10 uses test-keys with AVB verification and dm-verity disabled, so it is not secure daily-driver evidence. The newer Pixel crDroid 12 r8 and Bliss 19.6.1 r9 builds are build-only; the tested rows retain crDroid r7 and Bliss r8. For Tab E, the explicit `round12g`, `r3t2`, and `6.28-h` device cycles now supersede older build-only/boot-only descriptions, while Android 14 `a14r25` reached the setup wizard and `a14r26b` failed to boot from a camera JNI mismatch; no camera success or a14r26c/spike result is claimed.

## 2026-12-22

**Test snapshot: 2026-12-22; evidence cutoff 20:10 UTC.** Results describe local builds and device checks. **Built only** means a package was produced but not tested on the device. **Booted** does not imply full hardware support.
