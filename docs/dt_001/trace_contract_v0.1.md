# DT-001 v0.1 — Unified Decision Trace Foundation

## Deutsch

### Scope und Abgrenzung

DT-001 ist eine separate, offline erzeugte **synthetische Trace-Hülle**, keine neue Entscheidungslogik, kein operativer Audit-Log und keine Berechtigung. Der bisherige operative `ops/contracts/decision_trace_record_v1.schema.json` bleibt unverändert: dessen Event-/Verdict-Semantik ist nicht gleich der synthetischen ALLOW/HOLD/BLOCK-Klassifikation. Keine neuen operativen Events, keine Änderungen an DecisionObject, CDD-001/002/003, ENERGY-001, SUPPLY-001, WM-001, GEORGE oder CorpusIngestor.

Die Referenz umfasst neun unabhängige bestehende Evaluationen (S01–S03 je Qualität, Energie, Teileversorgung) und die vier **bereits existierenden** CDD-001-Simulationsrecords. Keine neuen Simulationspfade. Der lokale Evaluator bzw. vorhandene Simulationsvalidator ist die alleinige Bewertungsautorität. DT-001 rekonstruiert und vergleicht publizierte Ergebnisse exakt; Abweichung führt zum Abbruch. Die bestehende Supply-Referenz wird vollständig gegen deren Generator validiert. Der bestehende ENERGY-001-UI-Datensatz muss ebenfalls übereinstimmen.

### Gemeinsames Format und Semantik

Jeder Record enthält:

- domänenspezifische Identität, Record-Typ, Szenario-ID und synthetischen Entscheidungszeitpunkt (kein Ausführungszeitpunkt);
- vollständige unveränderte Eingabe und vollständiges unverändertes Decision Object, mit nativer Trace-Hülle für Qualität; Energie/Versorgung haben keinen nativen Trace in ihren bisherigen Resultaten, deshalb null;
- `classification.value` als unverändertes selected_action und `classification.scope` als semantischer Kontext: Qualität = synthetische Gate-Klassifikation; Energie/Versorgung = Gate für vorgeschlagene Änderungen, nicht Betriebsfreigabe;
- bedingte Präferenz für Energie/Versorgung separat; keine Präferenz für Qualität (dort ist die Klassifikation das Ergebnis);
- explizite Pointer zu den unveränderten nativen Begründungen und entscheidungsrelevanten Eingaben inklusive fehlender Evidenz. Für Energie bleibt der vollständige Eingabekontext notwendig, da dessen native Evidence-Liste nicht alle Eingaben umfasst. Rationale kann bei READY im nativen Resultat leer sein; DT-001 erfindet keine Gründe;
- native IDs, separate DT-001-Trace-ID, Quellartefakte und SHA-256-Integritätsreferenzen; gemeinsame WM-Snapshot-ID bleibt null. Gleiche Szenarionummern oder Zeitstempel bilden keine domänenübergreifende Verknüpfung;
- operative Evidenzgültigkeit UNKNOWN, operative Bewertung NOT_EVALUATED; keine Autorisierung, keine physische Ausführung, kein Corpus-Ingest; tatsächliches Ergebnis NOT_OBSERVED. Das leere native ENERGY-001-Outcome bleibt unverändert.

### Simulation und Provenance

Simulationen haben zwingend `record_kind=CONDITIONAL_SYNTHETIC_SIMULATION`, vollständige native Simulationsquellreferenz, Fall, Hypothesen, hypothetische Evidenz-IDs, native Simulations-ID, Basis-/Zukunfts-Snapshot-ID und die DT-001-Trace-ID der S03-Basisevaluation. Der vollständige vorhandene Simulationsrecord wird vor Projektion mit dem bestehenden Validator geprüft, nicht ein abgetrenntes Decision Object. SIM-01 hat keine neuen Evidenz-IDs, bleibt aber eine hypothetische Simulation. Ein Simulationsrecord darf nicht als normale Evaluation dargestellt werden.

### Integrität und Rekonstruktion

`trace_record.schema.json` ist der neue deklarative Hüllenschema-Vertrag. `reference.json` ist ein generiertes Artefakt. Jede Source-Referenz enthält Repository-Pfad, JSON-Pointer (leerer String = Dokumentwurzel; null = reine Dateireferenz) und SHA-256 der **Dateibytes**. Input-/DecisionObject-Digests und DT-001-Trace-ID verwenden eine eigene kanonische JSON-Serialisierung: UTF-8, sortierte Schlüssel, keine Leerzeichen zwischen JSON-Tokens, ensure_ascii=false, keine NaN/Infinity. Trace-ID = `dt-` + SHA-256 des gesamten Records ohne trace_id. Native IDs und Digests bleiben erhalten; native und DT-001-Digestkonventionen können sich unterscheiden.

