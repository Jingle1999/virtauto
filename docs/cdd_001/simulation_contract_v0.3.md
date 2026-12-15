# CDD-001 v0.3.1 — Conditional Decision Simulation

Offline, synthetic, independent branches from the repository S03 fixture only. This is a conditional future verdict calculation, not a physical, probabilistic or economic prediction. No authorization, execution, operational audit or corpus ingestion. The v0.2.1 evaluation contract remains unchanged.

Each branch copies S03, retains its physical state V2, history and historical evidence, assigns a distinct simulation scenario ID and advances the snapshot by one synthetic minute. This interval is an ordering convention, not a predicted inspection duration. New inspection evidence is explicitly hypothetical, assumed applicable to V2, and timestamped at the future snapshot. No carry-over, supersession, rework or observed outcome is inferred. Descriptive text is not evaluated.

Four fixed cases: SIM-01 wait/no evidence; SIM-02 inspect surface/PASS; SIM-03 inspect all/PASS; SIM-04 inspect all/surface FAIL, others PASS. Inputs must exactly match these case definitions; unknown cases or additional fields are rejected. The baseline must exactly match the repository S03 fixture. Each branch is evaluated independently using the existing evaluator, never a duplicated verdict rule. Expected verdicts are test assertions only.

Records contain baseline and future snapshot identities, baseline evaluation, explicit assumptions, hypothetical evidence IDs, conditional evaluation, and hashes of the simulation contract and module. Record IDs hash the entire record excluding the ID itself, using the evaluator canonical JSON digest. Hashes are integrity references, not signatures. Nested Decision Objects are synthetic classifications, not actual decisions; actual outcomes remain NOT_OBSERVED. Do not ingest into the operational corpus. No website or runtime changes.

Regenerate from repository root: `python -m virtauto_mvp.cdd_001_simulation` (prints JSON array to stdout; no writes).

## Integrity hardening v0.3.1

The conditional Decision Object is a simulation-derived envelope: its context carries mandatory machine-readable simulation provenance, including the case, baseline and hypothetical evidence IDs, and prohibits corpus ingestion. The trace hash is recomputed for that envelope; evaluator verdict and evaluator-generated IDs are preserved. The unchanged evaluator itself does not emit this annotation. Never consume a detached conditional object as an ordinary evaluation. Consumers must call `validate_simulation_record` on the complete record; it checks schema and reconstructs the entire record from pinned reference fixtures, rejecting any mismatch even if hashes were recomputed by a sender. Reference pins are canonical JSON SHA-256 values of S03 and the ordered case list; changes require a reviewed code update. This trusts the local code and repository, not a hostile runtime. No signature or authentication is provided.

SIM-F04: no corpus write path is provided; existing CorpusIngestor remains unchanged and can still accept detached objects. Global enforcement requires separate approval. Do not route these artifacts to it. SIM-F07 deferred: actual inspection duration, resource availability and feasibility are not modeled. Embedded schemas must remain identical to their upstream originals; additional restrictions are separate overlays.
