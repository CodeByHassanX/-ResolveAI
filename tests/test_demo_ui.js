// Minimal DOM/fetch stubs: regression checks for browser-state handling, not visual tests.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
function harness(fetchResult){
 const elements=new Map();
 const make=()=>({value:'',textContent:'',children:[],addEventListener(name,handler){(this.listeners??={})[name]=handler;},replaceChildren(...nodes){this.children=nodes;},append(){},querySelector(){return make();}});
 const get=id=>{if(!elements.has(id))elements.set(id,make());return elements.get(id);};
 const context=vm.createContext({document:{getElementById:get,createElement:make},fetch:async (url,options)=>url==='/api/session'?{ok:true,json:async()=>({review_token:'synthetic-session'})}:fetchResult(url,options)});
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

test('Lahore context follows category and never relabels generic complaints',()=>{
 const {context,get}=harness(()=>{});
 get('category').value='Non Collection of Waste';
 vm.runInContext('syncPilot()',context);
 assert.equal(get('lahore-context').hidden,false);
 get('category').value='Pothole';
 vm.runInContext('syncPilot()',context);
 assert.equal(get('lahore-context').hidden,true);
 assert.equal(vm.runInContext("complaintPlace({location:'Fictional park'})",context),'Fictional park');
 assert.equal(vm.runInContext("complaintPlace({city:'Lahore',demo_area:'Fictional Lahore Demo Area',location:''})",context),
  'Lahore · Fictional Lahore Demo Area · No fictional landmark provided');
});
test('failed tracking lookup removes the previous complaint result',async()=>{
 const {context,get}=harness(async()=>({ok:false,json:async()=>({detail:'Demo complaint not found.'})}));
 get('tracking').value='DEMO-'+'0'.repeat(24);
 get('tracking-result').children=['previous fictional complaint'];
 await assert.rejects(vm.runInContext('track()',context),/not found/);
 assert.equal(get('tracking-result').children.length,0);
});

test('tracking form accepts lowercase and copied whitespace before normalized lookup',async()=>{
 const html=fs.readFileSync(path.join(__dirname,'../web/demo.html'),'utf8');
 const pattern=html.match(/id="tracking"[^>]*pattern="([^"]+)"/)[1];
 const tracking='DEMO-'+'A'.repeat(24);
 const pasted='  '+tracking.toLowerCase()+'  ';
 assert.match(pasted,new RegExp('^(?:'+pattern+')$','v'));
 for(const invalid of ['DEMO-wrong','DEMO-'+'G'.repeat(24),'DEMO-'+'A'.repeat(23),tracking+'A']){
  assert.doesNotMatch(invalid,new RegExp('^(?:'+pattern+')$','v'));
 }
 let sent;
 const {context,get}=harness(async(url,options)=>{
  sent=JSON.parse(options.body);
  return {ok:true,json:async()=>({title:'Fictional test',status:'Submitted',history:[],assignment_history:[]})};
 });
 get('tracking').value=pasted;
 await vm.runInContext('track()',context);
 assert.equal(sent.tracking_number,tracking);
});

test('queue refresh preserves a rejected update explanation',async()=>{
 const {context,get}=harness(async()=>({ok:true,json:async()=>({total:0,records:[]})}));
 await vm.runInContext("refreshAfterFailure(new Error('This complaint changed. Reload before assigning.'))",context);
 assert.match(get('demo-error').textContent,/This complaint changed/);
 assert.equal(get('assignment-form').hidden,true);
});

test('late selection cannot reopen assignment controls after locking',async()=>{
 let resolve;
 const pending=new Promise(done=>{resolve=done;});
 const {context,get}=harness(()=>pending);
 const request=vm.runInContext("staffKey='synthetic-staff'; selectComplaint({tracking_number:'DEMO-'+ 'A'.repeat(24)})",context);
 vm.runInContext('lockStaff()',context);
 resolve({ok:true,json:async()=>({status:'Submitted',history:[],assignment_history:[]})});
 await request;
 assert.equal(get('assignment-form').hidden,true);
 assert.equal(get('status-form').hidden,true);
});

test('late unfiltered queue cannot replace the filtered queue',async()=>{
 let resolve;
 const pending=new Promise(done=>{resolve=done;});
 const {context,get}=harness(url=>url.includes('unassigned_only=true')
  ? Promise.resolve({ok:true,json:async()=>({total:2,records:[]})}) : pending);
 const request=vm.runInContext("staffKey='synthetic-staff'; loadStaff()",context);
 get('unassigned-only').checked=true;
 await vm.runInContext('loadStaff()',context);
 resolve({ok:true,json:async()=>({total:10,records:[]})});
 await request;
 assert.equal(get('staff-count').textContent,'2 local demo complaints');
});


test('staff saves refresh tracking even with lowercase and copied spaces',async()=>{
 const number='DEMO-'+'B'.repeat(24);
 const updated={tracking_number:number,title:'Fictional Lahore update',status:'In review',
  city:'Lahore',demo_area:'Fictional Lahore Demo Area',assigned_team:'Waste Collection Demo Team',
  history:[],assignment_history:[]};
 const {context,get}=harness(async url=>({ok:true,json:async()=>url.includes('/staff/complaints')
  ? {total:0,records:[]} : updated}));
 get('tracking').value='  '+number.toLowerCase()+'  ';
 for(const form of ['assignment-form','status-form']){
  vm.runInContext('selected='+JSON.stringify({...updated,version:1}),context);
  get('tracking-result').replaceChildren();
  const button={disabled:false};
  await get(form).listeners.submit({preventDefault(){},target:{querySelector(){return button;}}});
  assert.equal(get('tracking-result').children[0].textContent,'Fictional Lahore update — In review');
  assert.equal(button.disabled,false);
 }
});
