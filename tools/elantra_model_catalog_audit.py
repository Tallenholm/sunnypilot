#!/usr/bin/env python3
"""Read-only model catalog inventory for the Elantra port.

Run on a development computer with local catalog JSON files:
  python tools/elantra_model_catalog_audit.py current.json refresh.json star.json

This does not download, deserialize, compile, select, or run model artifacts.
Catalog membership is not proof of compatibility. No vehicle code is imported.
"""
import argparse
import json
from pathlib import Path


def load(path):
  with Path(path).open(encoding="utf-8") as stream:
    data = json.load(stream)
  if not isinstance(data, dict):
    raise ValueError("catalog must be a JSON object")
  return data


def sunny_rows(data):
  bundles = data["bundles"]
  return [{"index": b["index"], "name": b["display_name"],
           "selector_version": int(b["minimum_selector_version"]),
           "ref": b.get("ref"), "runner": b.get("runner"),
           "generation": b.get("generation"),
           "artifact_count": len(b.get("models", []))}
          for b in bundles]


def star_rows(data):
  return [{"id": m["id"], "name": m["name"],
           "version": m["version"], "model_size": m.get("model_size"),
           "external_gpu": m.get("uses_external_gpu"),
           "artifact_format": m.get("artifact_format", data.get("artifact_abi")),
           "artifact_sha256": m.get("artifact_sha256"),
           "artifact_size": m.get("artifact_size"),
           "status": "unvalidated_for_sunnypilot"}
          for m in data["models"]]


def report(current, refresh, star):
  old = sunny_rows(current)
  new = sunny_rows(refresh)
  candidates = star_rows(star)
  old_refs = {r["ref"] for r in old if r["ref"]}
  new_refs = {r["ref"] for r in new if r["ref"]}
  return {
    "current_sunny": {"count": len(old), "selector_versions": sorted({r["selector_version"] for r in old}), "models": old},
    "refresh_sunny": {"count": len(new), "selector_versions": sorted({r["selector_version"] for r in new}), "models": new},
    "refresh_refs_not_in_current": sorted(new_refs - old_refs),
    "star": {"count": len(candidates), "artifact_abi": star.get("artifact_abi"),
             "models": candidates},
    "notes": ["Matching source refs are inventory evidence, not runtime compatibility.",
              "Absent GPU flags are unknown, not evidence of local execution.",
              "No catalog row is approved for activation by this tool."],
  }


def main():
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("current")
  parser.add_argument("refresh")
  parser.add_argument("star")
  args = parser.parse_args()
  print(json.dumps(report(load(args.current), load(args.refresh), load(args.star)), indent=2))


if __name__ == "__main__":
  main()
