/* Read-only synthetic world model viewer. No decision evaluation. */
(async function () {
  const root = document.getElementById('wm-001');
  if (!root) return;
  const de = document.documentElement.lang === 'de';
  const t = (en, german) => de ? german : en;
  const target = root.querySelector('[data-wm-content]');
  const el = (tag, text, parent) => { const n = document.createElement(tag); n.textContent = text; parent.append(n); return n; };
  try {
    const response = await fetch('docs/wm_001/reference.json');
    if (!response.ok) throw Error('fetch');
    const {model, snapshots} = await response.json();
    if (model.id !== 'WM-001' || model.version !== '0.1.0' || model.synthetic !== true || model.authorization !== false || !snapshots.length || snapshots.some(x => x.snapshot.synthetic !== true || x.snapshot.authorization !== false || x.snapshot.model_version !== model.version)) throw Error('invalid reference');
    target.replaceChildren();
    const flow = el('ol','',target); flow.className='wm-flow';
    model.stations.forEach(s => el('li',s[de?'de':'en'],flow));
    const bindings = el('p',t('Planned domain bindings: ','Geplante Modellanbindungen: ')+model.bindings.map(b=>b.id+' → '+b.entities.join(', ')).join(' | '),target);
    const label = el('label',t('Synthetic snapshot: ','Synthetischer Zustand: '),target);
    const select = el('select','',label);
    snapshots.forEach((x,i)=>{const o=el('option',x.snapshot.id,select);o.value=String(i);});
    const details=el('div','',target); details.setAttribute('aria-live','polite');
    function render(){
      const x=snapshots[Number(select.value)], s=x.snapshot;
      details.replaceChildren();
      const dl=el('dl','',details);dl.className='wm-state';
      const rows=[['line_state',t('Line state','Linienzustand')],['buffer_complete_sets',t('Complete component sets','Vollständige Bauteilsätze')],['inspection_summary',t('Illustrative inspection summary','Illustrativer Prüfstatus')],['restart_notice_min',t('Assumed restart notice (min)','Angenommene Wiederanlaufvorwarnzeit (min)')],['aux_state',t('Auxiliary state','Hilfsanlagenzustand')]];
      const translations={STOPPED:'Stillstand',RUNNING:'Produktion',PASS:'Bestanden',FAIL:'Nicht bestanden',READY:'Bereit'};
      rows.forEach(([key,name])=>{const e=s[key];const card=el('div','',dl);el('dt',name,card);el('dd',e.value===null?t('Unknown','Unbekannt'):String(de?(translations[e.value]??e.value):e.value)+' · '+t('Assumed','Angenommen'),card);});
      el('p',t('Capacity: ','Kapazität: ')+s.buffer_capacity_sets+' '+t('sets (synthetic)','Sätze (synthetisch)'),details);
      const count=s.buffer_complete_sets.value, capacity=s.buffer_capacity_sets;
      const meter=el('div','',details);meter.className='wm-buffer';meter.setAttribute('role','img');meter.setAttribute('aria-label',t('Buffer: ','Puffer: ')+(count===null?t('Unknown','Unbekannt'):count+'/'+capacity));
      for(let i=0;i<capacity;i++){const cell=el('span','',meter);cell.className=count===null?'unknown':i<count?'filled':'';}
      const raw=el('details','',details);el('summary',t('Show snapshot and content hash','Zustand und Inhaltshash anzeigen'),raw);el('pre',JSON.stringify(x,null,2),raw);
    }
    select.addEventListener('change',render);render();
  } catch (_) {target.replaceChildren();el('p',t('Reference data unavailable. No evaluation performed.','Referenzdaten nicht verfügbar. Keine Bewertung durchgeführt.'),target);}
})();
