/* Read-only projection of CDD-001. No decision evaluation or execution. */
(() => {
  'use strict';
  const root = document.getElementById('cdd-001');
  if (!root) return;
  const status = root.querySelector('#cdd-status');
  const controls = root.querySelector('#cdd-controls');
  const scenarioSelect = root.querySelector('#cdd-scenario');
  const filter = root.querySelector('#cdd-filter');
  const content = root.querySelector('#cdd-content');
  const show = value => value == null ? 'Not available' : String(value);
  function el(parent, tag, value, cls) {
    const node = document.createElement(tag);
    if (value !== undefined) node.textContent = show(value);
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
    status.textContent = 'CDD unavailable: source data could not be loaded or displayed. No decision evaluated.';
  }
  function graph(parent, model, edges) {
    const wrap = el(parent, 'div', undefined, 'cdd-scroll');
    const ns = 'http://www.w3.org/2000/svg';
    function svgEl(p, tag, attrs, text) {
      const n = document.createElementNS(ns, tag);
      Object.entries(attrs).forEach(([k,v]) => n.setAttribute(k, v));
      if (text !== undefined) n.textContent = text;
      p.append(n); return n;
    }
    const kinds = ['lever','external','intermediate','outcome'];
    const colors = ['#7dd3fc','#fcd34d','#cbd5e1','#86efac'];
    const svg = svgEl(wrap,'svg',{viewBox:'0 0 1100 870',role:'img','aria-label':'Directed causal graph; full labels and relationship explanations follow below'});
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
  function render(model, scenario) {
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
    const gov=panel(content,'Governance and observed execution');
    fields(gov,{'Governance status':scenario.governance.status,'Evaluated decision':scenario.governance.decision,'Decision Object':scenario.governance.decision_object_ref,'Audit Trace':scenario.governance.trace_ref,'Actual handover':scenario.handover.status,'Handover time':scenario.handover.at});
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
  Promise.all([load('docs/cdd_001/model.json'),load('docs/cdd_001/scenarios.json')]).then(([model,scenarios])=>{
    if(model.mode!=='explanatory_only'||!Array.isArray(scenarios)||!scenarios.length) throw Error('Unexpected CDD data');
    scenarios.forEach(s=>option(scenarioSelect,s.id,`${s.id} — ${s.states[s.states.length-1].condition}`));
    option(filter,'all','All relationships');
    [...new Set(model.edges.map(e=>e.status))].sort().forEach(s=>option(filter,s,s));
    const update=()=>{try {render(model,scenarios.find(s=>s.id===scenarioSelect.value)); status.textContent='Synthetic CDD loaded. No decision evaluated.';} catch(error){fail();}};
    scenarioSelect.addEventListener('change',update); filter.addEventListener('change',update);
    controls.hidden=false; update();
  }).catch(fail);
})();
