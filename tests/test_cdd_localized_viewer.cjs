/* Lightweight DOM test of both presentation languages; no browser required. */
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto').webcrypto;
class El {
 constructor(tag){this.tagName=tag;this.children=[];this.handlers={};this.textContent='';this.dataset={};this.value='';this.hidden=true;this.attrs={};}
 append(n){this.children.push(n);if(this.tagName==='select'&&this.children.length===1)this.firstOption=n;}
 replaceChildren(){this.children=[];}
 setAttribute(k,v){this.attrs[k]=v;}
 addEventListener(k,fn){this.handlers[k]=fn;}
 get value(){return this._value||this.firstOption?this._value||this.firstOption.value:'';}
 set value(v){this._value=v;}
 get text(){return this.textContent+' '+this.children.map(n=>n.text).join(' ');}
 find(fn){return [ ...(fn(this)?[this]:[]), ...this.children.flatMap(n=>n.find(fn))];}
}
async function run(lang) {
 const ids=Object.fromEntries(['cdd-status','cdd-controls','cdd-scenario','cdd-filter','cdd-content'].map(id=>[id,new El(id.includes('scenario')||id.includes('filter')?'select':'div')]));
 const root={querySelector:s=>ids[s.slice(1)]};
 const doc={documentElement:{lang},getElementById:()=>root,createElement:t=>new El(t),createElementNS:(_,t)=>new El(t)};
 const ctx={document:doc,crypto,Uint8Array,TextDecoder,fetch:async path=>{const b=fs.readFileSync(path);return {ok:true,json:async()=>JSON.parse(b),arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}}};
 vm.runInNewContext(fs.readFileSync('assets/cdd-001.js','utf8'),ctx);
 for(let i=0;i<100 && ids['cdd-controls'].hidden;i++) await new Promise(r=>setTimeout(r,5));
 assert.equal(ids['cdd-controls'].hidden,false);
 const selector=ids['cdd-scenario'], content=ids['cdd-content'];
 for(const [scenario,verdict] of Object.entries({S01:'ALLOW',S02:'BLOCK',S03:'HOLD'})){
  selector.value=scenario;selector.handlers.change();
  assert.equal(content.find(e=>e.tagName==='h4'&&e.dataset.status)[0].dataset.status,verdict);
  if(lang==='de') assert.match(content.text,/Synthetisches Ergebnis: (Freigeben|Sperren|Zurückhalten)/);
  if(scenario==='S03'){
   const sel=content.find(e=>e.id==='cdd-simulation-case')[0];
   for(const [id,v] of Object.entries({'SIM-01':'HOLD','SIM-02':'HOLD','SIM-03':'ALLOW','SIM-04':'BLOCK'})){
    sel.value=id;sel.handlers.change();
    const results=content.find(e=>e.className==='cdd-simulation-comparison')[0].find(e=>e.tagName==='h4');
    assert.deepEqual(results.map(x=>x.dataset.status),['HOLD',v]);
   }
   if(lang==='de') assert.match(content.text,/Alle Prüfumfänge prüfen/);
  }
  assert.equal(content.find(e=>e.className==='cdd-edge').length,30);
 }
 const filter=ids['cdd-filter'];
 for(const [status,count] of Object.entries({documented:2,unresolved:2,assumed:26,all:30})){
  filter.value=status;filter.handlers.change();
  assert.equal(content.find(e=>e.className==='cdd-edge').length,count);
 }
}
(async()=>{for(const lang of ['en','de'])await run(lang);console.log('CDD viewer: EN/DE, 3 scenarios, 4 paths, 4 filters; original decision codes preserved');})().catch(err=>{console.error(err);process.exit(1);});
