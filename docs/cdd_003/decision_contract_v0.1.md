# SUPPLY-001 v0.1 — Synthetic line-side replenishment decision

## Deutsch

### Entscheidung, Scope und Autorität

Soll für den Bauteilpuffer BUF der generischen Linie LINE-001 keine Nachversorgung, eine reguläre oder eine priorisierte interne Nachversorgung vorgeschlagen werden? Ein vollständiger, verwendbarer Teilesatz reicht in diesem abstrahierten Modell für eine Türeinheit (Innenblech, Außenblech, Verstärkungssatz). Das Modell hat keine Einzelteil-BOM, Varianten- oder Losverfolgung. Dies ist keine Lieferantenauswahl, keine Bestelloptimierung, kein Transportauftrag, keine Produktionsfreigabe. Ausschließlich synthetisch und PROPOSE_ONLY; reale Entscheidungskompetenz bleibt lokal. Kein Corpus-Ingest, keine GEORGE-/Runtime-Anbindung.

### Datenvertrag

Die drei unabhängigen Szenarien in `scenarios.json` sind hypothetische Momentaufnahmen mit festem, in Minuten relativ zum Szenariostart angegebenem Horizont. `as_of` ist ein synthetischer Bezugszeitpunkt mit Zeitzone, kein Messzeitpunkt. WM-001 dient als Referenz für Entitäten und Einheit, nicht als Datenquelle. Keine Verknüpfung von Szenario-IDs über Domänen hinweg.

- `buffer_complete_sets`: verfügbarer verwendbarer Anfangsbestand, nichtnegative ganze Zahl.
- `buffer_capacity_sets`: positive ganzzahlige Kapazität für Teilesätze.
- `demand_events`: feste Terminbedarfe `{minute, sets}`, strikt aufsteigend, innerhalb des Horizonts, positive ganzzahlige Menge; leere Liste = explizit kein Bedarf. Kein fortlaufender Takt oder physikalisches Verkehrsmodell.
- `replenishment`: je genau eine reguläre/priorisierte hypothetische Lieferung: `delivery_min`, `delivery_sets`, `source_available`, `material_eligible`, `route_permitted`. Die drei Booleschen Angaben sind synthetische Annahmen, keine verifizierten Freigaben.
- Jede Evidenz hat `value`, `status` (ASSUMED oder UNKNOWN), `observed_at` und `valid_until` (beide null). UNKNOWN genau dann, wenn value null. Kein VERIFIED. Keine erfundenen Zeitgrenzen; operative Gültigkeit UNKNOWN. Integer-Werte sind keine Booleans. Ein vorhandener Bestand oberhalb der vorhandenen Kapazität ist eine ungültige Eingabe.

### Bewertungslogik

Der einzige Evaluator ist `virtauto_mvp/supply_001.py`. Alle drei Alternativen werden unabhängig aus demselben Anfangsbestand betrachtet. WAIT enthält keinen Zugang. STANDARD_REPLENISH und EXPEDITE_REPLENISH enthalten jeweils genau einen hypothetischen Zugang. Bestehende offene Aufträge, externe Lieferungen und zusätzliche Aktionen sind nicht enthalten.

Bedarf wird zum angegebenen Zeitpunkt aus dem Puffer bedient, höchstens bis zum verfügbaren Bestand. Fehlmengen werden gezählt, nicht nachträglich als Rückstand abgearbeitet. Bei gleichzeitigem Bedarf und Zugang wird konservativ zuerst der Bedarf verarbeitet. Kein Zugang darf den Puffer überfüllen. Zugang außerhalb des Horizonts ist für diese Alternative unzulässig; auch eine zu spät eintreffende Lieferung darf frühere Fehlmengen nicht rückwirkend heilen.

Bedingte Zulässigkeit:
- BLOCK bei bekanntem Verstoß (Quelle nicht verfügbar, Material ungeeignet, Transportweg unzulässig, Zugang außerhalb Horizont, Überfüllung im bedingten Verlauf oder ungedeckter Terminbedarf). Ein nachgewiesener Verstoß hat Vorrang vor fehlender Evidenz; auch eine Liefermenge oberhalb der bekannten Gesamtkapazität oder eine unabhängig nachweisbare Fehlmenge vor Zugang bzw. in der Gesamtmenge blockiert bei unvollständiger Projektion. Projektionen werden nur bei hinreichenden Recheneingaben vorgenommen; bei Überfüllung oder ausdrücklich unzulässiger Nachversorgung wird keine Trajektorie ausgegeben.
- HOLD bei fehlender notwendiger Evidenz ohne erkannten BLOCK-Verstoß. Keine Umdeutung unbekannter Werte in null Stück oder false. WAIT benötigt keine Lieferdaten.
- ALLOW ausschließlich für eine unter den synthetischen Annahmen vollständig gedeckte, kapazitätsverträgliche und (bei Nachversorgung) hypothetisch zulässige Alternative.

