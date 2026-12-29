/* Read-only display of reviewed synthetic references; no evaluator or runtime authority. */
(async () => {
  const root=document.getElementById('iddt-001');
  if(!root)return;
  const de=document.documentElement.lang==='de', t=(en,ger)=>de?ger:en;
  const display={READY:'Bereit (READY)',ECO:'Sparbetrieb (ECO)',DEEP_ECO:'Tiefsparbetrieb (DEEP_ECO)',WAIT:'Abwarten (WAIT)',STANDARD_REPLENISH:'Standardnachschub (STANDARD_REPLENISH)',EXPEDITE_REPLENISH:'Beschleunigter Nachschub (EXPEDITE_REPLENISH)',ALLOW:'Freigeben (ALLOW)',HOLD:'Zurückhalten (HOLD)',BLOCK:'Sperren (BLOCK)'};
  const labelValue=v=>de?(display[v]??v):v;
  const output=root.querySelector('[data-iddt-content]');
  const el=(parent,tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;parent.append(n);return n;};
  const pins={"docs/iddt_001/reference.json": "f5a2d261fc3663430bd649513b04cc98b14ce96806ad95ed69b18b1b47318589", "docs/george_iddt_001/reference.json": "88a1f7ef51b57940c23ff15da6309b575fb2d37307ea511447fbfa94ae4f7990", "docs/ds_001/reference.json": "20f0a5c6c8301481fc38f4f3472f1db7874afece3433281a8e66410e149ee58f", "docs/dc_001/reference.json": "9e0346afd828327284a6b37d0939f23b03ce38c65a6b678842313e741abfcfae"};
  const source=async path=>{const r=await fetch(path,{credentials:'same-origin'});if(!r.ok)throw Error('source');const bytes=await r.arrayBuffer();const actual=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');if(actual!==pins[path])throw Error('integrity');return JSON.parse(new TextDecoder().decode(bytes));};
  const safe=g=>g?.synthetic===true&&g?.authorization===false&&g?.execution_permitted===false&&g?.corpus_ingestion_permitted===false&&g?.actual_outcome==='NOT_OBSERVED';
  const review={HUMAN_REVIEW_REQUIRED:'Menschliche Prüfung erforderlich',QUALITY_LOCAL_GATE_BLOCK:'Lokale Qualitätssperre',QUALITY_EVIDENCE_INCOMPLETE:'Qualitätsnachweise unvollständig',MATERIAL_EVIDENCE_OR_FEASIBILITY_REVIEW:'Materialnachweise oder Machbarkeit prüfen',PRIORITY_SUPPLY_REVIEW:'Priorisierte Versorgung prüfen',RESTART_AND_SUPPLY_COORDINATION_REQUIRED:'Wiederanlauf und Materialversorgung koordinieren'};
  const names={'IDDT-A':['Adequate stock, assumed pass','Ausreichender Bestand, angenommene bestandene Prüfung'],'IDDT-B':['Shortage and quality failure','Materialengpass und Qualitätsabweichung'],'IDDT-C':['Missing evidence','Fehlende Nachweise'],'IDDT-B-FUTURE':['Hypothetical stock replenishment','Hypothetische Bestandsauffüllung'],'IDDT-B-CONFLICT':['Hypothetical longer restart notice','Hypothetisch längere Wiederanlaufvorwarnzeit']};
  try {
    const [iddt,george,ds,dc]=await Promise.all(['docs/iddt_001/reference.json','docs/george_iddt_001/reference.json','docs/ds_001/reference.json','docs/dc_001/reference.json'].map(source));
    if(iddt.id!=='IDDT-001'||george.id!=='GEORGE-IDDT-001'||ds.id!=='DS-001'||dc.id!=='DC-001'||![iddt,george,ds,dc].every(x=>safe(x.governance))||dc.operational_records!==0||iddt.records.length!==5||george.records.length!==5||ds.records.length!==8||dc.entries.length!==21)throw Error('boundary');
    for(const r of iddt.records){
      const g=george.records.find(g=>g.iddt_record_id===r.record_id);
      if(!safe(r.governance)||!g||!safe(g.governance)||g.global_release!==false||g.actions.length||g.world_snapshot_sha256!==r.world_snapshot_sha256||Object.keys(r.decisions).length!==3||!['ENERGY','QUALITY','SUPPLY'].every(k=>{const d=r.decisions[k];return safe(d?.governance)&&d.world_snapshot_sha256===r.world_snapshot_sha256&&g.trace_refs[k]===d.trace_id&&(k==='QUALITY'?d.decision_object.governance.authorization===false&&d.decision_object.governance.physical_execution===false:d.decision_object.governance.execution_permitted===false);}))throw Error('boundary');
      if(!names[r.case.id])throw Error('case');
    }
    output.replaceChildren();
    el(output,'p',t('8 new conditional simulations · 21 synthetic corpus entries (including existing quality simulations) · 5 integrated cases · 0 operational entries','8 neue bedingte Simulationen · 21 synthetische Einträge im Entscheidungsbestand (inklusive vorhandener Qualitätssimulationen) · 5 integrierte Fälle · 0 operative Einträge'));
    const label=el(output,'label',t('Shared world scenario: ','Gemeinsamer Weltmodellzustand: '));
    const select=el(label,'select');iddt.records.forEach((r,i)=>{const n=el(select,'option',r.case.id+' — '+names[r.case.id][de?1:0]);n.value=String(i);});
    const details=el(output,'div');details.setAttribute('aria-live','polite');
    function render(){
      const r=iddt.records[Number(select.value)], w=r.world, d=r.decisions, g=george.records.find(x=>x.iddt_record_id===r.record_id);
      details.replaceChildren();
      const p=el(details,'p',t('Synthetic state at ','Synthetischer Zustand am ')+w.as_of+' · '+t('Complete sets: ','Vollständige Bauteilsätze: ')+(w.buffer_complete_sets.value??t('unknown','unbekannt'))+' · '+t('Restart notice (min): ','Wiederanlaufvorwarnzeit (min): ')+(w.restart_notice_min.value??t('unknown','unbekannt')));
      const tbl=el(details,'table'), head=el(tbl,'thead'), tr=el(head,'tr');
      [t('Decision','Entscheidung'),t('Conditional result','Bedingtes Ergebnis'),t('Local gate','Lokaler Prüfstatus')].forEach(x=>{el(tr,'th',x).scope='col';});
      const e=d.ENERGY.decision_object.governance,s=d.SUPPLY.decision_object.governance,q=d.QUALITY.decision_object.selected_action;
      [[t('Energy','Energie'),e.conditional_preferred_state,e.realtime_change_gate],[t('Material supply','Materialversorgung'),s.conditional_preferred_option??t('No preference','Keine Präferenz'),s.realtime_change_gate],[t('Quality','Qualität'),q,t('Synthetic only','Nur synthetisch')]].forEach(row=>{const rr=el(el(tbl,'tbody'),'tr');row.forEach(x=>el(rr,'td',labelValue(x)));});
      el(details,'h3',t('GEORGE — coordination review','GEORGE – Koordinationsprüfung'));
      const ul=el(details,'ul');g.review_flags.forEach(x=>el(ul,'li',de?(review[x]??x):x));
      el(details,'p',t('No global release, physical action, observed result or operational corpus ingestion. No runtime connection.','Keine globale Freigabe, keine physische Aktion, keine beobachteten Ergebnisse und keine Übernahme in den operativen Entscheidungsbestand. Keine Laufzeitanbindung.'));
      const raw=el(details,'details');el(raw,'summary',t('Show unchanged input and provenance JSON','Unveränderte Eingaben und Herkunftsnachweise (JSON) anzeigen'));el(raw,'pre',JSON.stringify({reference:r,coordination:g},null,2));
    }
    select.addEventListener('change',render);render();
  } catch(_) {output.replaceChildren();el(output,'p',t('Reference data unavailable or inconsistent. No decision evaluated.','Referenzdaten nicht verfügbar oder inkonsistent. Keine Entscheidung bewertet.'));}
})();
