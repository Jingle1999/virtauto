/* Lightweight DOM-contract checks without browser dependencies; run from repo root. */
const assert=require('node:assert/strict'), fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto').webcrypto;
class El {
 constructor(tag){this.tagName=tag;this.children=[];this.value='0';this.handlers={};this.textContent='';}
 append(...n){this.children.push(...n);}
 replaceChildren(...n){this.children=n;}
 setAttribute(){}
 addEventListener(name,fn){this.handlers[name]=fn;}
 get text(){return this.textContent+' '+this.children.map(n=>n.text).join(' ');}
 find(tag){if(this.tagName===tag)return this;for(const c of this.children){const found=c.find(tag);if(found)return found;}}
 querySelector(){return this.children[0];}
}
async function run(lang,mutation){
 const output=new El('div'), root=new El('section');root.append(output);
 const context={document:{documentElement:{lang},getElementById:()=>root,createElement:t=>new El(t)},crypto,TextDecoder,Uint8Array,
   fetch:async path=>{let b=fs.readFileSync(path);if(mutation&&path.includes('iddt_001/reference.json'))b=Buffer.from('{}');return {ok:true,arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)};}};
 await vm.runInNewContext(fs.readFileSync('assets/iddt-001.js','utf8'),context);
 return output;
}
(async()=>{
 for(const lang of ['en','de']){
  const o=await run(lang,false), sel=o.find('select');assert.equal(sel.children.length,5);
  for(let i=0;i<5;i++){sel.value=String(i);sel.handlers.change();assert.match(o.text,/HOLD|BLOCK/);}
  sel.value='4';sel.handlers.change();assert.match(o.text,lang==='de'?/Wiederanlauf und Materialversorgung koordinieren/:/RESTART_AND_SUPPLY_COORDINATION_REQUIRED/);
  const bad=await run(lang,true);assert.equal(bad.find('select'),undefined);
  assert.match(bad.text,lang==='de'?/Keine Entscheidung bewertet/:/No decision evaluated/);
 }
 console.log('IDDT viewer: DE/EN, 5 cases each, tampered sources rejected');
})().catch(err=>{console.error(err);process.exit(1);});
