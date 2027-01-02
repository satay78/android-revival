#!/usr/bin/env python3
"""Fail-closed offline and checkout verification for the Android Revival recipes.

This tool validates only recorded metadata and an already-materialized checkout.  It
never runs repo sync or a build.  ``checkout taimen --apply`` is the sole mode that
writes an existing checkout, and it applies only the reviewed text patch series after
an isolated-index preflight of the complete set.  The same holds for the crDroid 8
``gteslte-crdroid8`` device mode, which also has a ``vendor`` command that compares the
assembled ``vendor/samsung/gteslte`` tree with the recorded tree.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import pathlib
import re
import subprocess
import stat
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import Iterable

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHA = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
SAFE_PATH = re.compile(r"^[A-Za-z0-9._+-]+(?:/[A-Za-z0-9._+-]+)*$")
PATCH_NAME = re.compile(r"^([0-9]{4})-[A-Za-z0-9._+-]+\.patch$")
ADB_KEY_NAME = re.compile(
    r"^(?:adb_keys(?:[._-].*)?|adbkey(?:[._-].*)?|.*-adbkey\.pub)$",
    re.IGNORECASE | re.DOTALL,
)
TAIMEN_OUTPUT_LINKS = {
    pathlib.PurePosixPath("root/adb_keys"): pathlib.PurePosixPath("product/etc/security/adb_keys"),
    pathlib.PurePosixPath("recovery/root/adb_keys"): pathlib.PurePosixPath("product/etc/security/adb_keys"),
    pathlib.PurePosixPath(
        "obj/PACKAGING/target_files_intermediates/lineage_taimen-target_files/ROOT/adb_keys"
    ): pathlib.PurePosixPath(
        "obj/PACKAGING/target_files_intermediates/lineage_taimen-target_files/PRODUCT/etc/security/adb_keys"
    ),
    pathlib.PurePosixPath(
        "obj/PACKAGING/target_files_intermediates/lineage_taimen-target_files/BOOT/RAMDISK/adb_keys"
    ): pathlib.PurePosixPath(
        "obj/PACKAGING/target_files_intermediates/lineage_taimen-target_files/PRODUCT/etc/security/adb_keys"
    ),
}
SERIES_HEADER = ["project_path", "upstream_url", "base_sha", "source_commit", "patch", "sha256", "expected_tree"]
TAIMEN_ROUND = "taimen-r12"
TAIMEN_PATCHES = 21
TAIMEN_PATCHED_PROJECTS = 18
TAIMEN_TAG = "refs/tags/lineage-23.2-taimen-r12"
# The three satay78 forks: pinned by full commit SHA (manifest revision); the build tag is upstream= only.
TAIMEN_TAGGED = {
    "device/google/taimen": ("https://github.com/satay78/android_device_google_taimen", "46791006a0c38190de3addeb661caccbbdd30297"),
    "device/google/wahoo": ("https://github.com/satay78/android_device_google_wahoo", "53189b21e5f4956ac7832e734cb0a6c82ccc63b0"),
    "kernel/google/wahoo": ("https://github.com/satay78/android_kernel_google_wahoo", "8eab3ae101e523b54b8558092ef17f32a4a331d9"),
}
# Marlin trees shared with taimen: pinned public satay78 commits, no tag.
TAIMEN_MARLIN_PINS = {
    "device/google/marlin": ("satay78/android_device_google_marlin", "76566228e1a21d20a868941c26c6aafdbea2dd33"),
    "kernel/google/marlin": ("satay78/android_kernel_google_marlin", "9d2dbf76635ba8fa44e8838b700da08887251bdd"),
}
FETCH_ROOTS = frozenset({"https://github.com", "https://android.googlesource.com", "..", "ssh://git@github.com"})
# crDroid 8 gteslte release recipe: public HTTPS roots only.
CR8_FETCH_ROOTS = frozenset({"https://github.com", "https://gitlab.com", "https://android.googlesource.com"})
CR8_DEVICE = "gteslte-crdroid8"
CR8_MANIFEST = "manifests/crdroid-8/gteslte-cr8a16-pinned.xml"
CR8_SERIES = "manifests/crdroid-8/gteslte-cr8a16-series.tsv"
CR8_VENDOR_LISTING = "manifests/crdroid-8/gteslte-cr8a16-vendor-tree.tsv"
CR8_PATCH_ROOT = "patches/crdroid-8/gteslte-cr8a16"
CR8_PROJECTS = 1157
CR8_PATCHES = 29
CR8_PATCHED_PROJECTS = 12
CR8_TAG = "refs/tags/crdroid-8-gteslte-cr8a20"
CR8_ADB_PATH = "packages/modules/adb"
CR8_ADB_URL = "https://github.com/satay78/android_packages_modules_adb"
CR8_ADB_SHA = "4b6d42b69472bd84c2d359f72a92ca04f18c88f2"
CR8_ADB_TREE = "fdc9517f107e66148305bd157c18f7b2fa8d8251"
# The three satay78 forks: pinned by full commit SHA (manifest revision); the build tag is upstream= only.
CR8_TAGGED = {
    "device/samsung/gteslte": ("https://github.com/satay78/android_device_samsung_gteslte", "701bbcef048bbc8002e8e90a8d2c548d9dad4110"),
    "device/samsung/universal3475-common": ("https://github.com/satay78/android_device_samsung_universal3475-common", "deb5572459c027eb008d98dc5703abc403fd9e12"),
    "kernel/samsung/universal3475": ("https://github.com/satay78/android_kernel_samsung_universal3475", "350b87f36dea10dd20c905bfe094c319c9e47b4b"),
}
# Pinned public vendor projects (B11 and the public vendor base); no tag.
CR8_VENDOR_PINS = {
    "vendor/samsung": ("satay78/proprietary_vendor_samsung", "78e1613093a31d6206fb76cb70c569487df78720"),
    "vendor/samsung/gteslte": ("satay78/proprietary_vendor_samsung_gteslte", "85b273169fc6c1a7eb784af0be31bbd12a0025e8"),
}
CR8_VENDOR_BASE_TREE = "ca423de52b0c5a3a15ebcc206e4fbab6a8e27c06"
CR8_VENDOR_TREE = "02ef7c4746044ac9a928a39f69dafb030ec5d1a0"
CR8_VENDOR_FILES = 87
CR8_VENDOR_PRIVATE_FILES = 13
CR8_VENDOR_HEADER = ["path", "mode", "size", "sha256", "origin"]
GTESLTE_TAG = "refs/tags/lineage-17.1-gteslte-r1-clean"
GTESLTE_TAGGED = {
    "device/samsung/gteslte": "satay78/android_device_samsung_gteslte",
    "device/samsung/universal3475-common": "satay78/android_device_samsung_universal3475-common",
    "kernel/samsung/exynos3475": "satay78/android_kernel_samsung_exynos3475",
}


class VerificationError(RuntimeError):
    pass


@dataclass(frozen=True)
class Project:
    path: str
    name: str
    revision: str
    remote: str
    upstream: str | None = None


@dataclass(frozen=True)
class Manifest:
    projects: dict[str, Project]
    remotes: dict[str, str]
    default_remote: str


def fail(message: str) -> None:
    raise VerificationError(message)


def norm_https(raw: str, label: str) -> tuple[str, str, int, str]:
    parsed = urllib.parse.urlsplit(raw)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        fail(f"{label}: expected public HTTPS URL")
    if parsed.query or parsed.fragment or parsed.port not in (None, 443):
        fail(f"{label}: URL has query, fragment, or nonstandard port")
    path = parsed.path.rstrip("/")
    if path.endswith(".git"):
        path = path[:-4]
    if not path:
        fail(f"{label}: URL has no repository path")
    return ("https", parsed.hostname.lower(), 443, path)


def remote_value(raw: str, label: str, roots: frozenset[str] = FETCH_ROOTS) -> str:
    """Validate one of the fetch roots used by the reviewed manifests."""
    if raw not in roots:
        fail(f"{label}: unsupported fetch root")
    return raw


def expected_url(fetch: str, name: str, label: str) -> tuple[str, str, int, str]:
    if fetch in {".", ".."} or fetch.startswith("./") or fetch.startswith("../"):
        # The real r1 platform manifest uses fetch=".." for its GitHub remote.
        # The project name carries the canonical owner/repository in that form.
        if "/" not in name:
            fail(f"{label}: relative fetch cannot resolve project name")
        return norm_https("https://github.com/" + name, label)
    parsed = urllib.parse.urlsplit(fetch)
    if parsed.scheme != "https":
        fail(f"{label}: project consumes a non-HTTPS remote")
    return norm_https(fetch.rstrip("/") + "/" + name, label)


def safe_project_path(path: str, label: str) -> None:
    if not SAFE_PATH.fullmatch(path) or any(part in {".", ".."} for part in path.split("/")):
        fail(f"{label}: unsafe project path")


def parse_manifest(path: pathlib.Path, inherited: Manifest | None = None, roots: frozenset[str] = FETCH_ROOTS) -> Manifest:
    if not path.is_file() or path.is_symlink():
        fail(f"manifest must be a regular file: {path}")
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        fail(f"cannot parse manifest {path}: {exc}")
    remotes: dict[str, str] = dict(inherited.remotes) if inherited else {}
    for node in root.findall("remote"):
        name, fetch = node.attrib.get("name"), node.attrib.get("fetch")
        if not name or name in remotes:
            fail(f"invalid or duplicate remote in {path}")
        remotes[name] = remote_value(fetch or "", f"manifest remote {name}", roots)
    default = root.find("default")
    default_remote = default.attrib.get("remote") if default is not None else (inherited.default_remote if inherited else None)
    if not default_remote or default_remote not in remotes:
        fail(f"manifest default remote missing: {path}")
    projects: dict[str, Project] = {}
    for node in root.iter("project"):
        name = node.attrib.get("name")
        project_path = node.attrib.get("path") or name
        revision = node.attrib.get("revision")
        remote = node.attrib.get("remote", default_remote)
        if not name or not project_path or not revision or remote not in remotes:
            fail(f"invalid project metadata in {path}: {project_path or name}")
        safe_project_path(project_path, f"project {project_path}")
        safe_project_path(name, f"project name {name}")
        if project_path in projects:
            fail(f"duplicate project path: {project_path}")
        if not SHA.fullmatch(revision):
            fail(f"project revision is not a full SHA: {project_path}")
        projects[project_path] = Project(project_path, name, revision, remote, node.attrib.get("upstream"))
    if not projects:
        fail(f"manifest contains no projects: {path}")
    return Manifest(projects, remotes, default_remote)


def regular_under(path: pathlib.Path, root: pathlib.Path, label: str) -> pathlib.Path:
    if not SAFE_PATH.fullmatch(path.as_posix()):
        fail(f"{label}: unsafe path")
    current = root
    for part in path.parts:
        current /= part
        if current.is_symlink():
            fail(f"{label}: symlink component")
    try:
        full = current.resolve(strict=True)
    except FileNotFoundError:
        fail(f"{label}: file does not exist")
    if root.resolve() not in full.parents or not full.is_file():
        fail(f"{label}: traversal or non-regular file")
    return full


def validate_consumed_remotes(manifest: Manifest) -> None:
    for path, project in manifest.projects.items():
        expected_url(manifest.remotes[project.remote], project.name, f"manifest project {path}")


def taimen_inputs(root: pathlib.Path) -> dict[str, object]:
    manifest_path = root / f"manifests/lineage-23.2/{TAIMEN_ROUND}-pinned.xml"
    series_path = root / f"manifests/lineage-23.2/{TAIMEN_ROUND}-series.tsv"
    patch_root = root / f"patches/lineage-23.2/{TAIMEN_ROUND}"
    manifest = parse_manifest(manifest_path)
    if not patch_root.is_dir() or patch_root.is_symlink():
        fail(f"patch root must be a regular directory: {patch_root}")
    if len(manifest.projects) != 1180:
        fail(f"expected 1,180 unique manifest projects, found {len(manifest.projects)}")
    validate_consumed_remotes(manifest)
    for path, (fork_url, fork_sha) in TAIMEN_TAGGED.items():
        project = manifest.projects.get(path)
        if project is None or project.name != norm_https(fork_url, path)[3].lstrip("/"):
            fail(f"fork project metadata mismatch: {path}")
        if project.revision != fork_sha or project.upstream != TAIMEN_TAG:
            fail(f"fork project is not pinned to {fork_sha} with upstream {TAIMEN_TAG}: {path}")
    for path, (name, sha) in TAIMEN_MARLIN_PINS.items():
        project = manifest.projects.get(path)
        if project is None or project.name != name or project.revision != sha:
            fail(f"marlin pin mismatch: {path}")
    rows = read_series(series_path)
    if len(rows) != TAIMEN_PATCHES:
        fail(f"expected {TAIMEN_PATCHES} patches, found {len(rows)}")
    by_project: dict[str, list[tuple[int, dict[str, str], pathlib.Path]]] = {}
    seen: set[str] = set()
    for row in rows:
        path = row["project_path"]
        project = manifest.projects.get(path)
        if project is None:
            fail(f"patch project absent from manifest: {path}")
        if project.revision != row["base_sha"] or not SHA.fullmatch(row["base_sha"]):
            fail(f"base SHA mismatch: {path}")
        if not SHA.fullmatch(row["source_commit"]) or not SHA.fullmatch(row["expected_tree"]):
            fail(f"source/expected SHA malformed: {path}")
        if not SHA256.fullmatch(row["sha256"]):
            fail(f"patch SHA-256 malformed: {path}")
        if expected_url(manifest.remotes[project.remote], project.name, f"manifest project {path}") != norm_https(row["upstream_url"], f"series URL {path}"):
            fail(f"series URL mismatch: {path}")
        prefix = f"patches/lineage-23.2/{TAIMEN_ROUND}/{path}/"
        if not row["patch"].startswith(prefix):
            fail(f"patch path outside project directory: {path}")
        rel = pathlib.PurePosixPath(row["patch"])
        if any(part in {"", ".", ".."} for part in rel.parts):
            fail(f"unsafe patch path: {row['patch']}")
        match = PATCH_NAME.fullmatch(rel.name)
        if not match or row["patch"] in seen:
            fail(f"patch filename/order malformed: {row['patch']}")
        seen.add(row["patch"])
        patch = regular_under(pathlib.Path(*rel.relative_to(f"patches/lineage-23.2/{TAIMEN_ROUND}").parts), patch_root, f"patch {row['patch']}")
        data = patch.read_bytes()
        if b"\0" in data or b"GIT binary patch" in data:
            fail(f"binary patch is not allowed: {row['patch']}")
        if any(marker in data for marker in (b"/Users/", b"/home/", b"vendor/extra", b"ADB_VENDOR_KEYS", b"adbkey")):
            fail(f"private input marker in patch: {row['patch']}")
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            fail(f"patch SHA-256 mismatch: {row['patch']}")
        by_project.setdefault(path, []).append((int(match.group(1)), row, patch))
    tagged = set(TAIMEN_TAGGED)
    if len(by_project) != TAIMEN_PATCHED_PROJECTS or (tagged | set(TAIMEN_MARLIN_PINS)) & set(by_project):
        fail(f"expected {TAIMEN_PATCHED_PROJECTS} patched projects plus 3 pinned forks and 2 pinned marlin trees")
    if set(manifest.projects) & tagged != tagged:
        fail("pinned fork projects missing from manifest")
    for path, entries in by_project.items():
        if [number for number, _, _ in entries] != list(range(1, len(entries) + 1)):
            fail(f"patch order has a gap: {path}")
        if len({row["expected_tree"] for _, row, _ in entries}) != 1:
            fail(f"expected_tree differs within project: {path}")
    return {"manifest": manifest, "rows": rows, "by_project": by_project, "tagged": tagged}


def read_series(path: pathlib.Path) -> list[dict[str, str]]:
    if not path.is_file() or path.is_symlink():
        fail(f"series must be a regular file: {path}")
    try:
        with path.open(newline="", encoding="utf-8") as stream:
            reader = csv.DictReader(stream, delimiter="\t")
            if reader.fieldnames != SERIES_HEADER:
                fail("series TSV header mismatch")
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        fail(f"cannot read series TSV {path}: {exc}")
    if any(set(row) != set(SERIES_HEADER) or any(value is None for value in row.values()) for row in rows):
        fail("series TSV row/header mismatch")
    return rows


def gteslte_inputs(root: pathlib.Path, manifest_dir: pathlib.Path | None = None) -> dict[str, object]:
    directory = manifest_dir or (root / "manifests/lineage-17.1")
    platform = parse_manifest(directory / "r1-pinned.xml")
    overlay = parse_manifest(directory / "gteslte.xml", platform)
    projects = dict(platform.projects)
    for path, project in overlay.projects.items():
        if path in projects:
            fail(f"duplicate platform/overlay project path: {path}")
        projects[path] = project
    if len(projects) != 797:
        fail(f"expected 797 unique platform+overlay projects, found {len(projects)}")
    validate_consumed_remotes(platform)
    validate_consumed_remotes(overlay)
    overlay_root = ET.parse(directory / "gteslte.xml").getroot()
    platform_root = ET.parse(directory / "r1-pinned.xml").getroot()
    target_links = []
    for manifest_root in (platform_root, overlay_root):
        for project_node in manifest_root.iter("project"):
            project_path = project_node.attrib.get("path") or project_node.attrib.get("name")
            for link_node in project_node.findall("linkfile"):
                if link_node.attrib.get("dest") == "kernel/samsung/universal3475":
                    target_links.append((project_path, link_node.attrib.get("src")))
    if target_links != [("kernel/samsung/exynos3475", ".")]:
        fail("overlay kernel linkfile metadata is missing, duplicated, or owned by another project")
    for path, name in GTESLTE_TAGGED.items():
        project = overlay.projects.get(path)
        if project is None or project.name != name or project.upstream != GTESLTE_TAG:
            fail(f"tag-pinned Tab E metadata mismatch: {path}")
    return {"platform": platform, "overlay": overlay, "projects": projects, "manifest_dir": directory}


def cr8_inputs(root: pathlib.Path) -> dict[str, object]:
    manifest = parse_manifest(root / CR8_MANIFEST, roots=CR8_FETCH_ROOTS)
    patch_root = root / CR8_PATCH_ROOT
    if not patch_root.is_dir() or patch_root.is_symlink():
        fail(f"patch root must be a regular directory: {patch_root}")
    if len(manifest.projects) != CR8_PROJECTS:
        fail(f"expected {CR8_PROJECTS:,} unique manifest projects, found {len(manifest.projects)}")
    validate_consumed_remotes(manifest)
    upstream_rows = {path for path, project in manifest.projects.items() if project.upstream is not None}
    if upstream_rows != set(CR8_TAGGED):
        fail("only the three tagged forks may carry upstream=")
    for path, (fork_url, fork_sha) in CR8_TAGGED.items():
        project = manifest.projects.get(path)
        if project is None or project.name != norm_https(fork_url, path)[3].lstrip("/"):
            fail(f"fork project metadata mismatch: {path}")
        if project.revision != fork_sha or project.upstream != CR8_TAG:
            fail(f"fork project is not pinned to {fork_sha} with upstream {CR8_TAG}: {path}")
    adb = manifest.projects.get(CR8_ADB_PATH)
    if (
        adb is None
        or adb.revision != CR8_ADB_SHA
        or expected_url(manifest.remotes[adb.remote], adb.name, CR8_ADB_PATH) != norm_https(CR8_ADB_URL, CR8_ADB_PATH)
    ):
        fail(f"ADB pin mismatch: {CR8_ADB_PATH} must use {CR8_ADB_URL} at {CR8_ADB_SHA}")
    for path, (name, sha) in CR8_VENDOR_PINS.items():
        project = manifest.projects.get(path)
        if project is None or project.name != name or project.revision != sha or project.remote != "github":
            fail(f"vendor pin mismatch: {path}")
    rows = read_series(root / CR8_SERIES)
    if len(rows) != CR8_PATCHES:
        fail(f"expected {CR8_PATCHES} patch rows, found {len(rows)}")
    by_project: dict[str, list[tuple[int, dict[str, str], pathlib.Path]]] = {}
    seen: set[str] = set()
    for row in rows:
        path = row["project_path"]
        project = manifest.projects.get(path)
        if project is None:
            fail(f"patch project absent from manifest: {path}")
        if project.revision != row["base_sha"] or not SHA.fullmatch(row["base_sha"]):
            fail(f"base SHA mismatch: {path}")
        if not SHA.fullmatch(row["source_commit"]) or not SHA.fullmatch(row["expected_tree"]):
            fail(f"source/expected SHA malformed: {path}")
        if not SHA256.fullmatch(row["sha256"]):
            fail(f"patch SHA-256 malformed: {path}")
        if expected_url(manifest.remotes[project.remote], project.name, f"manifest project {path}") != norm_https(row["upstream_url"], f"series URL {path}"):
            fail(f"series URL mismatch: {path}")
        prefix = f"{CR8_PATCH_ROOT}/{path}/"
        if not row["patch"].startswith(prefix):
            fail(f"patch path outside project directory: {path}")
        rel = pathlib.PurePosixPath(row["patch"])
        if any(part in {"", ".", ".."} for part in rel.parts):
            fail(f"unsafe patch path: {row['patch']}")
        match = PATCH_NAME.fullmatch(rel.name)
        if not match or row["patch"] in seen:
            fail(f"patch filename/order malformed: {row['patch']}")
        seen.add(row["patch"])
        patch = regular_under(pathlib.Path(*rel.relative_to(CR8_PATCH_ROOT).parts), patch_root, f"patch {row['patch']}")
        data = patch.read_bytes()
        if b"\0" in data or b"GIT binary patch" in data:
            fail(f"binary patch is not allowed: {row['patch']}")
        if any(marker in data for marker in (b"/Users/", b"/home/", b"vendor/extra", b"ADB_VENDOR_KEYS", b"adbkey")):
            fail(f"private input marker in patch: {row['patch']}")
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            fail(f"patch SHA-256 mismatch: {row['patch']}")
        by_project.setdefault(path, []).append((int(match.group(1)), row, patch))
    if CR8_ADB_PATH in by_project:
        fail(f"patches are not allowed for {CR8_ADB_PATH}")
    if len(by_project) != CR8_PATCHED_PROJECTS or (set(CR8_TAGGED) | {"vendor/samsung"}) & set(by_project):
        fail(f"expected {CR8_PATCHED_PROJECTS} patched projects, none of them a tagged fork or vendor/samsung")
    for path, entries in by_project.items():
        if [number for number, _, _ in entries] != list(range(1, len(entries) + 1)):
            fail(f"patch order has a gap: {path}")
        if len({row["expected_tree"] for _, row, _ in entries}) != 1:
            fail(f"expected_tree differs within project: {path}")
    return {"manifest": manifest, "rows": rows, "by_project": by_project, "tagged": set(CR8_TAGGED)}


def read_cr8_vendor_listing(root: pathlib.Path) -> list[dict[str, str]]:
    path = root / CR8_VENDOR_LISTING
    if not path.is_file() or path.is_symlink():
        fail(f"vendor listing must be a regular file: {path}")
    try:
        with path.open(newline="", encoding="utf-8") as stream:
            reader = csv.DictReader(stream, delimiter="\t")
            if reader.fieldnames != CR8_VENDOR_HEADER:
                fail("vendor listing header mismatch")
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        fail(f"cannot read vendor listing {path}: {exc}")
    if len(rows) != CR8_VENDOR_FILES or len({row["path"] for row in rows}) != CR8_VENDOR_FILES:
        fail(f"vendor listing must hold {CR8_VENDOR_FILES} unique paths")
    private = 0
    for row in rows:
        if any(value is None for value in row.values()):
            fail("vendor listing row mismatch")
        safe_project_path(row["path"], f"vendor listing path {row['path']}")
        if row["mode"] not in {"100644", "100755"} or not row["size"].isdigit() or not SHA256.fullmatch(row["sha256"]):
            fail(f"vendor listing row malformed: {row['path']}")
        if row["origin"] not in {"base-or-patch", "private-input"}:
            fail(f"vendor listing origin malformed: {row['path']}")
        private += row["origin"] == "private-input"
    if private != CR8_VENDOR_PRIVATE_FILES:
        fail(f"vendor listing must name {CR8_VENDOR_PRIVATE_FILES} private input files, found {private}")
    return rows


def file_sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_cr8_private_input(listing: list[dict[str, str]], private_dir: pathlib.Path) -> None:
    """Every named private input file is present at its destination-relative path with the recorded size and SHA-256."""
    if private_dir.is_symlink() or not private_dir.is_dir():
        fail(f"PRIVATE_INPUT_DIR must be an existing directory, not a symlink: {private_dir}")
    for row in listing:
        if row["origin"] != "private-input":
            continue
        current = private_dir
        for part in pathlib.PurePosixPath(row["path"]).parts:
            current /= part
            if current.is_symlink():
                fail(f"private input component is a symlink: {row['path']}")
        if not current.is_file():
            fail(f"private input file missing: {row['path']}")
        if current.stat().st_size != int(row["size"]) or file_sha256(current) != row["sha256"]:
            fail(f"private input size or SHA-256 mismatch: {row['path']}")
    print(f"Verified {CR8_VENDOR_PRIVATE_FILES} named private input files by size and SHA-256.")


def verify_cr8_vendor(workspace: pathlib.Path, listing: list[dict[str, str]], private_dir: pathlib.Path | None) -> None:
    """Compare the assembled vendor/samsung/gteslte work tree with the recorded tree (scratch index, no checkout change)."""
    vendor = workspace / "vendor/samsung/gteslte"
    current = workspace
    for part in ("vendor", "samsung", "gteslte"):
        current /= part
        if current.is_symlink():
            fail("vendor/samsung/gteslte has a symlink component")
    if not vendor.is_dir():
        fail("vendor/samsung/gteslte is missing")
    if private_dir is not None:
        resolved = private_dir.resolve()
        if resolved == workspace.resolve() or workspace.resolve() in resolved.parents:
            fail("PRIVATE_INPUT_DIR must be outside the workspace")
        verify_cr8_private_input(listing, private_dir)
    pin = CR8_VENDOR_PINS["vendor/samsung/gteslte"][1]
    if run(["git", "rev-parse", "HEAD"], cwd=vendor, capture=True).strip() != pin:
        fail("vendor/samsung/gteslte HEAD is not the pinned base")
    if run(["git", "rev-parse", "HEAD^{tree}"], cwd=vendor, capture=True).strip() != CR8_VENDOR_BASE_TREE:
        fail("vendor/samsung/gteslte base tree mismatch")
    for row in listing:
        path = vendor / row["path"]
        current = vendor
        for part in pathlib.PurePosixPath(row["path"]).parts:
            current /= part
            if current.is_symlink():
                fail(f"assembled path has a symlink component: {row['path']}")
        if not path.is_file():
            fail(f"assembled file missing: {row['path']}")
        executable = bool(path.stat().st_mode & stat.S_IXUSR)
        if executable != (row["mode"] == "100755") or path.stat().st_size != int(row["size"]) or file_sha256(path) != row["sha256"]:
            fail(f"assembled file differs from the listing: {row['path']}")
    with tempfile.TemporaryDirectory(prefix="android-revival-verify-") as scratch:
        env = os.environ.copy()
        env["GIT_OPTIONAL_LOCKS"] = "0"
        env["GIT_INDEX_FILE"] = str(pathlib.Path(scratch) / "index")
        run(["git", "add", "-A", "-f", "--", "."], cwd=vendor, env=env)
        tree = run(["git", "write-tree"], cwd=vendor, env=env, capture=True).strip()
    if tree != CR8_VENDOR_TREE:
        fail(f"assembled vendor tree {tree} is not {CR8_VENDOR_TREE}")
    print(f"Verified vendor/samsung/gteslte: {CR8_VENDOR_FILES} files equal the listing and tree {CR8_VENDOR_TREE}.")


def nested_project_pairs(projects: dict[str, Project]) -> list[tuple[str, str]]:
    """(parent, child) manifest paths where child sits inside parent with no project in between."""
    paths = set(projects)
    pairs = []
    for child in sorted(paths):
        parts = pathlib.PurePosixPath(child).parts
        for end in range(len(parts) - 1, 0, -1):
            parent = "/".join(parts[:end])
            if parent in paths:
                pairs.append((parent, child))
                break
    return pairs


def verify_cr8_checkout(workspace: pathlib.Path, data: dict[str, object], apply: bool) -> None:
    # Same flow as verify_taimen_checkout, kept separate so the taimen mode stays unchanged.
    manifest = data["manifest"]
    assert isinstance(manifest, Manifest)
    records = repo_records(workspace, clean=True, nested=nested_project_pairs(manifest.projects))
    check_checkout_records(records, manifest.projects, manifest.remotes)
    adb_tree = run(["git", "rev-parse", "--verify", "HEAD^{tree}"], cwd=workspace / CR8_ADB_PATH, capture=True).strip()
    if adb_tree != CR8_ADB_TREE:
        fail(f"ADB tree mismatch: {CR8_ADB_PATH} is {adb_tree}, expected {CR8_ADB_TREE}")
    for path, (fork_url, fork_sha) in CR8_TAGGED.items():
        if norm_https(fork_url, path) != expected_url(manifest.remotes[manifest.projects[path].remote], manifest.projects[path].name, path):
            fail(f"fork project URL mismatch: {path}")
        if records[path][0] != fork_sha:
            fail(f"fork project HEAD is not the pinned SHA: {path}")
        refs = {}
        for line in run(["git", "ls-remote", fork_url, CR8_TAG, CR8_TAG + "^{}"], capture=True).splitlines():
            fields = line.split("\t", 1)
            if len(fields) == 2:
                refs[fields[1]] = fields[0]
        if refs.get(CR8_TAG + "^{}") != fork_sha or not SHA.fullmatch(refs.get(CR8_TAG, "")) or refs[CR8_TAG] == fork_sha:
            fail(f"build tag {CR8_TAG} does not peel to the pinned SHA: {path}")
    by_project = data["by_project"]
    assert isinstance(by_project, dict)
    for path, entries in by_project.items():
        project = workspace / path
        current = workspace
        for part in pathlib.PurePosixPath(path).parts:
            if current.is_symlink():
                fail(f"project ancestor is a symlink: {path}")
            current /= part
        if current.is_symlink() or not current.is_dir():
            fail(f"missing or symlinked project: {path}")
        if run(["git", "rev-parse", "HEAD"], cwd=project, capture=True).strip() != manifest.projects[path].revision:
            fail(f"base changed before apply: {path}")
        run(["git", "diff", "--quiet"], cwd=project)
        run(["git", "diff", "--cached", "--quiet"], cwd=project)
        with tempfile.TemporaryDirectory(prefix="android-revival-verify-") as scratch:
            index = pathlib.Path(scratch) / "index"
            objects = pathlib.Path(run(["git", "rev-parse", "--git-path", "objects"], cwd=project, capture=True).strip())
            if not objects.is_absolute():
                objects = project / objects
            objects = objects.resolve()
            if not objects.is_dir():
                fail(f"project object directory missing: {path}")
            temp_objects = pathlib.Path(scratch) / "objects"
            temp_objects.mkdir()
            env = os.environ.copy()
            env["GIT_OPTIONAL_LOCKS"] = "0"
            env["GIT_INDEX_FILE"] = str(index)
            env["GIT_OBJECT_DIRECTORY"] = str(temp_objects)
            env["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = str(objects)
            run(["git", "read-tree", "HEAD"], cwd=project, env=env)
            for _, _, patch in entries:
                run(["git", "apply", "--cached", "--check", str(patch)], cwd=project, env=env)
                run(["git", "apply", "--cached", str(patch)], cwd=project, env=env)
            tree = run(["git", "write-tree"], cwd=project, env=env, capture=True).strip()
            if tree != entries[0][1]["expected_tree"]:
                fail(f"temporary applied tree mismatch: {path}")
    if not apply:
        print(f"Preflight passed for all {CR8_PATCHES} patch rows; no checkout files were modified.")
        return
    for path, entries in by_project.items():
        project = workspace / path
        for _, _, patch in entries:
            run(["git", "apply", "--index", str(patch)], cwd=project)
        tree = run(["git", "write-tree"], cwd=project, capture=True).strip()
        if tree != entries[0][1]["expected_tree"]:
            fail(f"applied tree mismatch: {path}")
        run(["git", "diff", "--quiet"], cwd=project)
    print(f"Preflight and application passed for all {CR8_PATCHES} patches; the pinned forks stayed at their SHAs, each the peeled {CR8_TAG}.")


def run(cmd: list[str], cwd: pathlib.Path | None = None, env: dict[str, str] | None = None, capture: bool = False) -> str:
    try:
        result = subprocess.run(cmd, cwd=cwd, env=env, check=True, text=True,
                                stdout=subprocess.PIPE if capture else None)
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", None) or str(exc)
        fail(f"command failed: {' '.join(cmd)} ({detail})")
    return result.stdout if capture else ""


def repo_records(workspace: pathlib.Path, clean: bool, nested: list[tuple[str, str]] | None = None) -> dict[str, tuple[str, str, str]]:
    # nested: manifest (parent, child) pairs; the parent may show exactly "?? <child-relative>/" untracked and nothing else.
    clean_checks = r'''
git diff --quiet
git diff --cached --quiet
if ! status="$(git status --porcelain=v1 -uall)"; then
  printf 'git status failed for %s\n' "$REPO_PATH" >&2
  exit 1
fi
test -z "$status"
''' if clean and nested is None else ""
    if clean and nested is not None:
        clean_checks = r'''
git diff --quiet
git diff --cached --quiet
if ! status="$(git status --porcelain=v1 -uall)"; then
  printf 'git status failed for %s\n' "$REPO_PATH" >&2
  exit 1
fi
allowed="$(printf '%s\n' "$CR8_NESTED" | awk -F'|' -v p="$REPO_PATH" '$1 == p { print "?? " $2 }')"
if test -n "$allowed" && test -n "$status"; then
  status="$(printf '%s\n' "$status" | grep -vxF -e "$allowed" || true)"
fi
test -z "$status"
'''
    probe = f'''set -eu
 test "$(git rev-parse --is-inside-work-tree)" = true
 fetch="$(git remote get-url --all "$REPO_REMOTE")"
 test "$(printf '%s\n' "$fetch" | wc -l | tr -d ' ')" = 1
 push="$(git remote get-url --push --all "$REPO_REMOTE")"
 test "$(printf '%s\n' "$push" | wc -l | tr -d ' ')" = 1
{clean_checks}
 printf '%s\t%s\t%s\t%s\n' "$REPO_PATH" "$(git rev-parse --verify HEAD)" "$fetch" "$push"
'''
    env = os.environ.copy()
    env["GIT_OPTIONAL_LOCKS"] = "0"
    if nested is not None:
        env["CR8_NESTED"] = "\n".join(f"{parent}|{child[len(parent) + 1:]}/" for parent, child in nested)
    output = run(["repo", "forall", "-e", "-c", probe], cwd=workspace, env=env, capture=True)
    records: dict[str, tuple[str, str, str]] = {}
    for lineno, line in enumerate(output.splitlines(), 1):
        fields = line.split("\t")
        if len(fields) != 4:
            fail(f"repo forall record {lineno}: expected path, HEAD, fetch, push")
        path, head, fetch, push = fields
        if path in records:
            fail(f"duplicate checkout project: {path}")
        if not SHA.fullmatch(head):
            fail(f"checkout HEAD is not a full SHA: {path}")
        records[path] = (head, fetch, push)
    return records


def check_checkout_records(records: dict[str, tuple[str, str, str]], projects: dict[str, Project], remotes: dict[str, str]) -> None:
    if set(records) != set(projects):
        fail(f"manifest/project coverage mismatch: missing={sorted(set(projects)-set(records))}, unexpected={sorted(set(records)-set(projects))}")
    for path, project in projects.items():
        head, fetch, push = records[path]
        expected = expected_url(remotes[project.remote], project.name, f"checkout project {path}")
        if head != project.revision:
            fail(f"base HEAD mismatch: {path}")
        if norm_https(fetch, f"fetch remote {path}") != expected or norm_https(push, f"push remote {path}") != expected:
            fail(f"fetch/push URL mismatch: {path}")


def verify_taimen_checkout(workspace: pathlib.Path, data: dict[str, object], apply: bool) -> None:
    manifest = data["manifest"]
    assert isinstance(manifest, Manifest)
    records = repo_records(workspace, clean=True)
    check_checkout_records(records, manifest.projects, manifest.remotes)
    for path, (fork_url, fork_sha) in TAIMEN_TAGGED.items():
        if norm_https(fork_url, path) != expected_url(manifest.remotes[manifest.projects[path].remote], manifest.projects[path].name, path):
            fail(f"fork project URL mismatch: {path}")
        if records[path][0] != fork_sha:
            fail(f"fork project HEAD is not the pinned SHA: {path}")
        refs = {}
        for line in run(["git", "ls-remote", fork_url, TAIMEN_TAG, TAIMEN_TAG + "^{}"], capture=True).splitlines():
            fields = line.split("\t", 1)
            if len(fields) == 2:
                refs[fields[1]] = fields[0]
        if refs.get(TAIMEN_TAG + "^{}") != fork_sha or TAIMEN_TAG not in refs:
            fail(f"build tag {TAIMEN_TAG} does not peel to the pinned SHA: {path}")
    by_project = data["by_project"]
    assert isinstance(by_project, dict)
    for path, entries in by_project.items():
        project = workspace / path
        current = workspace
        for part in pathlib.PurePosixPath(path).parts:
            if current.is_symlink():
                fail(f"project ancestor is a symlink: {path}")
            current /= part
        if current.is_symlink() or not current.is_dir():
            fail(f"missing or symlinked project: {path}")
        if run(["git", "rev-parse", "HEAD"], cwd=project, capture=True).strip() != manifest.projects[path].revision:
            fail(f"base changed before apply: {path}")
        run(["git", "diff", "--quiet"], cwd=project)
        run(["git", "diff", "--cached", "--quiet"], cwd=project)
        with tempfile.TemporaryDirectory(prefix="android-revival-verify-") as scratch:
            index = pathlib.Path(scratch) / "index"
            objects = pathlib.Path(run(["git", "rev-parse", "--git-path", "objects"], cwd=project, capture=True).strip())
            if not objects.is_absolute():
                objects = project / objects
            objects = objects.resolve()
            if not objects.is_dir():
                fail(f"project object directory missing: {path}")
            temp_objects = pathlib.Path(scratch) / "objects"
            temp_objects.mkdir()
            env = os.environ.copy()
            env["GIT_OPTIONAL_LOCKS"] = "0"
            env["GIT_INDEX_FILE"] = str(index)
            env["GIT_OBJECT_DIRECTORY"] = str(temp_objects)
            env["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = str(objects)
            run(["git", "read-tree", "HEAD"], cwd=project, env=env)
            for _, _, patch in entries:
                run(["git", "apply", "--cached", "--check", str(patch)], cwd=project, env=env)
                run(["git", "apply", "--cached", str(patch)], cwd=project, env=env)
            tree = run(["git", "write-tree"], cwd=project, env=env, capture=True).strip()
            expected = entries[0][1]["expected_tree"]
            if tree != expected:
                fail(f"temporary applied tree mismatch: {path}")
    if not apply:
        print(f"Preflight passed for all {TAIMEN_PATCHES} patches; no checkout files were modified.")
        return
    for path, entries in by_project.items():
        project = workspace / path
        for _, _, patch in entries:
            run(["git", "apply", "--index", str(patch)], cwd=project)
        tree = run(["git", "write-tree"], cwd=project, capture=True).strip()
        if tree != entries[0][1]["expected_tree"]:
            fail(f"applied tree mismatch: {path}")
        run(["git", "diff", "--quiet"], cwd=project)
    print(f"Preflight and application passed for all {TAIMEN_PATCHES} patches; the pinned forks stayed at their SHAs, each the peeled {TAIMEN_TAG}.")


def verify_gteslte_checkout(workspace: pathlib.Path, data: dict[str, object]) -> None:
    projects = data["projects"]
    assert isinstance(projects, dict)
    platform = data["platform"]
    assert isinstance(platform, Manifest)
    overlay = data["overlay"]
    assert isinstance(overlay, Manifest)
    remotes = dict(platform.remotes)
    remotes.update(overlay.remotes)
    records = repo_records(workspace, clean=False)
    check_checkout_records(records, projects, remotes)
    link = workspace / "kernel/samsung/universal3475"
    if not link.is_symlink() or os.readlink(link) != "exynos3475":
        fail("overlay linkfile missing or incorrect: kernel/samsung/universal3475 -> exynos3475")
    print(f"Verified {len(records)}/{len(projects)} project HEADs and the kernel linkfile; no checkout files were modified.")


def _guard_mapped_product_target(root: pathlib.Path, target: pathlib.PurePosixPath) -> None:
    current = root
    parts = target.parts
    for part in parts[:-1]:
        current /= part
        try:
            info = os.lstat(current)
        except FileNotFoundError:
            return
        except OSError:
            fail(f"unable to inspect mapped product destination: {target}")
        if stat.S_ISLNK(info.st_mode):
            fail(f"symlink directory masks mapped product destination: {target}")
        if not stat.S_ISDIR(info.st_mode):
            fail(f"mapped product destination ancestor is not a directory: {target}")
    current /= parts[-1]
    try:
        os.lstat(current)
    except FileNotFoundError:
        return
    except OSError:
        fail(f"unable to inspect mapped product destination: {target}")
    fail(f"mapped product image target contains adb key: {target}")


def verify_taimen_output(product_out: pathlib.Path) -> None:
    if product_out.is_symlink() or not product_out.is_dir():
        fail(f"product output is missing, symlinked, or not a directory: {product_out}")
    targets: set[pathlib.PurePosixPath] = set(TAIMEN_OUTPUT_LINKS.values())
    for target in targets:
        _guard_mapped_product_target(product_out, target)

    pending: list[tuple[pathlib.Path, pathlib.PurePosixPath]] = [(product_out, pathlib.PurePosixPath())]
    while pending:
        directory, relative = pending.pop()
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    child = relative / entry.name
                    if ADB_KEY_NAME.fullmatch(entry.name):
                        try:
                            is_link = entry.is_symlink()
                        except OSError:
                            fail(f"unable to inspect adb key link in product output: {child}")
                        if child not in TAIMEN_OUTPUT_LINKS:
                            if is_link:
                                fail(f"unexpected adb key link in product output: {child}")
                            fail(f"unexpected adb key entry in product output: {child}")
                        try:
                            if not is_link or os.readlink(entry.path) != "/product/etc/security/adb_keys":
                                fail(f"unexpected adb key link in product output: {child}")
                        except OSError:
                            fail(f"unable to inspect adb key link in product output: {child}")
                        continue
                    try:
                        if entry.is_symlink():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            pending.append((pathlib.Path(entry.path), child))
                    except OSError:
                        fail(f"unable to walk product output at: {child}")
        except OSError:
            fail(f"unable to walk product output at: {relative or '.'}")
    print("Verified taimen output key names and allowed image links; no installable/device claim.")


def input_root(args: argparse.Namespace) -> pathlib.Path:
    return pathlib.Path(args.root).resolve() if args.root else ROOT


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    output = sub.add_parser("output")
    output.add_argument("device", choices=("taimen",))
    output.add_argument("--product-out", required=True, help="existing PRODUCT_OUT directory")
    for command in ("inputs", "checkout", "vendor"):
        p = sub.add_parser(command)
        p.add_argument("device", choices=(("gteslte-crdroid8",) if command == "vendor" else ("gteslte", "taimen", CR8_DEVICE)))
        p.add_argument("--root", help="candidate repository root (default: script parent)")
        if command != "vendor":
            p.add_argument("--manifest-dir", help="Tab E manifest directory (default: root/manifests/lineage-17.1)")
        if command in ("inputs", "vendor"):
            p.add_argument("--private-input-dir",
                           help=f"{CR8_DEVICE} only: directory with the named private input files (default: $PRIVATE_INPUT_DIR; required by vendor)")
        if command in ("checkout", "vendor"):
            p.add_argument("--workspace", required=True, help="existing materialized repo workspace")
        if command == "checkout":
            p.add_argument("--apply", action="store_true", help="apply the taimen or gteslte-crdroid8 patch series after isolated preflight")
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        if args.command == "output":
            verify_taimen_output(pathlib.Path(args.product_out))
            return 0
        root = input_root(args)
        if getattr(args, "manifest_dir", None) and args.device in ("taimen", CR8_DEVICE):
            fail("--manifest-dir is supported only for gteslte")
        private_arg = getattr(args, "private_input_dir", None) or (os.environ.get("PRIVATE_INPUT_DIR") if args.device == CR8_DEVICE else None)
        private_dir = pathlib.Path(private_arg) if private_arg else None
        if getattr(args, "private_input_dir", None) and args.device != CR8_DEVICE:
            fail(f"--private-input-dir is supported only for {CR8_DEVICE}")
        if args.command == "inputs":
            if args.device == CR8_DEVICE:
                cr8 = cr8_inputs(root)
                listing = read_cr8_vendor_listing(root)
                print(f"Validated {CR8_DEVICE} manifest ({CR8_PROJECTS:,} projects), {CR8_PATCHES} patches with SHA-256/source/expected-tree fields, and the {CR8_VENDOR_FILES}-file vendor listing; no checkout tree was inspected.")
                pairs = nested_project_pairs(cr8["manifest"].projects)
                print(f"Informational: {len(pairs)} nested manifest project pairs (parent shows the child as untracked): " + ", ".join(f"{p} > {c}" for p, c in pairs))
                if private_dir is not None:
                    verify_cr8_private_input(listing, private_dir)
            elif args.device == "taimen":
                taimen_inputs(root)
                print("Validated taimen metadata, patch paths/order, and SHA-256/source/expected-tree fields; no checkout tree was inspected.")
            else:
                gteslte_inputs(root, pathlib.Path(args.manifest_dir).resolve() if args.manifest_dir else None)
                print("Validated Tab E platform/overlay manifests, 797 project paths, revisions, and linkfile metadata.")
            return 0
        workspace_arg = pathlib.Path(args.workspace)
        if workspace_arg.is_symlink():
            fail(f"workspace must not be a symlink: {workspace_arg}")
        workspace = workspace_arg.resolve()
        if not workspace.is_dir() or (workspace / ".repo").is_symlink() or not (workspace / ".repo").is_dir():
            fail(f"workspace must be an existing repo checkout with a regular .repo directory: {workspace}")
        if args.command == "vendor":
            if private_dir is None:
                fail("vendor requires --private-input-dir or PRIVATE_INPUT_DIR")
            cr8_inputs(root)
            verify_cr8_vendor(workspace, read_cr8_vendor_listing(root), private_dir)
        elif args.device == CR8_DEVICE:
            verify_cr8_checkout(workspace, cr8_inputs(root), args.apply)
        elif args.device == "taimen":
            verify_taimen_checkout(workspace, taimen_inputs(root), args.apply)
        else:
            if args.apply:
                fail("--apply is supported only for taimen")
            gteslte = gteslte_inputs(root, pathlib.Path(args.manifest_dir).resolve() if args.manifest_dir else None)
            verify_gteslte_checkout(workspace, gteslte)
        return 0
    except VerificationError as exc:
        print(f"verify.py: {exc}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as exc:
        print(f"verify.py: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
