# CDD-003 v0.1 — Causal Decision Model for Line-side Material Supply

CDD-003 is the explanatory graph for SUPPLY-001. / CDD-003 ist der Erklärungsgraph für SUPPLY-001.

## Deutsch

**Ziel:** Die generische BiW-Türproduktion rechtzeitig mit vollständigen verwendbaren Teilesätzen versorgen, innerhalb der Pufferkapazität und ohne unzulässige Transport-/Materialannahmen zu übergehen.

- **Levers:** keine, reguläre oder priorisierte Nachversorgung anfragen.
- **Externals:** Anfangsbestand, Kapazität, Terminbedarf, Horizont, Ankunft, Liefermenge, Quellenverfügbarkeit, Materialeignung und Transportzulässigkeit; reale freigegebene Ausführung ist separat und hier nicht vorhanden.
- **Intermediates:** hypothetische Alternative, Bestandsprojektion, Zulässigkeit, Präferenz, Beratungsgate, unbeobachteter realer Bestand.
- **Outcomes:** bedingte Fehlmenge/Endbestand; unbeobachtete reale Fehlmenge, materialbedingter Stillstand, Nettonutzen.

Die maschinenlesbaren Knoten und Kanten in `model.json` unterscheiden Rechen-/Governance-Abhängigkeiten von qualitativen physischen Hypothesen und offenen Evidenzlücken. Dokumentiert bedeutet nicht empirisch bewiesene Kausalität. Referenzierte Input-/Output-Pointer sind auf die vollständige Szenarioeingabe bzw. das Decision Object bezogen. Es gibt keinen Graphpfad vom Vorschlag zur realen Ausführung.

Die Beispielszenarien sind unabhängig: S01 ausreichender Anfangsbestand; S02 leerer Puffer und zeitkritischer Bedarf; S03 fehlende Bestandsevidenz. Alle Mengen, Zeiten und Freigabeannahmen sind synthetisch. Die numerische Struktur orientiert sich an WM-001, ohne echte Snapshot-Bindung. `reference.json` ist eine generierte Projektion von `scenarios.json` und dem einzigen Evaluator, kein zweiter Entscheidungsalgorithmus.

Für reale Anbindung fehlen u.a. verifizierter, zeitgültiger Bestand pro Material/Variante und Qualität, Stückliste, Produktionsplanung/Takt, Verbrauch und offene Zugänge, Lieferzusagen und Unsicherheit, Ladungsträger/Kapazitäten, Transportressourcen, Rollen/Freigaben, Messwerte und Kosten. Erst nach fachlicher Freigabe und expliziter WM-Adapterintegration können diese Daten genutzt werden. Keine OEM- oder Produktidentifizierbarkeit; kein Original-Layout.

## English

**Objective:** cover scheduled demand of usable complete sets for a generic BIW door line within buffer capacity and assumed material/transport eligibility.

Levers represent no, standard and expedited replenishment requests. External context contains inventory, capacity, demand appointments, planning horizon, arrival, quantity, availability, material eligibility and route permission; actual separately authorized receipt is not part of this demo. Intermediates distinguish hypothetical inventory projection, feasibility, preference and advisory gate from unobserved physical inventory. Outcomes distinguish conditional unmet sets/end stock from unobserved shortages, downtime and unknown net benefit.

Machine-readable edges distinguish computational/governance dependencies from physical hypotheses and open evidence gaps. Documented does not mean empirically established causation. Input/output pointers refer to the scenario and Decision Object. No path connects a proposal to real execution. The three independent fixtures model sufficient stock, critical empty buffer and missing evidence. All numbers are synthetic; scope follows WM-001, but no snapshot binding is established. The generated reference is not parallel decision logic.

Future integration requires valid real inventory by part and variant, BOM, production schedule/takt, consumption and open inbound orders, supplier commitments and uncertainty, carrier/buffer limits, logistics resources, decision rights, measured outcomes and cost evidence. No manufacturer or vehicle model is represented.

See [decision contract](decision_contract_v0.1.md) for executable semantics and validation.
