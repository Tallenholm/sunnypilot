# Elantra model-library expansion

Scope agreed 2026-12-13: retain SunnyPilot vehicle integration and interface. Expand native model availability and evaluate Jetlink solely as an inference backend. No Galaxy dashboard, phone integration, remote-control interface, or unrelated vehicle-control changes.

## Catalog audit (2026-12-13)

| Source | Entries | Selector / ABI | Git blob SHA |
| --- | ---: | --- | --- |
| SunnyPilot driving_models_v20.json | 77 | selector 17 | 2f196e90f702b7d802cdb886d87882a65387a15f |
| SunnyPilot driving_models_v25.json | 81 | selector 21 | a63f8ffcd92306ecd1ae540768e1512ab3908045 |
| StarPilot catalog-v26.json | 103 | tinygrad_single_v1_arena | b982598363bb0fdcaa2ed00b2bfa2dd8c8174f33 |

SunnyPilot source: https://github.com/sunnypilot/sunnypilot-models/tree/gh-pages/docs
StarPilot source: https://github.com/StarPilotHQ/StarPilot/blob/3a144892408f48222ade82d74c083ebe53137439/openpilot/starpilot/models/catalog-v26.json

61 StarPilot entries declare a top-level artifact SHA-256; none of those hashes matches a whole artifact or chunk SHA-256 in either SunnyPilot catalog. The other 42 entries lack this top-level field. This does not establish whether underlying trained weights are equivalent. 18 entries explicitly require external GPU, one explicitly does not, and 84 omit the flag; absence is not compatibility evidence.

New SunnyPilot catalog names: Cheddar, Sharp Cheddar, Crumbly Cheddar, Smoked Cheddar. Current and refreshed catalog example LAv2 shares a source ref but has different compiled artifact hashes.

## Development boundaries

- Keep the original branch and known working model available.
- Inventory first; distinguish model lineage, artifact ABI, runtime dependencies, and hardware eligibility.
- Research source artifacts and licensing rather than relabeling compiled binaries or bypassing selector compatibility.
- Assess Jetlink through recorded-data replay and bench-only evaluation; no remote interface or Android support in scope.
- Treat catalog entries as unvalidated until compatibility and timing are demonstrated. Require independent regression and failure-mode review before any vehicle deployment.
- Do not change Panda/opendbc safety policies, driver monitoring, brake/steering disengagement behavior, or existing car-specific controls.

Existing offline inventory tool: tools/elantra_model_catalog_audit.py.

Jetlink reference (SunnyPilot-based): https://github.com/ryanafdahl/Clarity-Pilot
Reference repository includes replay/bench tools and a documented connection failure. Its tests and drive reports do not establish compatibility with this Elantra branch.

Status: catalog metadata audit only. No model loading, switching, Jetlink runtime integration, or device validation performed.
