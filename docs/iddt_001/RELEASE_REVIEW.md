# virtauto — Integrated Decision Digital Twin Foundation & German website consolidation
Stand / date: 2026-12-26. Basis: Repository (93) plus byte-identical DT-001 v0.1 patch (PR #954 per supplied merge screenshot).

## Fachlicher Umfang / functional scope

| Baustein | Referenz | Ergebnis |
|---|---|---|
| Decision Simulation | DS-001 v0.1 | 8 zusätzliche bedingte Varianten (4 ENERGY, 4 SUPPLY); bestehende vier Qualitätssimulationen bleiben unverändert. |
| Decision Corpus | DC-001 v0.1 | Separater, unveränderlicher Referenzkatalog: 9 synthetische Bewertungen + 12 bedingte Simulationen, 21 Einträge, 0 operative Einträge. Keine Anbindung an CorpusIngestor. |
| Integrated Decision Digital Twin | IDDT-001 v0.1 | 3 gemeinsame Weltmodellzustände, 2 unabhängige hypothetische Varianten; 15 lokale Auswertungen und gemeinsame Zustands-Digests. |
| GEORGE coordination | GEORGE-IDDT-001 v0.1 | 5 separate Koordinationsreferenzen mit Prüfhinweisen, unveränderten lokalen Ergebnissen und Trace-Referenzen. Keine Runtime-Anbindung, keine globalen Freigaben oder ausführbaren Aktionen. |

EN: Four offline synthetic reference components, added without changing existing evaluators, core Decision Objects, production contracts, existing GEORGE runtime or CorpusIngestor. The new bilingual website view loads reviewed, byte-pinned JSON references and does not compute decisions. It checks display boundaries but does not constitute operational verification or a signature. The synthetic corpus catalogs prior standalone evaluation/simulation records; integrated and coordination records are separately traceable, not yet ingested/cataloged in that corpus.

### Gemeinsame Szenarien

| Szenario | Energie: bedingte Präferenz | Material: bedingte Präferenz | Qualität: synthetisches Ergebnis |
|---|---|---|---|
| IDDT-A | DEEP_ECO | WAIT | ALLOW |
| IDDT-B | READY | EXPEDITE_REPLENISH | BLOCK |
| IDDT-C | READY | keine | HOLD |
| IDDT-B-FUTURE | READY | WAIT | BLOCK |
| IDDT-B-CONFLICT | ECO | EXPEDITE_REPLENISH | BLOCK |

Die Präferenzen sind keine Ausführungserlaubnisse. Die zwei Zukunftsvarianten von IDDT-B ändern jeweils genau eine explizite Annahme (Bestand bzw. Wiederanlaufvorwarnzeit). Kein Schluss von Material-ETA auf garantierten Wiederanlauf; keine neuen Qualitätsbeobachtungen. Die vorhandenen WM-001-Anbindungen behalten in dessen kanonischem Modell den Status PLANNED. Die gemeinsame Referenz verwendet davon getrennte Offline-Adapter. Das Ausführen der Module schreibt weder operative Dateien noch Systeme.

## Deutsche Website / German website

Inventar der Basis: 818 Dateien, darunter 87 HTML-Dateien (36 Archive, 51 außerhalb des Archivs). Sichtbare Texte/Struktur und Sprachkennzeichnung aller 13 bestehenden öffentlich benannten *-de.html wurden untersucht und korrigiert. Dazu neue privacy-de.html (Übersetzung des vorhandenen Platzhalters), Korrektur des lang-Attributs im Impressum, und minimale englische Gegenstück-Anpassung an industrymodel.html für gemeinsame Darstellung, Links und Sprungmarken. Keine Löschungen. Pilotangebote, Preise, physische Entscheidungsregeln, Dateiformate und Schlüssel unverändert; Konzepte als solche markiert. Schutzrechte, Produktnamen, standardisierte Begriffe, IDs, JSON-Quelltexte und unveränderte technische Rohdaten können englisch bleiben.

- index-de.html, virtauto-os-de.html, contact-de.html, pilot-de.html: Navigation und Fachformulierungen.
- industrymodel-de.html: Metadaten, Copyright 2026, sichtbare Begriffe, verwaiste Sprungmarken, Archive-Links kennzeichnen; neue IDDT-Referenz auch in der englischen Version.
- decision-model-de.html: fehlende Graphen-Bausteine, Kontextgraphenvergleich, Transformationsvergleich, Ergebnisarten, Repo-Artefakte, Praxislinks, Betriebsprinzipien und Reifegrad ergänzt. Keine Wiederaktivierung archivierter Funktionen.
- decision-demo-de.html, demo/index-de.html, status/index-de.html: sichtbare Texte/Bezeichnungen, dynamische Demoausgabe; technische Ereigniskennungen bleiben erhalten.
- demo/decision-center/index-de.html und energy-report-de.html: Beschriftung, Begründungen, Berichtsüberschriften; dynamische Ausgaben der gemeinsamen Renderer deutsch erweitert.
- energy-steel-de.html: Einleitung, Diagramme, Analysefragen, Ergebnistext und UI-Meldungen. Datensatzbezeichnung, Datenfelder und Rechenlogik bleiben erhalten.
- biw-energy-de.html: sichtbare Beschriftungen, Berichts- und GEORGE-UI-Text; keine Änderung am ENERGY-001-Python-Evaluator.
- privacy-de.html übersetzt den vorhandenen Platzhalter. Keine Rechtsprüfung; die Datenschutzerklärung bedarf weiterhin gesonderter fachlicher Prüfung.

Nicht umgeschrieben: 36 Archive-HTML, erzeugte Audit-/Trace- und Report-Artefakte (inkl. local_mvp/output/decision_report.html), Berichtstemplate virtauto_mvp/templates/report.html, Backups, technische Snippets und reine englische Einzel-/Legacy-Seiten ohne vorhandene deutsche Entsprechung (u.a. agents.html, architecture.html, blog.html, decision-trace.html, energy-optimization.html, energydecisionlayer.html, george.html, solutions.html, usecases.html, policies/security.html, status/agents.html, ops/reports/dashboard.html). policies/privacy.html ist bereits zweisprachiger Bestand. Diese Seiten wurden inventarisiert, nicht vollständig neu lokalisiert; sie sind keine behauptete vollständige deutschsprachige Parität. Eigene Produktnamen und technische Rohdaten bleiben erhalten. Ein vollständiger manueller Browser-Sprachreview einschließlich aller externen Datenpfade und Mobilansicht steht aus. 
EN: Existing German public variants were corrected, not every English-only historical or standalone page newly translated. Audit output, archive and data remain unmodified. Privacy placeholder requires separate legal review.

## Validierung / validation

- 19 DT-001, 10 CDD-002, 19 CDD-003, 5 WM-001, 17 neue DS/DC/IDDT/GEORGE und 5 Website-Integritätstests: **75 unittest-Tests bestanden**.
- Node DOM-Vertragstest: Deutsch/Englisch, alle fünf Fälle je Sprache, absichtlich manipulierte Referenz wird zurückgewiesen.
- Node-Syntaxprüfung der neuen/geänderten JS-Module sowie aller sechs Inline-JavaScript-Blöcke in geänderten HTML-Dateien.
- 14 deutschsprachige Seiten: lang=de, eindeutige IDs, lokale HTML-Links vorhanden und lokale Sprungmarken kontrolliert.
- Ursprungsdateien unverändert außer den expliziten HTML-/Darstellungsdateien; DT-001 exakt byte-identisch. Kein GitHub-Schreibzugriff.
- Grenzen: pytest nicht installiert; keine vollständige pytest-Suite. Playwright vorhanden, Chromium-Binärdatei fehlt; Browser-/Layout-/Live-Website-Abnahme noch nicht erfolgt. DOM-Test ist kein echter Browser-Test. Keine realen Produktionsdaten oder Einsparnachweise. Keine produktive GEORGE-Integration und keine operative Corpus-Ingestion.

## Reproduktion / reproduction
Repository root, Python environment with existing DT-001 dependencies (including jsonschema), Node:
```sh
python -m virtauto_mvp.ds_001
python -m virtauto_mvp.dc_001
python -m virtauto_mvp.iddt_001
python -m virtauto_mvp.george_iddt_001
python -m unittest discover -s tests -p test_integrated_ddt_foundation.py -v
python -m unittest discover -s tests -p test_website_de_integrity.py -v
node tests/test_iddt_viewer.cjs
```
The generators print the reference only. If regenerating checked-in files intentionally, generate to a temporary path first, compare, then replace in dependency order DS → DC → IDDT → GEORGE; update the reviewed viewer byte pins only after validation. Do not mix references from different releases. Upload the ZIP's contents at the repository root, maintaining directories; verify with protected PR only. After merge check industrymodel.html#iddt-001 and industrymodel-de.html#iddt-001, all five cases, CDD-S03, Standby S01–S03, Energy Scan, German navigation and mobile layout.
