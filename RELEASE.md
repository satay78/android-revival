# Release and reproducibility

Android Revival is a public record of source inputs, manifests, patch provenance and compatibility evidence. It is not an installable-ROM download or an installation guide. This repository does not publish packages, keys, proprietary files or generated build outputs.

For contribution routing and evidence fields, see [Contributing](CONTRIBUTING.md).

## Keep the evidence dimensions separate

Record these dimensions independently. None substitutes for another.

### Source access

- **Clean public:** a fresh checkout uses the named public manifest, public revisions or tags and recorded text patches, without a private checkout, local overlay or unlisted input.
- **Restricted or unavailable input:** the result depends on a separately supplied, proprietary or otherwise unavailable input. Name the dependency and stop the claim at that boundary.

Publicly fetchable does not settle rights. A proprietary input can be hosted at a public URL and still require separate authorization. Record source access and rights as separate facts.

### Output match

- **Byte-identical:** final artifact bytes match the named reference by SHA-256.
- **Explained differences:** comparison was performed and every difference has a recorded explanation.
- **Unresolved:** comparison was attempted and differences remain unexplained.
- **Not compared:** no byte comparison was performed.

### Runtime and artifact proof

- **Built:** the named artifact was produced and the named build checks passed. This does not prove booting or hardware behavior.
- **Booted:** the exact artifact reached the stated boot result on the named device.
- **Hardware-tested:** the listed checks ran on that exact artifact and device.
- **Artifact proof:** record the exact filename, size when useful and SHA-256 calculated from the final bytes.

Do not infer output matching from a successful build or a pinned manifest. Do not infer runtime support from source access or output matching.

## Exact variant and round

Every result must name the device model, codename, Android release, ROM line, manifest or revision set and round. Keep results from different rounds separate, even when the device and ROM line are the same. A result from one model or round cannot silently support another.

For current public source records, use the [Tab E overview](devices/samsung/gteslte/README.md), the [LineageOS 17.1 public guide](devices/samsung/gteslte/lineage-17.1.md) and the [LineageOS 20 overlay](manifests/lineage-20.0/gteslte.xml) as the relevant public references. Link the record that supplied the input rather than restating an unpinned procedure.

Source access for the SM-T377W (`gteslte`) [LineageOS 17.1 public guide](devices/samsung/gteslte/lineage-17.1.md), rev4: restricted or unavailable input: 6 named SM-T377W stock files, plus the five T377W Wi-Fi files of the device-tree Wi-Fi input set (copied from 5 of the 6)

## Keys and recovery boundaries

Test-keys identify a development signing state. They are not release-signing evidence and do not establish a release candidate. A release candidate requires a verifiable release signature and public verification material. Never publish signing secrets, ADB keys or credentials.

A recovery path is tested only when the exact artifact and exact device variant were restored through the recorded path and the observed result is documented. Do not call recovery tested because a source tree built, a device booted, or an artifact was compared.

Do not add install or flash steps, hosted package links or support promises to this repository.

## Evidence record

Use a joined record that keeps source, output and runtime claims distinct:

```text
Device / codename: <exact model> (<codename>)
Android / ROM / round: <release> / <line> / <round>
Source access: clean public | restricted or unavailable: <named input>
Manifest and revisions: <manifest>, <project revisions or tags>, <patch order>
Build result: built | failed | not tested
Artifact: <filename>, size <bytes>, SHA-256 <digest>
Output match: byte-identical | explained differences | unresolved | not compared
Runtime: booted | hardware-tested | not tested; <exact checks>
Open checks: <specific failures, skips or remaining tests>
Recovery: tested for this exact artifact and variant | not tested
```

## Release candidate checklist

Before calling an artifact a release candidate, publish one clear record that answers each item:

- [ ] exact device variant, Android release, ROM line and round;
- [ ] source-access status, including every separately supplied or unavailable input;
- [ ] manifest, revisions or tags, patch order and patch digests;
- [ ] build result and artifact filename, exact size and SHA-256;
- [ ] output-match status recorded independently from source access;
- [ ] a real-device boot result and named hardware tests are recorded for the exact artifact, device and round;
- [ ] every failed, skipped and still-open check disclosed;
- [ ] source provenance, notices and credits reviewed without inferring rights from a URL or build result;
- [ ] a verifiable release signature and public verification material are recorded; test-keys do not qualify;
- [ ] the exact artifact and exact device variant were restored through the recorded recovery path and the observed result is documented;
- [ ] no signing secret, private material, binary, hosted package or install or flash instruction appears in the public surface.

This checklist makes the evidence boundary visible. It does not turn a source publication into an installable release.
