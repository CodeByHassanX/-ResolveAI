// Minimal DOM/fetch stubs: regression checks for browser-state handling, not visual tests.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
function harness(fetchResult){
 const elements=new Map();
 const make=()=>({value:'',textContent:'',children:[],addEventListener(){},replaceChildren(...nodes){this.children=nodes;},append(){},querySelector(){return make();}});
 const get=id=>{if(!elements.has(id))elements.set(id,make());return elements.get(id);};
 const context=vm.createContext({document:{getElementById:get,createElement:make},fetch:async url=>url==='/api/session'?{ok:true,json:async()=>({review_token:'synthetic-session'})}:fetchResult(url)});
 vm.runInContext(fs.readFileSync(path.join(__dirname,'../web/demo.js'),'utf8'),context);
 return {context,get};
}
test('late staff response cannot repopulate a locked workspace',async()=>{
 let resolve;
 const pending=new Promise(done=>{resolve=done;});
 const {context,get}=harness(()=>pending);
 const request=vm.runInContext("staffKey='synthetic-staff'; loadStaff()",context);
 vm.runInContext('lockStaff()',context);
 resolve({ok:true,json:async()=>({total:1,records:[]})});
 await request;
 assert.equal(get('staff-count').textContent,'Staff workspace locked.');
 assert.equal(get('staff-records').children.length,0);
 assert.equal(get('staff-next').disabled,true);
});
test('failed tracking lookup removes the previous complaint result',async()=>{
 const {context,get}=harness(async()=>({ok:false,json:async()=>({detail:'Demo complaint not found.'})}));
 get('tracking').value='DEMO-'+'0'.repeat(24);
 get('tracking-result').children=['previous fictional complaint'];
 await assert.rejects(vm.runInContext('track()',context),/not found/);
 assert.equal(get('tracking-result').children.length,0);
});
