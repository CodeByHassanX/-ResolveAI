/* Shared resident/staff behavior; each screen initializes only its own controls. */
'use strict';
const UI=require('./i18n');
const el=id=>document.getElementById(id);
const on=(id,event,handler)=>{const target=el(id);if(target)target.addEventListener(event,handler);};
let sessionToken='',staffKey='',selected=null,staffOffset=0,staffEpoch=0,queueRequest=0,selectionEpoch=0,trackingEpoch=0;
const transitions={'Submitted':['In review'],'In review':['In progress','Resolved'],'In progress':['In review','Resolved'],'Resolved':['In review']};
const node=(tag,value,className)=>{const n=document.createElement(tag);if(value!==undefined)UI.set(n,value);if(className)n.className=className;return n;};
function fail(error){if(el('demo-error'))UI.set(el('demo-error'),error.message);}
const sessionReady=el('complaint-form')||el('track-form')||el('staff-login')||el('signup-form')
 ? fetch('/api/session').then(async response=>{if(!response.ok)throw new Error('Could not start a local session. Refresh and try again.');sessionToken=(await response.json()).review_token;}).catch(error=>{fail(error);throw error;})
 : Promise.resolve();
// Keep an early session failure visible without an unhandled rejection.
sessionReady.catch(()=>{});
async function call(url,body,staff=false){
 if(body)await sessionReady;
 const headers={'Content-Type':'application/json'};
 if(body)headers['X-Review-Token']=sessionToken;
 if(staff)headers['X-Demo-Staff-Key']=staffKey;
 const response=await fetch(url,{method:body?'POST':'GET',headers,body:body?JSON.stringify(body):undefined});
 const result=await response.json();
 if(!response.ok){
  const error=new Error(typeof result.detail==='string'?result.detail:'Please check the form values and try again.');
  error.status=response.status;
  throw error;
 }
 if(body&&el('demo-error'))el('demo-error').textContent='';
 return result;
}
on('signup-form','submit',async event=>{
 event.preventDefault();
 const form=event.target,button=form.querySelector('button'),password=el('signup-password');
 if(button.disabled)return;
 el('signup-result').textContent='';
 // HTML maxlength truncates pasted input and counts UTF-16 units. Match Python's code points.
 const length=Array.from(password.value).length;
 if(length<15||length>128||!password.value.trim()){
  UI.set(el('demo-error'),'Use 15 to 128 characters.');
  password.focus();
  return;
 }
 button.disabled=true;
 try{
  await call('/api/auth/register',{email:el('signup-email').value,password:password.value});
  form.reset();
  UI.set(el('signup-result'),'Request received. You can still submit complaints as a guest.');
 }catch(error){
  const message=error.status===422?'Check the email and password.':
    error.status===429?'Please try again later.':'Registration is unavailable. You can continue as a guest.';
  UI.set(el('demo-error'),message);
 }finally{
  password.value='';
  button.disabled=false;
 }
});
function statusPill(status){const suffix={'In review':'review','In progress':'progress','Resolved':'resolved'}[status]||'submitted';return node('span',status,'status-pill status-'+suffix);}
function original(tag,value,className){
 const element=node(tag,undefined,className);
 element.textContent=value;
 element.dir='auto';
 return element;
}
function complaintPlace(record,t=x=>x){return [t(record.city),t(record.demo_area),record.location||t('No fictional landmark provided')].filter(Boolean).join(' · ');}
function syncPilot(){if(el('lahore-context'))el('lahore-context').hidden=el('category').value!=='Non Collection of Waste';}
on('category','change',syncPilot);syncPilot();
function eventTime(value){
 const time=node('time'),date=new Date(value);
 time.dateTime=value;
 UI.set(time,(_,rtl)=>Number.isNaN(date.getTime())?value:
  date.toLocaleString(rtl?'ur-PK':'en',{dateStyle:'medium',timeStyle:'short'})+(rtl?' · مقامی وقت':' · local time'));
 return time;
}
function timeline(events,assignment=false){
 const list=node('ol',undefined,'timeline');
 events.forEach((event,index)=>{
  const item=node('li');
  const heading=assignment?(t,rtl)=>[t(event.previous_team||'Unassigned'),t(event.assigned_team||'Unassigned')].join(rtl?' ← ':' → '):event.status;
  const initial=index===0&&(assignment?!event.assigned_team&&!event.previous_team:event.status==='Submitted');
  item.append(node('strong',heading),eventTime(event.created_utc),initial?node('p',event.note):original('p',event.note));
  list.append(item);
 });
 return list;
}
function assignmentHistory(box,record){
 const team=node('div',undefined,'team-summary'),text=node('div');text.append(node('p','ASSIGNED DEMO TEAM'),node('h3',record.assigned_team||'Unassigned'));team.append(text);box.append(team);
 box.append(node('h3','Assignment history','timeline-heading'));
 if(record.assignment_history?.length)box.append(timeline(record.assignment_history,true));else box.append(node('p','No assignment changes recorded.','field-hint'));
}
function recordHeader(record){const header=node('div',undefined,'record-header');header.append(statusPill(record.status),original('h2',record.title),node('p',record.tracking_number,'tracking-code'));return header;}
function reviewHistory(box,record){
 const reviews=record.review_history||[];
 if(!reviews.length)return;
 box.append(node('h3','Review request history','timeline-heading'));
 for(const review of [...reviews].reverse()){
  const card=node('section',undefined,'review-card');
  const prior=review.resolution_id!==record.resolution_id||!['Resolved','In review'].includes(record.status)||
   (review.outcome==='Not reopened'&&record.status!=='Resolved');
  let heading='Pending review — the complaint is still marked Resolved';
  if(review.outcome==='Not reopened')heading='Not reopened — read the staff explanation';
  if(review.outcome==='Reopened')heading='Reopened — staff are reviewing it again';
  if(prior&&review.decided_utc)heading='Past decision · '+review.outcome;
  card.append(node('h3',heading));
  const events=[
   {status:'Original resolution',note:review.resolution_note,created_utc:review.resolved_utc},
   {status:'Pending review · Resident explanation',note:review.note,created_utc:review.created_utc}
  ];
  if(review.decided_utc)events.push({status:review.outcome+' · Staff explanation',note:review.decision_note,created_utc:review.decided_utc});
  card.append(timeline(events));box.append(card);
 }
}
function reviewForm(record){
 const card=node('details',undefined,'review-card');
 const form=node('form'),label=node('label','What problem remains?'),note=node('textarea');
 note.dir='auto';note.required=true;note.minLength=20;note.maxLength=1000;note.autocomplete='off';
 const button=node('button','Request staff review'),error=node('p','','error-message');
 button.type='submit';error.setAttribute('role','alert');
 label.append(note,node('span','20–1,000 characters. Use fictional details only. Leave out personal information, keys and tracking numbers.','field-hint'));
 form.append(label,error,button);
 card.append(node('summary','Problem still exists'),node('p','Ask demo staff to review this resolution. Your complaint stays Resolved until staff reopen it. No authority is contacted. Anyone with the tracking number can read your explanation.'),form);
 let retryToken;
 const epoch=trackingEpoch;
 form.addEventListener('submit',async event=>{
  event.preventDefault();
  if(button.disabled||epoch!==trackingEpoch)return;
  const text=note.value.trim();
  if(text.length<20||text.length>1000){UI.set(error,'Enter 20–1,000 characters after trimming spaces.');note.focus();return;}
  button.disabled=true;error.textContent='';
  try{
   retryToken??=Array.from(crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,'0')).join('');
   const updated=await call('/api/demo/review-requests',{tracking_number:record.tracking_number,
    expected_version:record.version,resolution_id:record.resolution_id,note:text,retry_token:retryToken});
   if(epoch!==trackingEpoch)return;
   showTracking(updated,true);
  }catch(err){
   if(epoch!==trackingEpoch)return;
   const uncertain=!err.status||err.status>=500;
   UI.set(error,t=>t(err.message)+(uncertain?' '+t('Retry with the same explanation or select Check status to refresh.') :''));
  }finally{button.disabled=false;}
 });
 return card;
}
function showTracking(record,saved=false){
 const box=el('tracking-result');if(!box)return;
 box.replaceChildren(recordHeader(record),original('p',record.description,'record-description'),node('p',t=>complaintPlace(record,t),'place-line'));
 if(saved){
  const message=node('p','Review request saved. Use this tracking number to check the outcome.','saved-message');
  message.tabIndex=-1;message.setAttribute('role','status');box.append(message);message.focus();
 }
 if(record.can_request_review)box.append(reviewForm(record));
 reviewHistory(box,record);
 box.append(node('h3','Progress history','timeline-heading'),timeline(record.history));assignmentHistory(box,record);
}
on('tracking','input',()=>{
 trackingEpoch++;
 el('tracking-result').replaceChildren(node('div','Enter your tracking number and select Check status.','empty-state'));
 if(el('demo-error'))el('demo-error').textContent='';
});
async function track(){
 const number=el('tracking').value.trim().toUpperCase(),choice=++trackingEpoch;
 const current=()=>choice===trackingEpoch&&number===el('tracking').value.trim().toUpperCase();
 el('tracking-result').replaceChildren(node('p','Looking up your report…','field-hint'));
 try{const record=await call('/api/demo/track',{tracking_number:number});if(current())showTracking(record);}
 catch(error){if(!current())return;el('tracking-result').replaceChildren(node('div','No report to show. Check your tracking number and try again.','empty-state'));throw error;}
}
on('track-form','submit',async event=>{event.preventDefault();const button=event.target.querySelector('button');button.disabled=true;try{await track();}catch(error){fail(error);}finally{button.disabled=false;}});
on('complaint-form','submit',async event=>{
 event.preventDefault();const button=event.target.querySelector('button');button.disabled=true;
 try{
  const record=await call('/api/demo/complaints',{title:el('title').value,category:el('category').value,description:el('description').value,location:el('location').value});
  const box=el('receipt'),label=node('label','Your private tracking number'),input=node('input');input.dir='ltr';input.value=record.tracking_number;input.readOnly=true;label.append(input);
  const link=node('a','Open complaint tracking →');link.href='/demo/track';
  box.replaceChildren(node('h3','Your demo complaint is saved.'),node('p','Save this number before leaving. Paste it on the tracking page to follow updates.'),label,statusPill(record.status),node('p',t=>complaintPlace(record,t)),link);box.hidden=false;
  event.target.reset();syncPilot();box.focus();
 }catch(error){fail(error);}finally{button.disabled=false;}
});
function clearSelection(){
 selectionEpoch++;selected=null;
 for(const id of ['status-form','assignment-form','decision-form','selected-detail'])if(el(id))el(id).hidden=true;
 if(el('selection-empty'))el('selection-empty').hidden=false;
 if(el('assignment-history'))el('assignment-history').replaceChildren();
 if(el('selected-detail'))el('selected-detail').replaceChildren();
 for(const id of ['status-note','assignment-note','decision-note','decision','selected-tracking','assignment-tracking','assigned-team','new-status'])if(el(id))el(id).value='';
}
function queueMessage(title,description){const box=el('queue-empty');if(!box)return;box.hidden=false;box.replaceChildren(node('h3',title),node('p',description));}
function clearAnalytics(){
 if(!el('analytics'))return;
 el('analytics').hidden=true;
 for(const id of ['analytics-cards','intake-bars','team-bars'])el(id).replaceChildren();
}
function drawBars(id,values,daily){
 const container=el(id);
 const peak=Math.max(...Object.values(values));
 if(!peak){
  container.append(node('p',daily?'No new complaints in this period.':'No open complaints.','field-hint'));
  return;
 }
 for(const [name,count] of Object.entries(values)){
  const label=daily?(_,rtl)=>new Date(name+'T00:00:00Z').toLocaleDateString(rtl?'ur-PK':'en-GB',
   {timeZone:'UTC',day:'numeric',month:'short'}):name;
  const row=node('div',undefined,'analytics-bar');
  const bar=node('progress');
  bar.max=peak;bar.value=count;bar.setAttribute('aria-hidden','true');
  row.append(node('span',label),bar,node('strong',String(count)));
  container.append(row);
 }
}
function renderAnalytics(data,pending){
 if(!el('analytics')||!data)return;
 const counts=data.status_counts;
 const stages=t=>['Submitted','In review','In progress'].map(key=>t(key)+' '+counts[key]).join(' · ');
 const metrics=[
  ['Total complaints',data.total,'All categories'],
  ['Open complaints',data.open,stages],
  ['Resolved',counts.Resolved,'Current status'],
  ['Awaiting staff review',pending,'Still marked resolved']
 ];
 for(const [label,count,hint] of metrics){
  const card=node('div',undefined,'analytics-card');
  card.append(node('span',label),node('strong',String(count)),node('small',hint));
  el('analytics-cards').append(card);
 }
 drawBars('intake-bars',data.daily_submissions_utc,true);
 drawBars('team-bars',data.open_by_team,false);
 el('analytics').hidden=false;
}
async function loadStaff(){
 // A fast page change can return to the same offset while the first read is in flight.
 const request=++queueRequest;
 clearAnalytics();
 clearSelection();const epoch=staffEpoch,page=staffOffset,unassigned=Boolean(el('unassigned-only').checked);
 const pending=Boolean(el('pending-only')?.checked);
 const stale=()=>request!==queueRequest||epoch!==staffEpoch||page!==staffOffset||
  unassigned!==Boolean(el('unassigned-only').checked)||pending!==Boolean(el('pending-only')?.checked);
 let result;
 try{
  result=await call(`/api/demo/staff/complaints?offset=${page}&limit=25&unassigned_only=${unassigned}&pending_only=${pending}`,null,true);
 }catch(error){
  if(stale())return;
  throw error;
 }
 if(stale())return;
 if(el('demo-error'))el('demo-error').textContent='';
 // If a change removed the final row on a later filtered page, return to the last valid page.
 if(page>0&&page>=result.total){staffOffset=Math.max(0,Math.floor((result.total-1)/25)*25);return loadStaff();}
 renderAnalytics(result.analytics,result.pending_count);
 if(el('pending-count')){
  el('pending-count').hidden=false;
  UI.set(el('pending-count'),(_,rtl)=>rtl?`تمام ٹیموں کی زیرِ التوا درخواستیں: ${result.pending_count}`:`${result.pending_count} pending across all teams`);
 }
 const filter=pending?(unassigned?' · Pending review AND unassigned':' · Pending review'):(unassigned?' · Unassigned':'');
 const urFilter=pending?(unassigned?' · نظرثانی باقی ہے اور ٹیم مقرر نہیں':' · نظرثانی باقی ہے'):(unassigned?' · ٹیم مقرر نہیں':'');
 UI.set(el('staff-count'),(_,rtl)=>rtl?`ڈیمو شکایات: ${result.total}${urFilter}`:`${result.total} local demo complaints${filter}`);el('staff-records').replaceChildren();
 result.records.forEach(record=>{
  const row=node('tr'),code=node('td',record.tracking_number),detail=node('td');detail.append(original('strong',record.title),original('p',record.description));
  const place=node('td',t=>`${t(record.category)} · ${complaintPlace(record,t)}`),status=node('td');status.append(statusPill(record.status));
  if(record.pending_review)status.append(node('span','Pending review','review-badge'));
  const team=node('td',record.assigned_team||'Unassigned'),action=node('td'),button=node('button','Select');button.type='button';button.addEventListener('click',()=>selectComplaint(record).catch(fail));action.append(button);
  [code,detail,place,status,team,action].forEach((cell,index)=>{UI.attribute(cell,'data-label',['Tracking number','Details','Category / location','Status','Team','Action'][index]);row.append(cell);});el('staff-records').append(row);
 });
 if(el('queue-empty'))el('queue-empty').hidden=result.records.length>0;
 if(!result.records.length&&pending)queueMessage('No matching review requests.',unassigned?'Clear Unassigned only to include reports with a team.':'There are no pending requests.');
 else if(!result.records.length)queueMessage(unassigned?'No unassigned complaints.':'Your queue is clear.',unassigned?'All matching reports have a team, or no reports have been submitted.':'New local demo reports will appear here.');
 el('staff-prev').disabled=staffOffset===0;el('staff-next').disabled=staffOffset+25>=result.total;
 if(el('staff-page-info'))UI.set(el('staff-page-info'),result.total?(_,rtl)=>rtl?
  `${result.total} میں سے ${page+1} تا ${Math.min(page+25,result.total)}`:
  `${page+1}–${Math.min(page+25,result.total)} of ${result.total}`:'0 records');
}
async function selectComplaint(record){
 clearSelection();const epoch=staffEpoch,choice=selectionEpoch;
 const detail=await call('/api/demo/track',{tracking_number:record.tracking_number});
 if(epoch!==staffEpoch||choice!==selectionEpoch||!staffKey)return;
 selected=detail;el('status-form').hidden=false;el('assignment-form').hidden=false;
 if(el('selection-empty'))el('selection-empty').hidden=true;
 if(el('selected-detail')){el('selected-detail').hidden=false;el('selected-detail').replaceChildren(recordHeader(detail),original('p',detail.description,'record-description'),node('p',t=>complaintPlace(detail,t),'place-line'));
  reviewHistory(el('selected-detail'),detail);
  el('selected-detail').append(node('h3','Progress history','timeline-heading'),timeline(detail.history));
 }
 if(el('decision-form'))el('decision-form').hidden=!detail.pending_review;
 if(el('reopen-hint'))el('reopen-hint').hidden=!detail.pending_review;
 el('selected-tracking').value=detail.tracking_number;el('assignment-tracking').value=detail.tracking_number;el('assigned-team').value=detail.assigned_team||'';el('new-status').replaceChildren();
 transitions[detail.status].forEach(status=>{const option=node('option',status);option.value=status;el('new-status').append(option);});assignmentHistory(el('assignment-history'),detail);
 if(el('staff-saved'))el('staff-saved').textContent='';
 if(el('selected-detail'))el('selected-detail').focus();
}
function lockStaff(){
 clearAnalytics();
 staffEpoch++;staffKey='';clearSelection();if(!el('staff-login'))return;
 if(el('pending-count')){el('pending-count').hidden=true;el('pending-count').textContent='';}
 el('staff-key').value='';el('staff-records').replaceChildren();UI.set(el('staff-count'),'Staff workspace locked.');el('staff-saved').textContent='';el('staff-prev').disabled=true;el('staff-next').disabled=true;
 if(el('staff-page-info'))UI.set(el('staff-page-info'),'No page loaded');queueMessage('Your queue is private.','Unlock the workspace to review local demo complaints.');
}
on('staff-lock','click',lockStaff);
on('staff-login','submit',async event=>{event.preventDefault();const key=el('staff-key').value;lockStaff();staffKey=key;staffOffset=0;try{await loadStaff();}catch(error){lockStaff();fail(error);}});
on('staff-prev','click',()=>{if(!staffKey)return;staffOffset=Math.max(0,staffOffset-25);loadStaff().catch(fail);});
on('staff-next','click',()=>{if(!staffKey)return;staffOffset+=25;loadStaff().catch(fail);});
function filterQueue(){
 staffEpoch++;staffOffset=0;clearSelection();el('staff-records').replaceChildren();
 if(staffKey)loadStaff().catch(fail);
}
on('unassigned-only','change',filterQueue);
on('pending-only','change',()=>{
 if(el('pending-only').checked)el('unassigned-only').checked=false;
 filterQueue();
});
async function refreshAfterFailure(error){
 const epoch=staffEpoch;
 await loadStaff().catch(()=>{});
 if(epoch===staffEpoch)fail(error);
}
function updateTracked(record){if(el('tracking')&&el('tracking').value.trim().toUpperCase()===record.tracking_number)showTracking(record);}
async function saveStaff(event,action){
 event.preventDefault();
 if(!selected)return;
 const epoch=staffEpoch,choice=selectionEpoch;
 const button=event.target.querySelector('button');
 if(button.disabled)return;
 const noteId={assignment:'assignment-note',status:'status-note','review-decision':'decision-note'}[action];
 const body={tracking_number:selected.tracking_number,expected_version:selected.version,note:el(noteId).value};
 if(action==='review-decision'){
  body.outcome=el('decision').value;
  body.resolution_id=selected.resolution_id;
 }else if(action==='assignment'){
  body.assigned_team=el('assigned-team').value||null;
 }else{
  body.status=el('new-status').value;
 }
 button.disabled=true;
 try{
  const updated=await call('/api/demo/staff/'+action,body,true);
  // A delayed save must not discard work on another report or restore a locked view.
  if(epoch!==staffEpoch||choice!==selectionEpoch||!staffKey)return;
  const messages={
   'review-decision':`Review saved · ${body.outcome}. Complaint status · ${updated.status}.`,
   assignment:`Saved demo assignment: ${updated.assigned_team||'Unassigned'}. Reselect the complaint for another update.`,
   status:`Saved local demo status: ${updated.status}. Reselect the complaint for another update.`
  };
  UI.set(el('staff-saved'),(t,rtl)=>rtl?{
   'review-decision':`فیصلہ محفوظ ہوگیا · ${t(body.outcome)}۔ شکایت کی حالت · ${t(updated.status)}۔`,
   assignment:`ٹیم محفوظ ہوگئی · ${t(updated.assigned_team||'Unassigned')}۔ مزید تبدیلی کے لیے شکایت دوبارہ منتخب کریں۔`,
   status:`حالت محفوظ ہوگئی · ${t(updated.status)}۔ مزید تبدیلی کے لیے شکایت دوبارہ منتخب کریں۔`
  }[action]:messages[action]);
  updateTracked(updated);
  // The write succeeded. A failed follow-up read must not suggest resubmission.
  try{await loadStaff();}
  catch{
   if(epoch===staffEpoch&&staffKey)fail(new Error('The queue could not refresh. Reload it before making another change.'));
  }
 }catch(error){
  if(epoch===staffEpoch&&choice===selectionEpoch&&staffKey)await refreshAfterFailure(error);
 }finally{button.disabled=false;}
}
on('decision-form','submit',event=>saveStaff(event,'review-decision'));
on('assignment-form','submit',event=>saveStaff(event,'assignment'));
on('status-form','submit',event=>saveStaff(event,'status'));
if(el('staff-login')){
 lockStaff();
 // Clear sensitive state before the browser can cache a page for Back/Forward.
 if(typeof window!=='undefined')window.addEventListener('pagehide',lockStaff);
}
