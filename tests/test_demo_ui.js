// Minimal DOM/fetch stubs: regression checks for browser-state handling, not visual tests.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
function harness(fetchResult,allowedIds=null){
 const elements=new Map();
 const make=()=>({value:'',textContent:'',children:[],addEventListener(name,handler){(this.listeners??={})[name]=handler;},replaceChildren(...nodes){this.children=nodes;},append(...nodes){this.children.push(...nodes);},setAttribute(name,value){this[name]=value;},focus(){},querySelector(){return make();}});
 const get=id=>{if(allowedIds&&!allowedIds.has(id))return null;if(!elements.has(id))elements.set(id,make());return elements.get(id);};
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
 assert.equal(get('tracking-result').children[0].textContent,'No report to show. Check your tracking number and try again.');
});

test('tracking form accepts lowercase and copied whitespace before normalized lookup',async()=>{
 const html=fs.readFileSync(path.join(__dirname,'../web/track.html'),'utf8');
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
 assert.equal(get('staff-count').textContent,'2 local demo complaints · Unassigned');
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
  vm.runInContext("staffKey='synthetic-staff';selected="+JSON.stringify({...updated,version:1}),context);
  get('tracking-result').replaceChildren();
  const button={disabled:false};
  await get(form).listeners.submit({preventDefault(){},target:{querySelector(){return button;}}});
  assert.equal(get('tracking-result').children[0].children[1].textContent,'Fictional Lahore update');
  assert.equal(button.disabled,false);
 }
});


test('separate screens initialize with only their own DOM controls',async()=>{
 for(const file of ['demo.html','submit.html','track.html','staff.html']){
  const html=fs.readFileSync(path.join(__dirname,'../web',file),'utf8');
  const ids=new Set([...html.matchAll(/id="([^"]+)"/g)].map(match=>match[1]));
  const {context}=harness(async()=>({ok:true,json:async()=>({total:0,records:[]})}),ids);
  await vm.runInContext('sessionReady',context);
 }
});


test('pending staff save cannot restore content after locking',async()=>{
 let resolve,started;
 const pending=new Promise(done=>{resolve=done;});
 const sent=new Promise(done=>{started=done;});
 const {context,get}=harness(()=>{started();return pending;});
 vm.runInContext("staffKey='synthetic-staff';selected={tracking_number:'DEMO-'+ 'C'.repeat(24),version:1}",context);
 const button={disabled:false};
 const request=get('status-form').listeners.submit({preventDefault(){},target:{querySelector(){return button;}}});
 await sent;
 vm.runInContext('lockStaff()',context);
 resolve({ok:true,json:async()=>({status:'In review'})});
 await request;
 assert.equal(get('staff-saved').textContent,'');
 assert.equal(get('staff-count').textContent,'Staff workspace locked.');
 assert.equal(get('status-form').hidden,true);
 assert.equal(button.disabled,false);
});

test('staff queue returns from an emptied last page to a valid page',async()=>{
 const urls=[];
 const {context,get}=harness(async url=>{
  urls.push(url);
  return {ok:true,json:async()=>({total:1,records:url.includes('offset=25')?[]:[{
   tracking_number:'DEMO-'+'D'.repeat(24),title:'Fictional report',description:'Fictional data only.',
   category:'Other',status:'Submitted',assigned_team:null
  }]})};
 });
 await vm.runInContext("staffKey='synthetic-staff';staffOffset=25;loadStaff()",context);
 assert.equal(urls.length,2);
 assert.match(urls[1],/offset=0/);
 assert.equal(get('staff-page-info').textContent,'1–1 of 1');
 assert.equal(get('staff-records').children.length,1);
});


test('changing tracking input dismisses a pending lookup and its late error',async()=>{
 let resolve,started;
 const pending=new Promise(done=>{resolve=done;});
 const sent=new Promise(done=>{started=done;});
 const {context,get}=harness(()=>{started();return pending;});
 get('tracking').value='DEMO-'+'E'.repeat(24);
 const request=vm.runInContext('track()',context);
 await sent;
 get('tracking').value='DEMO-'+'F'.repeat(24);
 get('tracking').listeners.input();
 resolve({ok:false,json:async()=>({detail:'Old lookup failed.'})});
 await request;
 assert.equal(get('tracking-result').children[0].textContent,'Enter your tracking number and select Check status.');
 assert.equal(get('demo-error').textContent,'');
});