`validate_trace` prüft das Schema und rekonstruiert anschließend den gesamten Record aus den fest definierten lokalen Quellartefakten. `validate_reference` vergleicht die vollständige geordnete Sammlung einschließlich Typen und Vollständigkeit mit der Rekonstruktion. Neu berechnete Hashes eines manipulierten Records genügen nicht. Keine Annahme externer Pfade, keine Live-API; Von DT-001 geparste JSON-Eingaben und Ergebnisartefakte mit doppelten Schlüsseln oder nicht endlichen Zahlen werden abgelehnt. Vertrauen setzt einen vertrauenswürdigen, reviewed Repository-Stand und lokale Laufzeit voraus; keine Signaturen, kein aktiver Schutz gegen manipuliertes Repository/Interpreter. Hashes ändern sich bei Änderungen an referenzierten Dateibytes; die Referenz muss dann bewusst neu erzeugt und reviewed werden.

### Offene Grenzen

DT-001 ist kein global erzwungenes Ingestion-Gate. Bestehende CorpusIngestor-Funktionen können auf separatem Weg Daten annehmen; nicht an sie weiterleiten. Keine automatische Persistenz in operative Logs. EN-F01–F06 aus dem CDD-002-Review bleiben offen (u.a. Baseline-Differenz ohne realisierbare Einsparung, fehlende eigenständige ENERGY-001-Scope-Prüfung); DT-001 erhält die native Semantik, bindet die festen Energie-Fixtures an AUX-01 und Eingabemodellversion und liefert Integritätsreferenzen, ersetzt aber kein fachliches Hardening. Aus dem Vergleich entsteht keine zusätzliche Qualitäts-, Sicherheits- oder Produktionsfreigabe. Gemeinsame WM-Adapter, weitere Simulationen, Corpus-Isolation und GEORGE bleiben separate Sprints.

## English

DT-001 is a separate synthetic offline trace envelope, not operational audit, authority or a new decision engine. Existing operational trace schema, domain evaluators, DecisionObject, GEORGE, WM-001 and CorpusIngestor are unchanged. Nine existing evaluations and four existing conditional quality simulations are projected, with no new simulation paths. Published artifacts are compared with deterministic reconstruction; upstream supply and simulation validators remain authoritative.

Each record includes domain, kind, scenario, synthetic context time, complete original input and Decision Object, source identities, native quality trace where available, classification scope, conditional preference where applicable, rationale and evidence pointers, source references and digests. Native ALLOW/HOLD/BLOCK is preserved; quality gate and advisory change gate are not interchangeable. No synthetic classification grants execution permission. Native empty ENERGY outcome and absent native trace/snapshot remain unchanged. Actual outcomes are unobserved, operational evidence validity unknown, authority local. No corpus ingestion or operational audit. Scenario IDs are domain-local; common WM identity is null.

Simulation records retain their mandatory conditional kind, source simulation identity, case, assumptions, hypothetical evidence IDs, baseline/future native snapshot IDs and unified S03 parent trace ID. Even a WAIT branch with no new evidence remains hypothetical. Complete upstream records must pass the existing validator; detached Decision Objects are not consumed.

Source digests hash raw file bytes. DT-001 JSON digests use UTF-8 sorted keys, compact separators, ensure_ascii=false and finite JSON. The trace ID hashes the entire record excluding trace_id. Full schema validation plus deterministic reconstruction rejects unknown or modified records, including self-rehashed records and changed types. The complete reference is compared in order. JSON inputs and results parsed by DT-001 reject duplicate keys and nonfinite numbers. Trust is local reviewed repository/code, not authentication or a signature. Regeneration after source changes requires review. This is not a global ingestion guard; no runtime writing. CDD-002 review items remain open; the fixed ENERGY fixtures are scope-checked and provenance-bound here, without changing the existing evaluator. Shared WM adapters, further simulation, corpus separation and GEORGE integration remain future work.

## Regeneration / Validierung

From repository root:

```sh
python -m virtauto_mvp.dt_001 > docs/dt_001/reference.json
python -m unittest discover -s tests -p test_dt_001.py -v
```

The module uses jsonschema, already imported by the quality simulation but not declared in the main requirements.txt. If missing locally, install jsonschema before running DT-001 (no dependency-file change in this patch). Execution is offline and prints the reference to stdout only.
