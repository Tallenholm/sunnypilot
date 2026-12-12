# Elantra 2024–25 port: candidate hardening

Target vehicle: 2025 Hyundai Elantra Hybrid Limited, comma 3X. This candidate is
for offline engineering and review, not an approved road-use release.

## Baseline and rollback

- Original branch: elantra-2024-port
- Original revision: 06687fdd42ffcc545efef2667ebe47a1b49614f4
- Preserved OpenDBC: a6351725bffcebc483765e977920314f57236ecc
- Do not replace the working branch or flash a device from this candidate.
- The separate model-refresh candidate at 944a43bd409d4940bc7ab499da44cb84ee3fb49c
  points at OpenDBC 7091bcf8e20dad497a0e373e73dd824a734c44c1.
  Its previously reported safety and replay failures are unresolved until
  independently reproduced and investigated.

## Offline checks

From an initialized, clean checkout with the baseline in Git history:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/elantra_port -p 'test_*.py' -v
python3 tools/elantra_port/audit.py
```

The audit reports every tracked path differing from the baseline, top-level
submodule pins and checked-out revisions, and working-tree cleanliness.
An unexpected path, missing dependency, mismatched revision or dirty checkout
causes failure. It never accesses CAN, changes parameters, installs firmware,
downloads models or authorizes road use. The allowlist only applies to this
offline-tooling candidate, not to future functional revisions.

## Release gates for future functional work

| Area | Required evidence |
| --- | --- |
| Vehicle support | Verified 2024–25 ICE/hybrid identification, correct firmware and vehicle configuration |
| OpenDBC | Elantra-specific message compatibility without regressions for other Hyundai platforms; reproduce the LFAHDA_MFC failure |
| Safety | Full applicable Panda/OpenDBC tests; no unexplained failure, no relaxed enforcement |
| Replay | Baseline/candidate comparisons with every changed result reviewed; no unexplained regression |
| Driver monitoring and alerts | Preserve attention requirements, disengagement, brake override and factory safety systems |
| Models | Verify compatibility with comma 3X, latency, thermals and memory in offline/bench tests |
| Device and software | Reproducible release build, boot/restart/recovery tests and dependency integrity |
| Validation | Qualified review and controlled hardware validation before any deployment |

Do not treat a passing offline audit, successful compilation, or isolated replay
result as proof of vehicle safety. Keep new driving behavior, models, firmware,
CAN definitions and device installation out of this initial candidate.
