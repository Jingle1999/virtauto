# CDD-002 v0.1 — Energy-aware standby / Energieoptimierung im Stillstand

## Deutsch

**Status:** deklaratives, maschinenlesbares Erklärungsmodell für ENERGY-001 v0.2-p0. Synthetischer Demonstrator; weder Anlagensteuerung noch Echtzeitprognose. Keine Änderung des bestehenden Evaluators oder seiner Ergebnisse.

**Entscheidung:** Welcher der drei Betriebszustände (READY, ECO, DEEP_ECO) der lokalen Hilfsanlage AUX-01 wäre bei bestätigtem Produktionsstillstand unter den jeweiligen Annahmen bedingt energetisch vorzuziehen? READY ist der unveränderte Ausgangszustand. Es wird keine Ausführung freigegeben.

**Ziel:** bedingten Energiebedarf minimieren, ohne die bestehenden Zulässigkeitsgrenzen zu umgehen. Wiederanlauf, thermische Zulässigkeit und Zustandsfreigabe sind keine frei optimierbaren Präferenzen. Ein fehlender kritischer Nachweis ist nicht gleich einem bestätigten Verstoß.

### Kausale Struktur
- **Levers:** READY beibehalten, ECO oder DEEP_ECO zur Bewertung vorschlagen. Das sind hypothetische Kandidaten, keine Befehle; der existierende Evaluator bewertet immer alle drei Alternativen.
- **Externals:** Stillstandsbestätigung, Schweißaktivität, Ausgangszustand, Vorwarnzeit, thermische Zulässigkeit, Zustandsfreigabeevidenz, synthetische Zustandsparameter, rückblickender Betrachtungszeitraum, Strompreis.
- **Intermediates:** hypothetischer Kandidat, rechnerischer Energiebedarf, bedingte Zulässigkeit, Rangfolge, Beratungsgate; tatsächlicher Anlagenzustand und tatsächliches Kühl-/Wiederanlaufverhalten sind separate, unbeobachtete Größen.
- **Outcomes:** bedingte kWh und vermiedene reine Energiekosten gegenüber READY; tatsächlicher Verbrauch, Wiederanlaufverzögerung, Qualitätsauswirkungen und Nettonutzen bleiben unbekannt.

Die Graphkanten mit `documented` sind dokumentierte Abhängigkeiten der **Berechnung bzw. Governance**, keine empirisch bewiesene physikalische Kausalität. `assumed` kennzeichnet qualitative Hypothesen; `unresolved` offene Beziehungen bzw. fehlende Nachweise. Keine kausalen Koeffizienten, thermischen Grenzwerte oder Verfügbarkeits-/Qualitätsgarantien wurden ergänzt. Der vorhandene Standby-Evaluator hat kein eigenständiges Sicherheits-, Qualitäts- oder Durchsatzmodell; thermische Zulässigkeit und Zustandsfreigabe ersetzen solche Nachweise nicht.

### Single Source of Truth
`model.json` definiert Graph, Scope und Quellen. `scenarios.json` enthält nur Referenzen auf die bestehenden ENERGY-001-Fixtures und publizierten Ergebnisse, keine Kopien ihrer Werte oder Entscheidungen. JSON-Pointer an den Knoten beziehen sich auf das jeweilige Eingabe- bzw. Ergebnisdokument (bei /alternatives die gesamte Liste, nicht eine neue Wertetabelle). Der alleinige Evaluator bleibt `virtauto_mvp/energy_001.py`; dessen Datenvertrag ist `docs/energy_001/data_contract_v0.2.md`. Das ältere Peak-Mitigation-Demo und der allgemeine BIW-Energy-Admissibility-Contract sind nicht die Standby-Entscheidungslogik.

### Zeit und Governance
Der Analysehorizont ist ausschließlich bedingt rückblickend; er ist keine Laufzeitgarantie oder Prognose. Auch eine angenommene Mindestvorwarnzeit ist kein verifizierter Betriebsnachweis. Beobachtungszeitpunkte, Gültigkeitsintervalle und Ablaufzeiten fehlen in den bestehenden Fixtures; deshalb bleibt die operative Gültigkeit UNKNOWN. Die Zeitstempel identifizieren nur das synthetische Entscheidungsszenario. Änderungen an Stillstand, Schweißaktivität, Vorwarnzeit, thermischer Zulässigkeit, Zustandsfreigabe oder Ist-Zustand sind vorgeschlagene Neubewertungsanlässe, keine automatischen Trigger.

