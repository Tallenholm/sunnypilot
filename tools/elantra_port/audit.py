#!/usr/bin/env python3
"""Read-only Elantra candidate audit; never interfaces with vehicle hardware."""
import argparse
import json
import pathlib
import subprocess
import sys

BASELINE = "06687fdd42ffcc545efef2667ebe47a1b49614f4"
EXPECTED_OPENDBC = "a6351725bffcebc483765e977920314f57236ecc"
REVIEWED_PATHS = {
  ".github/workflows/elantra-offline-checks.yaml",
  "tools/elantra_port/audit.py",
  "tools/elantra_port/test_audit.py",
  "tools/elantra_port/README.md",
}


def git(root, *args):
  return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE)


def git_text(root, *args):
  return git(root, *args).decode("utf-8", errors="replace").strip()


def gitlinks(root, ref):
  result = {}
  for record in git(root, "ls-tree", "-r", "-z", ref).split(b"\0"):
    if not record:
      continue
    meta, path = record.split(b"\t", 1)
    mode, kind, sha = meta.decode("ascii").split()
    if mode == "160000" and kind == "commit":
      result[path.decode("utf-8", errors="surrogateescape")] = sha
  return result


def changed_paths(root, baseline, head):
  # Disable rename detection so both old and new paths are checked.
  return {
    p.decode("utf-8", errors="surrogateescape")
    for p in git(root, "diff", "--no-renames", "--name-only", "-z", baseline, head).split(b"\0")
    if p
  }


def audit(root, baseline=BASELINE, expected_opendbc=EXPECTED_OPENDBC):
  head = git_text(root, "rev-parse", "HEAD")
  base = git_text(root, "rev-parse", "--verify", baseline + "^{commit}")
  baseline_links = gitlinks(root, base)
  head_links = gitlinks(root, head)
  changes = changed_paths(root, base, head)
  unexpected = sorted(changes - REVIEWED_PATHS)
  errors = []
  if unexpected:
    errors.append("Changes outside the offline audit allowlist require review.")
  if baseline_links != head_links:
    errors.append("One or more submodule pins changed.")
  if head_links.get("opendbc_repo") != expected_opendbc:
    errors.append("OpenDBC pin does not match the preserved baseline.")
  dirty = bool(git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignore-submodules=none"))
  if dirty:
    errors.append("Working tree is not clean.")
  submodules = {}
  for path, pinned in sorted(head_links.items()):
    directory = root / path
    actual = None
    clean = None
    try:
      if directory.is_dir() and pathlib.Path(git_text(directory, "rev-parse", "--show-toplevel")).resolve() == directory.resolve():
        actual = git_text(directory, "rev-parse", "HEAD")
        clean = not bool(git(directory, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignore-submodules=none"))
    except (subprocess.CalledProcessError, OSError):
      pass
    submodules[path] = {"pinned": pinned, "checked_out": actual, "clean": clean}
    if actual != pinned or clean is not True:
      errors.append(f"Submodule missing, mismatched or dirty: {path}")
  return {
    "baseline": base,
    "head": head,
    "changed_paths": sorted(changes),
    "unexpected_paths": unexpected,
    "submodules": submodules,
    "working_tree_dirty": dirty,
    "audit_passed": not errors,
    "errors": errors,
    "road_use_approved": False,
  }


def main():
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("--repo", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[2])
  args = parser.parse_args()
  try:
    result = audit(args.repo.resolve())
  except (OSError, subprocess.CalledProcessError, UnicodeError, ValueError):
    print(json.dumps({"audit_passed": False, "road_use_approved": False,
                      "errors": ["Unable to audit repository; verify checkout and baseline history."]}, indent=2))
    return 2
  print(json.dumps(result, indent=2))
  return 0 if result["audit_passed"] else 1


if __name__ == "__main__":
  sys.exit(main())
