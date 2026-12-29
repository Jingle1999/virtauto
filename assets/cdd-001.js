/* Read-only projection of CDD-001. Precomputed synthetic evaluation only; no browser evaluation or execution. */
(() => {
  'use strict';
  const root = document.getElementById('cdd-001');
  if (!root) return;
  const status = root.querySelector('#cdd-status');
  const controls = root.querySelector('#cdd-controls');
  const scenarioSelect = root.querySelector('#cdd-scenario');
  const filter = root.querySelector('#cdd-filter');
  const content = root.querySelector('#cdd-content');
  const de = document.documentElement.lang === "de";
  const translations = {
  "Not available": "Nicht verfügbar",
  "CDD unavailable: source data could not be loaded or displayed. No operational decision evaluated.": "CDD nicht verfügbar: Quelldaten konnten nicht geladen oder dargestellt werden. Keine operative Entscheidung bewertet.",
  "Directed causal graph; full labels and relationship explanations follow below": "Gerichteter Kausalgraph; vollständige Bezeichnungen und Beziehungserklärungen folgen darunter",
  "Governed Decision Evaluation — precomputed synthetic result": "Kontrollierte Entscheidungsbewertung – vorberechnetes synthetisches Ergebnis",
  "Synthetic verdict:": "Synthetisches Ergebnis:",
  "Precomputed Python evaluation; not a live decision. No operational authorization or physical execution. Decision authority stays local.": "Vorberechnete Python-Bewertung; keine Live-Entscheidung. Keine operative Freigabe oder physische Ausführung. Entscheidungsrechte bleiben lokal.",
  "Structured inspection evidence only; descriptive text is not evaluated.": "Nur strukturierte Prüfnachweise; beschreibender Text wird nicht bewertet.",
  "Decision rationale by inspection scope": "Entscheidungsbegründung nach Prüfumfang",
  "Evaluation version": "Bewertungsversion",
  "Snapshot ID": "Zustands-ID",
  "Contract SHA-256": "Vertrags-SHA-256",
  "Evaluator SHA-256": "Evaluator-SHA-256",
  "Actual outcome": "Beobachtetes Ergebnis",
  "Synthetic Evaluation Trace (not an operational audit trace)": "Synthetische Bewertungsspur (kein operatives Prüfprotokoll)",
  "Decision Object": "Entscheidungsobjekt",
  "Conditional Decision Simulation": "Bedingte Entscheidungssimulation",
  "Simulation is not Observation. Precomputed hypothetical states only; no operational authorization, physical execution, corpus ingestion or observed outcome.": "Simulation ist keine Beobachtung. Nur vorberechnete hypothetische Zustände; keine operative Freigabe, physische Ausführung, Übernahme in den Entscheidungsbestand oder beobachteten Ergebnisse.",
  "Simulation unavailable: missing or inconsistent release data.": "Simulation nicht verfügbar: fehlende oder inkonsistente Freigabedaten.",
  "Select simulation path": "Simulationspfad auswählen",
  "no new evidence": "keine neuen Nachweise",
  "Baseline": "Ausgangszustand",
  "Conditional future": "Bedingter Zukunftszustand",
  "Hypothetical new evidence — State V2": "Hypothetische neue Nachweise – Zustand V2",
  "Not inspected": "Nicht geprüft",
  "Physical state unchanged; synthetic offset 60 seconds, not a predicted inspection duration.": "Physischer Zustand unverändert; synthetischer Zeitversatz 60 Sekunden, keine prognostizierte Prüfdauer.",
  "Conditional rationale": "Bedingte Begründung",
  "Simulation ID": "Simulations-ID",
  "Baseline snapshot": "Ausgangszustand",
  "Future snapshot": "Zukünftiger Zustand",
  "Conditional Synthetic Evaluation Trace": "Bedingte synthetische Bewertungsspur",
  "Conditional Decision Object": "Bedingtes Entscheidungsobjekt",
  "Simulation Record": "Simulationsdatensatz",
  "As of (UTC)": "Zeitpunkt (UTC)",
  "Current physical state version": "Aktuelle physische Zustandsversion",
  "Synthetic": "Synthetisch",
  "State and evidence timeline (UTC)": "Zeitverlauf von Zustand und Nachweisen (UTC)",
  "Physical state V": "Physischer Zustand V",
  "Inspection ": "Prüfung ",
  "part V": "Bauteil V",
  "inspection V": "Prüfung V",
  "affected scope:": "betroffener Prüfumfang:",
  "other scope impact:": "Auswirkungen auf andere Prüfumfänge:",
  "Decision context snapshot": "Entscheidungskontext",
  "Inspection evidence and current applicability": "Prüfnachweise und aktuelle Gültigkeit",
  "Scope / evidence ID": "Prüfumfang / Nachweis-ID",
  "Result": "Ergebnis",
  "Part / inspection version": "Bauteil- / Prüfversion",
  "Inspected at (UTC)": "Prüfzeitpunkt (UTC)",
  "Applicability / reason": "Gültigkeit / Begründung",
  "Original scenario governance and observed execution (operational layer)": "Ursprüngliche Entscheidungsregeln des Szenarios und beobachtete Ausführung (operative Ebene)",
  "Governance status": "Status der Entscheidungsregeln",
  "Operational evaluated decision": "Operativ bewertete Entscheidung",
  "Operational Audit Trace": "Operatives Prüfprotokoll",
  "Actual handover": "Tatsächliche Übergabe",
  "Handover time": "Übergabezeitpunkt",
  "Illustrative expectation only (not evaluated or authorized):": "Nur illustrative Erwartung (nicht operativ bewertet oder freigegeben):",
  " · source:": " · Quelle:",
  "Authoritative contract:": "Maßgeblicher Vertrag:",
  "Re-decision triggers (descriptive only)": "Auslöser einer Neubewertung (rein beschreibend)",
  "Available request option; not authorization.": "Verfügbare Antragsoption; keine Freigabe.",
  "Not listed in this scenario.": "In diesem Szenario nicht aufgeführt.",
  "; observed:": "; beobachtet:",
  "Causal relationships": "Kausalbeziehungen",
  "Documented = normative reference, not empirical proof. Assumed = hypothesis. Unresolved = missing evidence or rule. The graph is the shared qualitative model, not scenario-specific measured effects.": "Dokumentiert = normative Referenz, kein empirischer Nachweis. Angenommen = Hypothese. Ungeklärt = fehlender Nachweis oder fehlende Regel. Der Graph stellt das gemeinsame qualitative Modell dar, keine gemessenen Szenariowirkungen.",
  " relationships": " Beziehungen",
  "Rationale": "Begründung",
  "Reference": "Referenz",
  "Missing evidence": "Fehlende Nachweise",
  "All relationships": "Alle Beziehungen",
  "Synthetic CDD and precomputed evaluation loaded. No operational decision evaluated.": "Synthetisches CDD und vorberechnete Bewertung geladen. Keine operative Entscheidung bewertet.",
  "Applicable failure; no supersession rule": "Gültiger Fehlernachweis; keine Regel zur Ablösung",
  "Single current-state assumed-valid pass": "Ein einzelner als gültig angenommener bestandener Nachweis zum aktuellen Zustand",
  "Missing, ambiguous or inapplicable current-state evidence": "Fehlender, mehrdeutiger oder nicht anwendbarer Nachweis zum aktuellen Zustand",
  "Evidence:": "Nachweise:",
  "Industrial observations or approved domain rule required": "Industrielle Beobachtungen oder freigegebene Fachregel erforderlich",
  "Request physical retention": "Zurückhalten beantragen",
  "Request inspection": "Prüfung beantragen",
  "Request rework": "Nacharbeit beantragen",
  "Submit release request": "Freigabeantrag einreichen",
  "Incoming physical condition": "Physischer Eingangszustand",
  "Applicable tolerance and inspection scope": "Anwendbare Toleranz und Prüfumfang",
  "Inspection and rework capacity": "Prüf- und Nacharbeitskapazität",
  "Approved evidence carry-over rule": "Freigegebene Regel zur Nachweisübertragung",
  "Actual retention": "Tatsächliches Zurückhalten",
  "Actual inspection": "Tatsächliche Prüfung",
  "Actual rework": "Tatsächliche Nacharbeit",
  "Current physical state/version": "Aktueller physischer Zustand / Version",
  "Versioned inspection evidence": "Versionierte Prüfnachweise",
  "Evidence applicability at decision time": "Nachweisgültigkeit zum Entscheidungszeitpunkt",
  "Submitted decision context": "Eingereichter Entscheidungskontext",
  "Externally supplied governed decision": "Extern bereitgestellte kontrollierte Entscheidung",
  "Actual downstream handover": "Tatsächliche Übergabe an Folgeprozess",
  "Actual trace record": "Tatsächliche Entscheidungsspur",
  "Elapsed waiting time": "Verstrichene Wartezeit",
  "Actual rework effort": "Tatsächlicher Nacharbeitsaufwand",
  "Conforming share of transferred doors": "Anteil konformer übergebener Türen",
  "Nonconforming doors transferred": "Nicht konforme übergebene Türen",
  "Time from gate to handover": "Zeit vom Prüftor bis Übergabe",
  "Share of decisions with complete trace": "Anteil vollständig dokumentierter Entscheidungen",
  "Rework minutes per door": "Nacharbeitsminuten je Tür",
  "conforming transferred / all transferred": "Konforme übergebene / alle übergebenen Türen",
  "nonconforming transferred doors": "Nicht konforme übergebene Türen",
  "gate entry to actual handover": "Eintritt am Prüftor bis tatsächliche Übergabe",
  "complete traced decisions / all decisions": "Vollständig dokumentierte / alle Entscheidungen",
  "actual rework labour minutes per door": "Tatsächliche Arbeitsminuten für Nacharbeit je Tür",
  "synthetic inspected condition": "Synthetischer geprüfter Zustand",
  "surface dent outside tolerance": "Oberflächendelle außerhalb der Toleranz",
  "post-rework condition unverified": "Zustand nach Nacharbeit ungeprüft",
  "New inspection evidence": "Neue Prüfnachweise",
  "Changed physical state": "Veränderter physischer Zustand",
  "Changed applicable specification": "Veränderte gültige Spezifikation",
  "Approved scope/carry-over assessment or fresh inspection of affected scopes": "Freigegebene Bewertung der Nachweisübertragung oder erneute Prüfung betroffener Umfänge",
  "Synthetic unchanged state; inspection scope assumed applicable": "Synthetischer unveränderter Zustand; Prüfumfang als anwendbar angenommen",
  "Dent exceeds tolerance; numeric limit not supplied by repository": "Delle außerhalb der Toleranz; numerischer Grenzwert im Repository nicht enthalten",
  "Rework scope overlap requires approved carry-over assessment": "Überschneidung des Nacharbeitsumfangs erfordert freigegebene Bewertung der Nachweisübertragung",
  "Lever": "Stellhebel",
  "Externals": "Externe Einflüsse",
  "Intermediates": "Zwischenzustände",
  "Outcomes": "Ergebnisse",
  "Request may result in retention if authorized and executed": "Ein freigegebener und ausgeführter Antrag kann zum Zurückhalten führen",
  "Request may result in inspection if authorized and resourced": "Ein freigegebener Antrag kann bei verfügbaren Ressourcen eine Prüfung auslösen",
  "Request may result in rework if authorized and resourced": "Ein freigegebener Antrag kann bei verfügbaren Ressourcen eine Nacharbeit auslösen",
  "Request may submit context": "Ein Antrag kann Kontext zur Entscheidung einreichen",
  "Incoming condition contributes to current state": "Der Eingangszustand beeinflusst den aktuellen Zustand",
  "Capacity affects inspection availability": "Kapazität beeinflusst die Verfügbarkeit einer Prüfung",
  "Capacity affects rework availability": "Kapazität beeinflusst die Verfügbarkeit der Nacharbeit",
  "Executed rework may change physical state": "Ausgeführte Nacharbeit kann den physischen Zustand ändern",
  "Executed rework consumes labour": "Ausgeführte Nacharbeit beansprucht Arbeitszeit",
  "Inspection produces observations, subject to measurement quality": "Prüfung erzeugt Beobachtungen, abhängig von der Messqualität",
  "Inspection observes the state at inspection time": "Prüfung beobachtet den Zustand zum Prüfzeitpunkt",
  "Changed state may invalidate prior evidence": "Geänderter Zustand kann frühere Nachweise ungültig machen",
  "Applicable scope and tolerance affect applicability": "Prüfumfang und Toleranz beeinflussen die Anwendbarkeit",
  "Effective retention prevents handover while maintained": "Wirksames Zurückhalten verhindert die Übergabe, solange es besteht",
  "Retention may increase waiting": "Zurückhalten kann Wartezeit erhöhen",
  "Inspection may increase waiting": "Prüfung kann Wartezeit erhöhen",
  "Rework may increase waiting": "Nacharbeit kann Wartezeit erhöhen",
  "Authorization may enable separately executed handover; does not cause execution alone": "Freigabe kann eine separat ausgeführte Übergabe ermöglichen; sie löst allein keine Ausführung aus",
  "Actual condition contributes to conformity of transferred population": "Der tatsächliche Zustand beeinflusst die Konformität der übergebenen Teile",
  "Nonconformity contributes to escape only if transferred": "Eine Abweichung führt nur bei Übergabe zum Durchschlupf",
  "Transfer defines measured population": "Die Übergabe definiert die gemessene Grundgesamtheit",
  "Transfer is necessary for an escape": "Übergabe ist Voraussetzung für einen Durchschlupf",
  "Actual handover defines end of measured interval": "Tatsächliche Übergabe definiert das Ende des Messzeitraums",
  "Waiting contributes to lead time": "Wartezeit trägt zur Durchlaufzeit bei",
  "Recorded labour contributes to rework metric": "Dokumentierte Arbeitszeit fließt in Nacharbeitskennzahl ein",
  "Recorded completeness contributes to trace metric": "Dokumentierte Vollständigkeit fließt in die Nachvollziehbarkeitskennzahl ein",
  "Carry-over depends on approved scope rule; no rule supplied": "Nachweisübertragung hängt von einer freigegebenen Umfangsregel ab; keine Regel bereitgestellt",
  "Evidence applicability is relevant to admissibility; mapping not implemented": "Nachweisgültigkeit ist für Zulässigkeit relevant; Zuordnung nicht implementiert",
  "Contract requires complete evidence; submission is not authorization": "Vertrag erfordert vollständige Nachweise; Antrag ist keine Freigabe",
  "Classification must leave verifiable trace; normative requirement, not proof of execution": "Klassifizierung muss eine prüfbare Spur hinterlassen; normative Anforderung, kein Ausführungsnachweis"
};
  const displayCodes = {"ALLOW": "Freigeben (ALLOW)", "HOLD": "Zurückhalten (HOLD)", "BLOCK": "Sperren (BLOCK)", "PASS": "Bestanden (PASS)", "FAIL": "Nicht bestanden (FAIL)", "ASSUMED_VALID": "Als gültig angenommen", "UNKNOWN": "Unbekannt", "NOT_EVALUATED": "Nicht bewertet", "NOT_OBSERVED": "Nicht beobachtet", "WAIT": "Abwarten", "INSPECT_SURFACE": "Oberfläche prüfen", "INSPECT_ALL": "Alle Prüfumfänge prüfen", "explanatory_only": "Nur zur Erläuterung", "geometry": "Geometrie", "gap_flush": "Spaltmaß und Bündigkeit", "surface": "Oberfläche", "rework_completed": "Nacharbeit abgeschlossen", "documented": "Dokumentiert", "assumed": "Angenommen", "unresolved": "Ungeklärt", "true": "Ja", "false": "Nein", "percent": "Prozent", "count": "Anzahl", "minutes": "Minuten", "Levers": "Stellhebel", "LEVER": "STELLHEBEL", "EXTERNAL": "EXTERNE EINFLÜSSE", "INTERMEDIATE": "ZWISCHENZUSTÄNDE", "OUTCOME": "ERGEBNISSE"};
  const translate = value => {
    const str=String(value); if(!de) return str;
    if(Object.hasOwn(translations,str)) return translations[str];
    if(Object.hasOwn(displayCodes,str)) return displayCodes[str];
    const out=Object.keys(translations).sort((a,b)=>b.length-a.length).reduce((out,key)=>key.length>=8?out.replaceAll(key,translations[key]):out,str);
    // Only standalone tokens; never replace the parts of technical identifiers.
    return out.replaceAll("part V","Bauteil V").replaceAll("inspection V","Prüfung V").replaceAll("other scope impact:","Auswirkungen auf andere Prüfumfänge:").replace(/(?<![\w./-])(ALLOW|HOLD|BLOCK|PASS|FAIL|ASSUMED_VALID|UNKNOWN|NOT_EVALUATED|NOT_OBSERVED|WAIT|INSPECT_SURFACE|INSPECT_ALL|explanatory_only|geometry|gap_flush|surface|rework_completed|documented|assumed|unresolved|true|false|percent|count|minutes)(?![\w./-])/g, token=>displayCodes[token]);
  };
  const show = value => value == null ? 'Not available' : String(value);
  function el(parent, tag, value, cls) {
    const node = document.createElement(tag);
    if (value !== undefined) node.textContent = tag==='pre' ? show(value) : translate(show(value));
    if (cls) node.className = cls;
    parent.append(node);
    return node;
  }
  function panel(parent, title) {
    const box = el(parent, 'div', undefined, 'cdd-panel');
    el(box, 'h3', title);
    return box;
  }
  function option(select, value, label) { el(select, 'option', label).value = value; }
  function list(parent, values) { const ul = el(parent, 'ul'); values.forEach(v => el(ul, 'li', v)); }
  function fields(parent, object) { list(parent, Object.entries(object).map(([k,v]) => `${k}: ${show(v)}`)); }
  async function load(path) {
    const response = await fetch(path, {credentials: 'same-origin'});
    if (!response.ok) throw Error('CDD source unavailable');
    return response.json();
  }
  function fail() {
    content.replaceChildren(); controls.hidden = true;
    status.textContent = translate('CDD unavailable: source data could not be loaded or displayed. No operational decision evaluated.');
  }
  function graph(parent, model, edges) {
    const wrap = el(parent, 'div', undefined, 'cdd-scroll');
    const ns = 'http://www.w3.org/2000/svg';
    function svgEl(p, tag, attrs, text) {
      const n = document.createElementNS(ns, tag);
      Object.entries(attrs).forEach(([k,v]) => n.setAttribute(k, v));
      if (text !== undefined) n.textContent = translate(text);
      p.append(n); return n;
    }
    const kinds = ['lever','external','intermediate','outcome'];
    const colors = ['#7dd3fc','#fcd34d','#cbd5e1','#86efac'];
    const svg = svgEl(wrap,'svg',{viewBox:'0 0 1100 870',role:'img','aria-label':translate('Directed causal graph; full labels and relationship explanations follow below')});
    const defs = svgEl(svg,'defs',{});
    const marker = svgEl(defs,'marker',{id:'cdd-arrow',markerWidth:8,markerHeight:8,refX:7,refY:4,orient:'auto'});
    svgEl(marker,'path',{d:'M0 0 L8 4 L0 8 Z',fill:'#94a3b8'});
    const pos = new Map();
    kinds.forEach((kind,i) => {
      const nodes = model.nodes.filter(n => n.kind === kind);
      const x = 15+i*275;
      svgEl(svg,'text',{x:x+115,y:24,fill:colors[i],'text-anchor':'middle','font-size':16},kind.toUpperCase());
      nodes.forEach((n,j) => pos.set(n.id,{x,y:45+j*68,n,color:colors[i]}));
    });
    edges.forEach(e => {
      const a=pos.get(e.source), b=pos.get(e.target);
      if (!a || !b) throw Error('Unknown node');
      const same=a.x===b.x;
      const x1=a.x+230, y1=a.y+23, x2=same?b.x+230:b.x, y2=b.y+23;
      const bend=same?x1+25:(x1+x2)/2;
      const path=svgEl(svg,'path',{d:`M${x1} ${y1} C${bend} ${y1} ${bend} ${y2} ${x2} ${y2}`,fill:'none',stroke:e.status==='unresolved'?'#fcd34d':e.status==='documented'?'#86efac':'#94a3b8','stroke-width':1.4,'stroke-dasharray':e.status==='documented'?'none':e.status==='unresolved'?'2 5':'7 4','marker-end':'url(#cdd-arrow)'});
      svgEl(path,'title',{},`${e.id}: ${e.source} → ${e.target} (${e.status})`);
    });
    pos.forEach(({x,y,n,color}) => {
      svgEl(svg,'rect',{x,y,width:230,height:46,rx:6,fill:'#101b30',stroke:color});
      svgEl(svg,'text',{x:x+115,y:y+27,fill:color,'text-anchor':'middle','font-size':13},n.id);
    });
  }
  function equal(a,b) {
    if (a === b) return true;
    if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a)!==Array.isArray(b)) return false;
    return Object.keys(a).length===Object.keys(b).length && Object.keys(a).every(k=>Object.hasOwn(b,k)&&equal(a[k],b[k]));
  }
  function evaluation(parent, scenario, result) {
    const p=panel(parent,'Governed Decision Evaluation — precomputed synthetic result');
    const o=result.decision_object, t=result.evaluation_trace;
    const safe=g=>g && g.mode==='SYNTHETIC_EVALUATION' && g.authorization===false && g.physical_execution===false && g.authority==='LOCAL' && g.operational_status==='NOT_EVALUATED';
    if (!equal(o.context.snapshot,scenario) || o.context.synthetic!==true || !safe(o.governance) || !equal(o.governance,t.governance) || !['ALLOW','HOLD','BLOCK'].includes(t.verdict) || o.selected_action!==t.verdict || o.trace_id!==t.trace_id || o.decision_id!==t.decision_id || o.snapshot_id!==t.snapshot_id || !equal(o.contract,t.contract) || o.timestamp!==scenario.as_of || t.timestamp!==o.timestamp || o.contract.evaluation_version!=='0.2.1' || o.actual_outcome.status!=='NOT_OBSERVED' || !equal(o.evidence,scenario.evidence)) throw Error('Evaluation mismatch');
    const verdict=el(p,'h4',`Synthetic verdict: ${t.verdict}`,'cdd-status'); verdict.dataset.status=t.verdict;
    el(p,'p','Precomputed Python evaluation; not a live decision. No operational authorization or physical execution. Decision authority stays local.');
    el(p,'p',o.context.semantic_boundary);
    el(p,'h4','Decision rationale by inspection scope');
    list(p,t.checks.map(c=>`${c.scope}: ${c.verdict} — ${c.reason} (Evidence: ${c.evidence_ids.join(', ')})`));
    fields(p,{'Evaluation version':o.contract.evaluation_version,'Snapshot ID':o.snapshot_id,'Contract SHA-256':o.contract.sha256,'Evaluator SHA-256':o.contract.evaluator_sha256,'Actual outcome':o.actual_outcome.status});
    for (const [label,value] of [['Decision Object',o],['Synthetic Evaluation Trace (not an operational audit trace)',t]]) {
      const d=el(p,'details',undefined,'cdd-artifact'); el(d,'summary',label); el(d,'pre',JSON.stringify(value,null,2));
    }
  }
  // Byte pins generated offline from records accepted by validate_simulation_record.
  // Integrity against the reviewed release, not a signature or browser evaluation.
  const simulationPins = {"SIM-01": "e4c4fb84d46ab832c4ace7f52ec237ebaace1e27a6884e72abb2c90ef6c62efb", "SIM-02": "88fe07f99fcc7b647452a002258af8b627e6340d5b37643b3c4f16525223e84a", "SIM-03": "23aa31ec31a4e043b35279141873f0d59068697325bc3c6a4d74e069c78eed76", "SIM-04": "80beb101d0f1c74779dd676700eedbf83a1feb73cacd16d717c1053cac1e11b6"};
  async function loadSimulation(id) {
    const response = await fetch(`docs/cdd_001/simulations/${id.toLowerCase()}_simulation.json`, {credentials:'same-origin'});
    if (!response.ok) throw Error('Simulation unavailable');
    const bytes = await response.arrayBuffer();
    const hash = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)), b=>b.toString(16).padStart(2,'0')).join('');
    if (hash !== simulationPins[id]) throw Error('Simulation integrity mismatch');
    return JSON.parse(new TextDecoder().decode(bytes));
  }
  function simulation(parent, scenario, result, records) {
    const p=panel(parent,'Conditional Decision Simulation'); p.id='cdd-simulation';
    el(p,'p','Simulation is not Observation. Precomputed hypothetical states only; no operational authorization, physical execution, corpus ingestion or observed outcome.');
    if (!records || !records.every(r=>equal(r.baseline_evaluation,result) && equal(r.baseline_evaluation.decision_object.context.snapshot,scenario))) {
      el(p,'p','Simulation unavailable: missing or inconsistent release data.'); return;
    }
    el(p,'label','Select simulation path').htmlFor='cdd-simulation-case';
    const select=el(p,'select'); select.id='cdd-simulation-case';
    records.forEach(r=>option(select,r.case.id,`${r.case.id} — ${r.case.action} (${Object.entries(r.case.assumed_results).map(([k,v])=>`${k}: ${v}`).join(', ') || 'no new evidence'})`));
    const detail=el(p,'div'); detail.setAttribute('aria-live','polite');
    function update() {
      detail.replaceChildren();
      const r=records.find(r=>r.case.id===select.value);
      if (!r) return;
      const {decision_object:o,evaluation_trace:t}=r.conditional_evaluation;
      const comparison=el(detail,'div',undefined,'cdd-simulation-comparison');
      for(const [label,v,at] of [['Baseline',result.evaluation_trace.verdict,scenario.as_of],['Conditional future',t.verdict,o.timestamp]]) {
        const box=el(comparison,'div'); el(box,'p',`${label} · ${at}`); const h=el(box,'h4',v,'cdd-status'); h.dataset.status=v;
      }
      el(detail,'h4','Hypothetical new evidence — State V2');
      fields(detail,Object.fromEntries(['geometry','gap_flush','surface'].map(k=>[k,r.case.assumed_results[k] || 'Not inspected'])));
      el(detail,'p','Physical state unchanged; synthetic offset 60 seconds, not a predicted inspection duration.');
      el(detail,'h4','Conditional rationale'); list(detail,t.checks.map(c=>`${c.scope}: ${c.verdict} — ${c.reason}`));
      fields(detail,{'Simulation ID':r.simulation_id,'Baseline snapshot':r.baseline_snapshot_id,'Future snapshot':r.future_snapshot_id,'Actual outcome':r.assumptions.actual_outcome});
      for(const [label,value] of [['Conditional Decision Object',o],['Conditional Synthetic Evaluation Trace',t],['Simulation Record',r]]) {
        const d=el(detail,'details',undefined,'cdd-artifact'); el(d,'summary',label); el(d,'pre',JSON.stringify(value,null,2));
      }
    }
    select.addEventListener('change',update); update();
  }
  function render(model, scenario, result, records) {
    content.replaceChildren();
    el(content,'p',`${model.id} v${model.version} · ${model.decision_product} · ${model.mode}`);
    const context=panel(content,`${scenario.id} — ${scenario.door_id}`);
    fields(context,{'As of (UTC)':scenario.as_of,'Current physical state version':scenario.current_state_version,'Synthetic':scenario.synthetic});
    const timeline=panel(content,'State and evidence timeline (UTC)');
    const entries=[...scenario.states.map(s=>({at:s.at,text:`Physical state V${s.version}: ${s.condition}`})),...scenario.evidence.map(e=>({at:e.inspected_at,text:`Inspection ${e.id}: ${e.result} · part V${e.state_version} · inspection V${e.inspection_version}`})),...scenario.events.map(e=>({at:e.at,text:`${e.type}: V${e.from_version} → V${e.to_version}; affected scope: ${e.affected_scope.join(', ')}; other scope impact: ${e.other_scope_impact}`})),{at:scenario.as_of,text:'Decision context snapshot'}];
    entries.sort((a,b)=>a.at.localeCompare(b.at));
    list(timeline,entries.map(e=>`${e.at} — ${e.text}`));
    const evidence=panel(content,'Inspection evidence and current applicability');
    const table=el(el(evidence,'div',undefined,'cdd-scroll'),'table');
    const header=el(el(table,'thead'),'tr');
    ['Scope / evidence ID','Result','Part / inspection version','Inspected at (UTC)','Applicability / reason'].forEach(v=>{el(header,'th',v).scope='col';});
    const body=el(table,'tbody');
    scenario.evidence.forEach(e=>{
      const tr=el(body,'tr');
      [ `${e.scope} / ${e.id}`,e.result,`V${e.state_version} / V${e.inspection_version}`,e.inspected_at].forEach(v=>el(tr,'td',v));
      const td=el(tr,'td'); const badge=el(td,'span',e.applicability,'cdd-status'); badge.dataset.status=e.applicability;
      el(td,'p',e.reason); if(e.observation) el(td,'p',e.observation);
    });
    evaluation(content,scenario,result);
    if (scenario.id==='S03') simulation(content,scenario,result,records);
    const gov=panel(content,'Original scenario governance and observed execution (operational layer)');
    fields(gov,{'Governance status':scenario.governance.status,'Operational evaluated decision':scenario.governance.decision,'Decision Object':scenario.governance.decision_object_ref,'Operational Audit Trace':scenario.governance.trace_ref,'Actual handover':scenario.handover.status,'Handover time':scenario.handover.at});
    el(gov,'p',`Illustrative expectation only (not evaluated or authorized): ${show(scenario.governance.illustrative_expectation)} · source: ${show(scenario.governance.expectation_source)}`);
    el(gov,'p',`Authoritative contract: ${model.contract_ref}`);
    el(gov,'h4','Re-decision triggers (descriptive only)'); list(gov,scenario.redecision_triggers);
    const groups=el(content,'div',undefined,'cdd-grid');
    ['lever','external','intermediate','outcome'].forEach(kind=>{
      const p=panel(groups,kind==='external'?'Externals':kind[0].toUpperCase()+kind.slice(1)+'s');
      model.nodes.filter(n=>n.kind===kind).forEach(n=>{
        el(p,'h4',`${n.id} — ${n.label}`);
        if(kind==='lever') el(p,'p',scenario.lever_options.includes(n.id)?'Available request option; not authorization.':'Not listed in this scenario.');
        if(n.metric) el(p,'p',`${n.metric.definition} (${n.metric.unit}); observed: ${show(scenario.observed_outcomes[n.id])}`);
      });
    });
    const relationships=panel(content,'Causal relationships');
    el(relationships,'p','Documented = normative reference, not empirical proof. Assumed = hypothesis. Unresolved = missing evidence or rule. The graph is the shared qualitative model, not scenario-specific measured effects.');
    const edges=model.edges.filter(e=>filter.value==='all'||e.status===filter.value);
    el(relationships,'p',`${edges.length} / ${model.edges.length} relationships`);
    graph(relationships,model,edges);
    const names=new Map(model.nodes.map(n=>[n.id,n.label]));
    edges.forEach(e=>{
      const d=el(relationships,'details',undefined,'cdd-edge');
      el(d,'summary',`${e.id}: ${names.get(e.source)} → ${names.get(e.target)} [${e.status}]`);
      fields(d,{Rationale:e.rationale,Reference:e.reference,'Missing evidence':e.missing_evidence});
    });
  }
  Promise.all([load('docs/cdd_001/model.json'),load('docs/cdd_001/scenarios.json'), ...['s01','s02','s03'].map(id=>load(`docs/cdd_001/outputs/${id}_evaluation.json`)), Promise.all(Object.keys(simulationPins).map(loadSimulation)).catch(()=>null)]).then(([model,scenarios,r1,r2,r3,records])=>{
    const results=[r1,r2,r3];
    if(model.mode!=='explanatory_only'||!Array.isArray(scenarios)||!scenarios.length) throw Error('Unexpected CDD data');
    scenarios.forEach(s=>option(scenarioSelect,s.id,`${s.id} — ${s.states[s.states.length-1].condition}`));
    option(filter,'all','All relationships');
    [...new Set(model.edges.map(e=>e.status))].sort().forEach(s=>option(filter,s,s));
    const update=()=>{try {render(model,scenarios.find(s=>s.id===scenarioSelect.value),results.find(r=>r.decision_object.context.snapshot.id===scenarioSelect.value),records); status.textContent=translate('Synthetic CDD and precomputed evaluation loaded. No operational decision evaluated.');} catch(error){fail();}};
    scenarioSelect.addEventListener('change',update); filter.addEventListener('change',update);
    controls.hidden=false; update();
  }).catch(fail);
})();