Wahl unter ALLOW: WAIT vor STANDARD_REPLENISH vor EXPEDITE_REPLENISH als **illustrative Präferenz für geringen Eingriff**, nicht monetär optimiert. Gibt es keine ALLOW-Alternative, bleibt die Präferenz null; kein autorisierter Ersatzvorschlag. Dies entscheidet nicht, ob die Produktion fortgeführt werden darf.

Das Beratungsgate `selected_action` klassifiziert nur die vorgeschlagenen Nachversorgungsänderungen: BLOCK wenn beide Nachversorgungsalternativen BLOCK sind, sonst HOLD. WAIT wird davon nicht als Betriebsfreigabe interpretiert. `execution_permitted`, `order_permitted` und `production_release_permitted` sind immer false. Keine reale Ausführung, kein Dispatch, keine ERP-/MES-Schreiboperation, keine automatische Neubewertung. Änderungsanlässe sind nur beschreibend.

### Ergebnis und Grenzen

Nur bedingte Fehlmengen und Endbestände werden berechnet. Keine tatsächliche Ersparnis, kein monetärer Nettonutzen, kein Beweis von Produktionsstillstand oder Qualitätsfreigabe. Auch wenn alle Termine gedeckt sind, ist daraus keine Produktionsbereitschaft ableitbar. `actual_outcome.status=NOT_OBSERVED`; kein operativer Trace oder WM-Snapshot.

`reference.json` ist ein regenerierbares synthetisches Ergebnisartefakt: jeder Record enthält vollständige Szenarioeingabe, Decision Object und SHA-256-Integritätsreferenzen für Eingabe, Modell, Vertrag, Evaluator und Record. Die Referenz wird aus dem lokalen Repository rekonstruiert und streng verglichen; Hashes sind keine Authentifizierung oder Signatur. Keine Corpus-Ingestion; bestehende globale Ingest-Logik wird nicht verändert und muss separat überprüft werden.

## English

Decision: propose no replenishment, standard replenishment or expedited internal replenishment for BUF on generic LINE-001. A complete usable set abstractly covers one door unit (inner panel, outer panel and reinforcement set); no detailed BOM, variants, lot tracking, supplier selection, purchasing or dispatch. Synthetic PROPOSE_ONLY; local authority remains unchanged.

Inputs are independent hypothetical scenarios with timestamp offset, fixed relative-minute horizon, integer usable stock/capacity, strictly ordered positive demand appointments, and one assumed delivery per replenishment alternative. Delivery assumptions include minute, complete-set quantity, source availability, material eligibility and route permission. Every evidence field has value/status and null observation/expiry timestamps; UNKNOWN iff null. Only ASSUMED and UNKNOWN are accepted. No verified plant evidence; operational validity UNKNOWN. WM-001 is a referential scope, never a joined snapshot.

The sole evaluator compares all alternatives independently. WAIT has no receipt. Other alternatives have one hypothetical receipt. Demand consumes at most available stock; unmet scheduled demand is counted, never backfilled. Demand precedes simultaneous receipt. Capacity overflow and delivery outside the horizon are prohibited. Known false approval/availability, capacity violation or unmet demand produce BLOCK (including independently established quantity/shortfall violations when a full trajectory is unavailable); otherwise missing critical evidence produces HOLD; ALLOW means fully covered demand under synthetic assumptions only. WAIT needs no supply evidence. No cost optimization: choose the first ALLOW in WAIT, STANDARD_REPLENISH, EXPEDITE_REPLENISH order (illustrative intervention preference), or null if none. The advisory change gate is BLOCK only if both replenishment choices are BLOCK, else HOLD. There is never authorization for orders, execution or production release.

Outputs are conditional unmet sets and end stock, not physical observations, measured savings, causal proof of downtime, or net benefit. No live execution, runtime integration, automatic reopening, or corpus ingestion. No operational trace or shared WM snapshot. Every reference record includes full input, Decision Object, record/content SHA-256 and model/contract/evaluator byte digests; validation reconstructs from local trusted sources. Hashes are integrity references, not signatures. Existing corpus ingestion is not globally changed or enforced.

## Validation / Validierung

```sh
python -m virtauto_mvp.supply_001 > docs/cdd_003/reference.json
python -m unittest discover -s tests -p test_cdd_003.py -v
```
