#!/usr/bin/env python3
"""Fail-closed offline and checkout verification for the Android Revival recipes.

This tool validates only recorded metadata and an already-materialized checkout.  It
never runs repo sync or a build.  ``checkout taimen --apply`` is the sole mode that
writes an existing checkout, and it applies only the reviewed text patch series after
an isolated-index preflight of the complete set.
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
TAIMEN_ROUND = "taimen-r12"  # series and patches: unchanged since r12
TAIMEN_MANIFEST_ROUND = "taimen-r13"
TAIMEN_PATCHES = 21
TAIMEN_PATCHED_PROJECTS = 18
TAIMEN_TAG = "refs/tags/lineage-23.2-taimen-r13"
# The three satay78 forks: pinned by full commit SHA (manifest revision); the build tag is upstream= only.
TAIMEN_TAGGED = {
    "device/google/taimen": ("https://github.com/satay78/android_device_google_taimen", "d739f5cbf09845be3b754f4625077cd058943ce4"),
    "device/google/wahoo": ("https://github.com/satay78/android_device_google_wahoo", "53189b21e5f4956ac7832e734cb0a6c82ccc63b0"),
    "kernel/google/wahoo": ("https://github.com/satay78/android_kernel_google_wahoo", "8eab3ae101e523b54b8558092ef17f32a4a331d9"),
}
# Marlin trees shared with taimen: pinned public satay78 commits, no tag.
TAIMEN_MARLIN_PINS = {
    "device/google/marlin": ("satay78/android_device_google_marlin", "76566228e1a21d20a868941c26c6aafdbea2dd33"),
    "kernel/google/marlin": ("satay78/android_kernel_google_marlin", "9d2dbf76635ba8fa44e8838b700da08887251bdd"),
}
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


def remote_value(raw: str, label: str) -> str:
    """Validate one of the fetch roots used by the reviewed manifests."""
    if raw not in {"https://github.com", "https://android.googlesource.com", "..", "ssh://git@github.com"}:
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


def parse_manifest(path: pathlib.Path, inherited: Manifest | None = None) -> Manifest:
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
        remotes[name] = remote_value(fetch or "", f"manifest remote {name}")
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
    manifest_path = root / f"manifests/lineage-23.2/{TAIMEN_MANIFEST_ROUND}-pinned.xml"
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


def run(cmd: list[str], cwd: pathlib.Path | None = None, env: dict[str, str] | None = None, capture: bool = False) -> str:
    try:
        result = subprocess.run(cmd, cwd=cwd, env=env, check=True, text=True,
                                stdout=subprocess.PIPE if capture else None)
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", None) or str(exc)
        fail(f"command failed: {' '.join(cmd)} ({detail})")
    return result.stdout if capture else ""


def repo_records(workspace: pathlib.Path, clean: bool) -> dict[str, tuple[str, str, str]]:
    clean_checks = r'''
git diff --quiet
git diff --cached --quiet
if ! status="$(git status --porcelain=v1 -uall)"; then
  printf 'git status failed for %s\n' "$REPO_PATH" >&2
  exit 1
fi
test -z "$status"
''' if clean else ""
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
    for command in ("inputs", "checkout"):
        p = sub.add_parser(command)
        p.add_argument("device", choices=("gteslte", "taimen"))
        p.add_argument("--root", help="candidate repository root (default: script parent)")
        p.add_argument("--manifest-dir", help="Tab E manifest directory (default: root/manifests/lineage-17.1)")
        if command == "checkout":
            p.add_argument("--workspace", required=True, help="existing materialized repo workspace")
            p.add_argument("--apply", action="store_true", help="apply the taimen patch series after isolated preflight")
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        if args.command == "output":
            verify_taimen_output(pathlib.Path(args.product_out))
            return 0
        root = input_root(args)
        if args.manifest_dir and args.device == "taimen":
            fail("--manifest-dir is supported only for gteslte")
        if args.command == "inputs":
            if args.device == "taimen":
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
        if args.device == "taimen":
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
