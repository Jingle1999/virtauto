# WM-001 — Generic BIW Front Left Doorline v0.1.0

Independent synthetic reference world. No real plant, manufacturer, product model, original layout, measured values or operational permissions are represented. The six nodes are abstract process groups, not physical coordinates or an actual station count. All identifiers and numeric values are invented for this demonstrator.

`model.json` defines entities, directed material flow and planned domain bindings. `snapshots.json` defines independent hypothetical snapshots, not a time series. Buffer stock is measured in complete component sets, not individual parts; capacity is a synthetic limit. Restart notice is an independent assumed minimum, never inferred from stock or an ETA. Inspection summary is illustrative only and cannot replace CDD scope/version evidence. The auxiliary state is not a command. Missing evidence is null/UNKNOWN; all non-null evidence is ASSUMED. No measured outcomes or authorization.

`python -m virtauto_mvp.wm_001 > docs/wm_001/reference.json` validates and generates the browser artifact. Hashes identify content, not signatures. Existing domain evaluators remain unchanged; bindings are planned, not executable. Next: explicit adapters with common snapshot identity, scope-specific evidence, and regression tests; then supply evaluation and cross-domain simulation. No automatic execution or GEORGE integration.
