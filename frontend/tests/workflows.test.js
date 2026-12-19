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
 const context=vm.createContext({crypto:require('node:crypto').webcrypto,document:{getElementById:get,createElement:make},fetch:async (url,options)=>url==='/api/session'?{ok:true,json:async()=>({review_token:'synthetic-session'})}:fetchResult(url,options)});
 installLanguage(context);
 vm.runInContext(fs.readFileSync(path.join(__dirname,'../lib/demo.js'),'utf8'),context);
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
 const html=fs.readFileSync(path.join(__dirname,'../pages/demo/track.jsx'),'utf8');
 const pattern=html.match(/pattern=\{String\.raw`([^`]+)`\}/)[1];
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
 for(const file of ['index.jsx','demo/submit.jsx','demo/track.jsx','demo/staff.jsx']){
  const html=fs.readFileSync(path.join(__dirname,'../pages',file),'utf8');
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

test('lost response keeps the same retry token and disables submit during the request',async()=>{
 const requests=[];
 const {context,get}=harness(async(url,options)=>{
  assert.equal(url,'/api/demo/review-requests');
  requests.push(JSON.parse(options.body));
  if(requests.length===1)throw new Error('Connection interrupted');
  return {ok:true,json:async()=>({status:'Resolved',history:[],review_history:[]})};
 });
 const card=vm.runInContext("reviewForm({tracking_number:'synthetic',version:4,resolution_id:7})",context);
 const form=card.children.at(-1),[label,error,button]=form.children;
 label.children[0].value='Fictional bags remain at the park.';
 const send=()=>form.listeners.submit({preventDefault(){}});
 const first=send();
 assert.equal(button.disabled,true);
 await send();await first;
 assert.match(error.textContent,/Retry/);
 assert.equal(button.disabled,false);
 await send();
 assert.equal(requests.length,2);
 assert.match(requests[0].retry_token,/^[a-f0-9]{32}$/);
 assert.deepEqual(requests[1],requests[0]);
 assert.match(get('tracking-result').children[3].textContent,/saved/);
});

test('a past reopening does not describe a newer resolution as under review',()=>{
 const {context,get}=harness(()=>{});
 vm.runInContext(`showTracking({status:'Resolved',resolution_id:9,history:[],can_request_review:true,
  review_history:[{outcome:'Reopened',resolution_id:4,decided_utc:'2026-01-01T00:00:00Z',
   note:'<b>Fictional text</b>',decision_note:'Fictional reply'}]})`,context);
 const display=JSON.stringify(get('tracking-result').children);
 assert.match(display,/Past decision · Reopened/);
 assert.doesNotMatch(display,/staff are reviewing it again/);
 assert.match(display,/Problem still exists/);
 assert.match(display,/Pending review · Resident explanation/);
 assert.match(display,/local time/);
});

test('pending filter clears unassigned first and locking removes private details',async()=>{
 const requests=[];
 const {context,get}=harness(async url=>{
  requests.push(url);
  return {ok:true,json:async()=>({total:0,pending_count:2,records:[]})};
 });
 vm.runInContext("staffKey='synthetic'",context);
 get('unassigned-only').checked=true;
 get('pending-only').checked=true;
 get('pending-only').listeners.change();
 assert.equal(get('unassigned-only').checked,false);
 assert.match(requests[0],/unassigned_only=false&pending_only=true/);
 get('unassigned-only').checked=true;
 await vm.runInContext('loadStaff()',context);
 assert.match(get('staff-count').textContent,/AND unassigned/);
 assert.match(get('pending-count').textContent,/2 pending/);
 get('selected-detail').append('private demo');
 get('decision-note').value='private draft';
 vm.runInContext('lockStaff()',context);
 assert.equal(get('decision-note').value,'');
 assert.equal(get('selected-detail').children.length,0);
 assert.equal(get('pending-count').textContent,'');
});

function submitDecision(context,get){
 vm.runInContext("staffKey='synthetic';selected={tracking_number:'first',version:4,resolution_id:9}",context);
 get('decision').value='Not reopened';
 get('decision-note').value='Fictional team checked the gate.';
 const button={disabled:false};
 return get('decision-form').listeners.submit({preventDefault(){},target:{querySelector(){return button;}}});
}

test('a saved decision remains confirmed when the queue refresh fails',async()=>{
 const calls=[];
 const {context,get}=harness(async(url,options)=>{
  calls.push(url);
  if(url.includes('/staff/complaints'))throw new Error('Interrupted refresh');
  assert.equal(url,'/api/demo/staff/review-decision');
  assert.equal(options.headers['X-Demo-Staff-Key'],'synthetic');
  assert.equal(JSON.parse(options.body).resolution_id,9);
  return {ok:true,json:async()=>({status:'Resolved'})};
 });
 await submitDecision(context,get);
 assert.equal(calls.length,2);
 assert.match(get('staff-saved').textContent,/Review saved.*Not reopened/);
 assert.match(get('demo-error').textContent,/queue could not refresh/);
 assert.equal(get('decision-form').hidden,true);
});

test('a late decision cannot erase a newer selection or its draft',async()=>{
 let finish;
 const pending=new Promise(resolve=>{finish=resolve;});
 const {context,get}=harness(url=>url.endsWith('/review-decision')?pending:
  Promise.resolve({ok:true,json:async()=>({tracking_number:'second',status:'Resolved',history:[],pending_review:true})}));
 const saving=submitDecision(context,get);
 await vm.runInContext("selectComplaint({tracking_number:'second'})",context);
 get('decision-note').value='A different fictional report.';
 finish({ok:true,json:async()=>({status:'Resolved'})});
 await saving;
 assert.equal(get('selected-tracking').value,'second');
 assert.equal(get('decision-note').value,'A different fictional report.');
 assert.equal(get('decision-form').hidden,false);
});

test('a definite review conflict does not suggest retrying the same submission',async()=>{
 const {context}=harness(async()=>({ok:false,status:409,json:async()=>({detail:'A request already exists for this resolution.'})}));
 const card=vm.runInContext("reviewForm({tracking_number:'synthetic',version:4,resolution_id:7})",context);
 const form=card.children.at(-1);
 form.children[0].children[0].value='Fictional bags remain at the park.';
 await form.listeners.submit({preventDefault(){}});
 assert.equal(form.children[1].textContent,'A request already exists for this resolution.');
});

// Supply just the DOM surface used by the language switcher. Dynamic labels
// and authored text use different bindings. User input must survive both.
function languagePage(saved,blocked=false){
 const title={nodeValue:' Submit a complaint '};
 const summary={firstChild:{}};
 const original={nodeValue:'Resolved'};
 const input={value:'فرضی گلی'};
 const option={textContent:'Pothole'};
 const buttons=['en','ur'].map(language=>({
  dataset:{language},addEventListener(event,callback){this.click=callback;},
  setAttribute(name,value){this[name]=value;}
 }));
 const root={querySelectorAll(selector){
  if(selector==='[data-language]')return buttons;
  if(selector==='option:not([value])')return [option];
  return [];
 }};
 const document={documentElement:root,querySelectorAll:root.querySelectorAll,createTreeWalker(_,filter){
  const nodes=filter?[title]:[title,summary.firstChild,original,input];
  return {nextNode(){return this.currentNode=nodes.shift();}};
 }};
 const writes=[];
 const localStorage={getItem(){if(blocked)throw Error();return saved;},
  setItem(key,value){if(blocked)throw Error();writes.push([key,value]);}};
 const context=vm.createContext({document,localStorage,NodeFilter:{SHOW_TEXT:4},summary});
 installLanguage(context);
 vm.runInContext("UI.set(summary,'Problem still exists')",context);
 return {title,root,buttons,summary,original,input,option,writes,context};
}

test('switching direction preserves drafts, original notes and stable option values',()=>{
 const {title,root,buttons,summary,original,input,option,writes}=languagePage('en');
 buttons[1].click();
 assert.deepEqual([root.lang,root.dir],['ur','rtl']);
 assert.equal(buttons[1]['aria-pressed'],'true');
 assert.equal(title.nodeValue,' شکایت درج کریں ');
 assert.equal(summary.firstChild.nodeValue,'مسئلہ ابھی تک موجود ہے');
 assert.equal(original.nodeValue,'Resolved');
 assert.equal(input.value,'فرضی گلی');
 assert.equal(option.value,'Pothole');
 buttons[0].click();
 assert.equal(title.nodeValue,' Submit a complaint ');
 assert.equal(summary.firstChild.nodeValue,'Problem still exists');
 assert.deepEqual([root.lang,root.dir],['en','ltr']);
 assert.deepEqual(writes,[['resolveai.language','ur'],['resolveai.language','en']]);
});

test('Urdu persists when available and switching still works with browser storage blocked',()=>{
 const page=languagePage('ur');
 assert.equal(page.root.dir,'rtl');
 assert.equal(page.title.nodeValue,' شکایت درج کریں ');
 const blocked=languagePage(null,true);
 assert.equal(blocked.root.dir,'ltr');
 blocked.buttons[1].click();
 assert.equal(blocked.root.dir,'rtl');
 assert.equal(blocked.writes.length,0);
});

const dashboardFixture={total:3,open:2,status_counts:{Submitted:1,'In progress':1,'In review':0,Resolved:1},
 open_by_team:{Unassigned:1,'Road Maintenance':1},daily_submissions_utc:{'2025-01-01':0,'2025-01-02':3}};
test('staff analytics use all reports and are cleared when locked',async()=>{
 const {context,get}=harness(async()=>({ok:true,json:async()=>({
  total:0,records:[],pending_count:1,analytics:dashboardFixture
 })}));
 await vm.runInContext("staffKey='synthetic';loadStaff()",context);
 assert.equal(get('analytics').hidden,false);
 assert.deepEqual(get('analytics-cards').children.map(c=>c.children[1].textContent),['3','2','1','1']);
 assert.equal(get('team-bars').children.length,2);
 assert.equal(get('intake-bars').children[0].children[1].value,0);
 assert.equal(get('intake-bars').children[1].children[1].max,3);
 vm.runInContext('lockStaff()',context);
 assert.equal(get('analytics').hidden,true);
 for(const id of ['team-bars','intake-bars','analytics-cards'])assert.equal(get(id).children.length,0);
});

test('a late queue response cannot restore staff analytics',async()=>{
 let finish;
 const response=new Promise(resolve=>{finish=resolve;});
 const {context,get}=harness(()=>response);
 const request=vm.runInContext("staffKey='synthetic';loadStaff()",context);
 vm.runInContext('lockStaff()',context);
 finish({ok:true,json:async()=>({total:0,records:[],pending_count:1,analytics:dashboardFixture})});
 await request;
 assert.equal(get('analytics').hidden,true);
 assert.equal(get('analytics-cards').children.length,0);
});

test('overlapping queue refreshes keep only the latest dashboard and count',async()=>{
 let release;
 const older=new Promise(resolve=>{release=resolve;});
 let calls=0;
 const response=total=>({ok:true,json:async()=>({
  total,records:[],pending_count:0,analytics:{...dashboardFixture,total}
 })});
 const {context,get}=harness(()=>++calls===1?older:response(3));
 const slow=vm.runInContext("staffKey='synthetic';loadStaff()",context);
 await vm.runInContext('loadStaff()',context);
 release(response(2));
 await slow;
 assert.equal(get('analytics-cards').children.length,4);
 assert.equal(get('analytics-cards').children[0].children[1].textContent,'3');
 assert.equal(get('staff-count').textContent,'3 local demo complaints');
 assert.equal(get('intake-bars').children.length,2);
});

test('Urdu distinguishes the closure timestamp from status and labels staff analytics',()=>{
 const {context}=languagePage('ur');
 const translate=label=>vm.runInContext("UI.set(summary,"+JSON.stringify(label)+");summary.textContent",context);
 assert.equal(translate('Closed at'),'بند ہونے کا وقت');
 assert.notEqual(translate('Closed'),translate('Closed at'));
 for(const key of ['Total complaints','Open complaints','Resolved','Awaiting staff review',
                   'New complaints · 7 days (UTC)','Open complaints by team']){
  assert.match(translate(key),/[؀-ۿ]/);
 }
});

test('research filters retain the newer result when a previous response arrives late',async()=>{
 const {context,get}=harness(()=>{},new Set(['filters','previous','next','review','status','query','flagged','records','count','page']));
 context.URLSearchParams=URLSearchParams;
 let complete;
 const older=new Promise(resolve=>{complete=resolve;});
 const response=total=>({ok:true,json:async()=>({total,offset:0,records:[]})});
 context.fetch=url=>{
  if(url==='/api/summary')return new Promise(()=>{});
  return url.includes('flagged=true')?response(1):older;
 };
 const research=fs.readFileSync(path.join(__dirname,'../lib/research.js'),'utf8');
 vm.runInContext('(function(){'+research+';globalThis.records=records;})()',context);
 const slow=vm.runInContext('records()',context);
 get('flagged').checked=true;
 await vm.runInContext('records()',context);
 complete(response(75));
 await slow;
 assert.equal(get('count').textContent,'1 matching record');
 assert.equal(get('page').textContent,'1–1 of 1');
 assert.equal(get('next').disabled,true);
});

function installLanguage(context){
 const source=fs.readFileSync(path.join(__dirname,'../lib/i18n.js'),'utf8');
 const ui=vm.runInContext('(function(){const module={exports:{}};'+source+';return module.exports;})()',context);
 context.UI=ui;
 context.require=name=>{assert.equal(name,'./i18n');return ui;};
}