Bedingtes ALLOW ist keine Anlagenfreigabe. Die Gate- und Rangfolgenwerte stammen ausschließlich vom bisherigen Evaluator. Propose ≠ Execute; Decision Rights Stay Local; Default Non-Action. Kein Rückschluss auf ausgeführte Maßnahmen, beobachtete Einsparungen oder verifizierten Nettonutzen.

### Weltmodell
WM-001 / AUX-01 / JOIN ist als referenzieller Anknüpfungspunkt vorhanden; die Bindung bleibt PLANNED. Die ENERGY-Szenarien und WM-Snapshots haben keine gemeinsame Snapshot-Identität und werden deshalb nicht anhand ihrer S01/S02/S03-Nummern verbunden. Pufferfüllstand ist keine garantierte Wiederanlaufvorwarnzeit; Qualitätszusammenfassung ist kein thermischer Freigabenachweis. Später: explizite Adapter, gemeinsam identifizierte Zustände, zeitliche Evidenzgültigkeit, reale Mess- und Qualitätsevidenz. Keine Hersteller-/Modellbindung.

## English

**Status:** declarative, machine-readable explanatory model for ENERGY-001 v0.2-p0. Synthetic demonstration only; no plant control, real-time forecast, or changes to the existing evaluator or results.

**Decision:** Which READY, ECO or DEEP_ECO state would conditionally minimize local auxiliary energy consumption during a confirmed production stop, subject to the existing feasibility gates? READY is the unchanged baseline; no physical action is authorized.

**Causal structure:** levers are hypothetical candidate requests, not commands; the existing evaluator still evaluates all three states. Externals are stop confirmation, welding activity, baseline state, restart notice, thermal permission, state approval evidence, synthetic state parameters, hindsight horizon and electricity price. Intermediates distinguish conditional calculation, feasibility, ranking and advisory gate from unobserved physical state and cooling/restart response. Outcomes distinguish conditional energy and avoided energy-only cost from unobserved energy, restart delay, quality impact and unknown net benefit.

Documented edges describe repository-backed computational or governance dependencies, not empirically demonstrated physical causality. Assumed edges are qualitative hypotheses; unresolved edges indicate missing evidence. No causal coefficients, thermal limits or availability/quality guarantees are invented. The current standby evaluator has no independent safety, quality or throughput model; thermal and state approval fields cannot replace such evidence.

The JSON graph and scenario index reference existing fixtures and result files; neither duplicates numerical results nor implements new decision logic. Node JSON pointers refer to the scenario's existing input or output document. The energy evaluator and its data contract remain authoritative. The older peak-mitigation demonstration is a different decision.

Analysis horizon is conditional ex-post only; assumed notice is not a verified plant guarantee. Observation times, validity windows and expiration are unavailable, so operational evidence validity remains UNKNOWN. Reassessment triggers are descriptive only. Conditional ALLOW is not execution permission. Decision rights remain local. No realized savings or net economic benefit are claimed.

WM-001 / AUX-01 / JOIN is a referential link only; binding remains PLANNED. No shared snapshot identity exists, so matching scenario numbers is not a valid join. Buffer inventory cannot establish guaranteed notice; quality summaries cannot establish thermal permission. Future work requires explicit adapters, shared snapshot identity, temporal evidence and validated physical measurements.

## Validation / Validierung

From repository root / Vom Repository-Stammverzeichnis:

```sh
python -m unittest discover -s tests -p test_cdd_002.py -v
python -m pytest -q tests/test_cdd_002.py tests/test_energy_001.py tests/test_energy_001_ui_data.py tests/test_wm_001.py tests/test_cdd_001.py
```

Tests validate the model structure, references, scenario consistency, existing evaluator outputs and selected negative cases in synthetic fixtures. They do not validate industrial safety or causal truth.
