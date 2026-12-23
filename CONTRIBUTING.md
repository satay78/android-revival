# Contributing

Android Revival records public source inputs, integration changes and compatibility evidence. Keep component history in its upstream project or public fork. Keep this repository focused on the smallest change that makes a source set or evidence record easier to review.

See [Release and reproducibility](RELEASE.md) for the evidence boundary and release checklist.

## Choose the change channel

### Open an upstream change

Use the upstream project’s normal review channel when the change is generic, useful beyond one device integration and reviewable without private inputs. For example, LineageOS changes belong in the review channel that project maintains, such as Gerrit, rather than in an Android Revival integration pull request. Start from a clean public base. Preserve the project’s normal history, notices and authorship. Name the affected project, target branch or tag, revision and exact test that supports the change.

Do not copy upstream source history into this repository. If the upstream change is still a proposal, describe it as a proposed change rather than an upstream merge.

### Open an integration change

Use an Android Revival pull request for a manifest pin, device-specific patch series, source provenance or compatibility record that joins several public projects. Keep the scope narrow. A patch does not replace a source pin, and a pinned source set does not prove that a build used only public inputs.

For a patch series, name the public base revision, preserve patch order and record each patch digest. When the source set changes, update the public manifest or other record that identifies it. For the Samsung Tab E targets, link the [device overview](devices/samsung/gteslte/README.md), the [LineageOS 17.1 guide](devices/samsung/gteslte/lineage-17.1.md) or the [LineageOS 20 overlay](manifests/lineage-20.0/gteslte.xml) as applicable. Do not add a second procedure when an existing public guide covers the same work.

## What a useful contribution includes

Identify the exact input and the evidence boundary together:

- device model and codename, including the exact variant where it matters;
- Android release, ROM line and round name;
- project, public repository and branch, tag or full revision;
- manifest revision and patch base, order and SHA-256 when patches are carried;
- source-access status: clean public or dependent on a separately supplied or unavailable input;
- result status: built, booted, hardware-tested, failed or not tested;
- output filename and SHA-256 when an artifact was produced;
- open checks and the next evidence needed.

Use a small record like this in the pull request description or linked evidence note. Replace the placeholders with the result from the exact run. Do not copy a result from another round or device.

```text
Device: <exact model> (<codename>)
Line / round: <Android release>, <ROM line>, <round>
Source: <public manifest or revision>; <patch base and ordered files>
Access: clean public | separately supplied or unavailable input: <name>
Result: built | failed | not tested; artifact <filename>, SHA-256 <digest>
Runtime: booted | hardware-tested | not tested; <named checks>
Open checks: <specific checks>
```

Do not transfer evidence between rounds or variants. A build-only result does not become a boot result, and a boot result does not become broad hardware support. List each test against the exact artifact, device and round that produced it.

## Source, rights and sanitization

Record public provenance and preserve upstream authorship, notices and source metadata. A public URL or manifest field is an identifier, not a conclusion about redistribution rights. Name separately supplied or proprietary inputs without copying them into this repository.

Do not add credentials, keys, private repository URLs, private filesystem paths, binary blobs or generated build outputs. Scrub shared logs of serial numbers, usernames, tokens, environment dumps, home-directory paths and unrelated host details. Retain the command context, public revision, relevant error or measurement and exit outcome needed to understand the result.

Do not add install or flash instructions. Do not present a package as supported, release-ready or reproduced when the recorded evidence only shows source availability or a successful build.

## Review checklist

Before opening a pull request, confirm that:

- the change uses the upstream channel or the integration channel for the reason stated above;
- every source pin, tag and patch has a public provenance trail;
- the exact variant, ROM line and round are unambiguous;
- source access, output comparison and runtime evidence are labelled separately;
- missing inputs, failed checks and open checks are disclosed;
- rights and credit are recorded as source facts, without inferring permission from a URL or build result;
- logs contain no keys, credentials, blobs or private details;
- the linked public guide or manifest is the existing procedure or source record for the claimed work;
- no package, image or install or flash instruction has been added.
