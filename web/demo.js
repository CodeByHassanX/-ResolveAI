/* Shared resident/staff behavior; each screen initializes only its own controls. */
'use strict';
const el=id=>document.getElementById(id);
const on=(id,event,handler)=>{const target=el(id);if(target)target.addEventListener(event,handler);};
let sessionToken='',staffKey='',selected=null,staffOffset=0,staffEpoch=0,selectionEpoch=0,trackingEpoch=0;
const transitions={'Submitted':['In review'],'In review':['In progress','Resolved'],'In progress':['In review','Resolved'],'Resolved':['In review']};
const node=(tag,value,className)=>{const n=document.createElement(tag);if(value!==undefined)n.textContent=value;if(className)n.className=className;return n;};
function fail(error){if(el('demo-error'))el('demo-error').textContent=error.message;}
const sessionReady=el('complaint-form')||el('track-form')||el('staff-login')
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
 if(!response.ok)throw new Error(typeof result.detail==='string'?result.detail:'Please check the form values and try again.');
 if(el('demo-error'))el('demo-error').textContent='';
 return result;
}
function statusPill(status){const suffix={'In review':'review','In progress':'progress','Resolved':'resolved'}[status]||'submitted';return node('span',status,'status-pill status-'+suffix);}
function complaintPlace(record){return [record.city,record.demo_area,record.location||'No fictional landmark provided'].filter(Boolean).join(' · ');}
function syncPilot(){if(el('lahore-context'))el('lahore-context').hidden=el('category').value!=='Non Collection of Waste';}
on('category','change',syncPilot);syncPilot();
function eventTime(value){const time=node('time');time.dateTime=value;const date=new Date(value);time.textContent=Number.isNaN(date.getTime())?value:date.toLocaleString(undefined,{dateStyle:'medium',timeStyle:'short'});return time;}
function timeline(events,assignment=false){
 const list=node('ol',undefined,'timeline');
 events.forEach(event=>{const item=node('li');item.append(node('strong',assignment?`${event.previous_team||'Unassigned'} → ${event.assigned_team||'Unassigned'}`:event.status),eventTime(event.created_utc),node('p',event.note));list.append(item);});
 return list;
}
function assignmentHistory(box,record){
 const team=node('div',undefined,'team-summary'),text=node('div');text.append(node('p','ASSIGNED DEMO TEAM'),node('h3',record.assigned_team||'Unassigned'));team.append(text);box.append(team);
 box.append(node('h3','Assignment history','timeline-heading'));
 if(record.assignment_history?.length)box.append(timeline(record.assignment_history,true));else box.append(node('p','No assignment changes recorded.','field-hint'));
}
function recordHeader(record){const header=node('div',undefined,'record-header');header.append(statusPill(record.status),node('h2',record.title),node('p',record.tracking_number,'tracking-code'));return header;}
function showTracking(record){
 const box=el('tracking-result');if(!box)return;
 box.replaceChildren(recordHeader(record),node('p',record.description,'record-description'),node('p',complaintPlace(record),'place-line'),node('h3','Progress history','timeline-heading'),timeline(record.history));assignmentHistory(box,record);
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
  const box=el('receipt'),label=node('label','Your private tracking number'),input=node('input');input.value=record.tracking_number;input.readOnly=true;label.append(input);
  const link=node('a','Open complaint tracking →');link.href='/demo/track';
  box.replaceChildren(node('h3','Your demo complaint is saved.'),node('p','Save this number before leaving. Paste it on the tracking page to follow updates.'),label,statusPill(record.status),node('p',complaintPlace(record)),link);box.hidden=false;
  event.target.reset();syncPilot();box.focus();
 }catch(error){fail(error);}finally{button.disabled=false;}
});
function clearSelection(){
 selectionEpoch++;selected=null;
 for(const id of ['status-form','assignment-form','selected-detail'])if(el(id))el(id).hidden=true;
 if(el('selection-empty'))el('selection-empty').hidden=false;
 if(el('assignment-history'))el('assignment-history').replaceChildren();
 for(const id of ['status-note','assignment-note'])if(el(id))el(id).value='';
}
function queueMessage(title,description){const box=el('queue-empty');if(!box)return;box.hidden=false;box.replaceChildren(node('h3',title),node('p',description));}
async function loadStaff(){
 clearSelection();const epoch=staffEpoch,page=staffOffset,unassigned=Boolean(el('unassigned-only').checked);
 const result=await call(`/api/demo/staff/complaints?offset=${page}&limit=25&unassigned_only=${unassigned}`,null,true);
 if(epoch!==staffEpoch||page!==staffOffset||unassigned!==Boolean(el('unassigned-only').checked))return;
 // If a change removed the final row on a later filtered page, return to the last valid page.
 if(page>0&&page>=result.total){staffOffset=Math.max(0,Math.floor((result.total-1)/25)*25);return loadStaff();}
 el('staff-count').textContent=`${result.total} local demo complaints${unassigned?' · Unassigned':''}`;el('staff-records').replaceChildren();
 result.records.forEach(record=>{
  const row=node('tr'),code=node('td',record.tracking_number),detail=node('td');detail.append(node('strong',record.title),node('p',record.description));
  const place=node('td',`${record.category} · ${complaintPlace(record)}`),status=node('td');status.append(statusPill(record.status));
  const team=node('td',record.assigned_team||'Unassigned'),action=node('td'),button=node('button','Select');button.type='button';button.addEventListener('click',()=>selectComplaint(record).catch(fail));action.append(button);
  [code,detail,place,status,team,action].forEach((cell,index)=>{cell.setAttribute('data-label',['Tracking number','Details','Category / location','Status','Team','Action'][index]);row.append(cell);});el('staff-records').append(row);
 });
 if(el('queue-empty'))el('queue-empty').hidden=result.records.length>0;
 if(!result.records.length)queueMessage(unassigned?'No unassigned complaints.':'Your queue is clear.',unassigned?'All matching reports have a team, or no reports have been submitted.':'New local demo reports will appear here.');
 el('staff-prev').disabled=staffOffset===0;el('staff-next').disabled=staffOffset+25>=result.total;
 if(el('staff-page-info'))el('staff-page-info').textContent=result.total?`${page+1}–${Math.min(page+25,result.total)} of ${result.total}`:'0 records';
}
async function selectComplaint(record){
 clearSelection();const epoch=staffEpoch,choice=selectionEpoch;
 const detail=await call('/api/demo/track',{tracking_number:record.tracking_number});
 if(epoch!==staffEpoch||choice!==selectionEpoch||!staffKey)return;
 selected=detail;el('status-form').hidden=false;el('assignment-form').hidden=false;
 if(el('selection-empty'))el('selection-empty').hidden=true;
 if(el('selected-detail')){el('selected-detail').hidden=false;el('selected-detail').replaceChildren(recordHeader(detail),node('p',detail.description,'record-description'),node('p',complaintPlace(detail),'place-line'),node('h3','Progress history','timeline-heading'),timeline(detail.history));}
 el('selected-tracking').value=detail.tracking_number;el('assignment-tracking').value=detail.tracking_number;el('assigned-team').value=detail.assigned_team||'';el('new-status').replaceChildren();
 transitions[detail.status].forEach(status=>{const option=node('option',status);option.value=status;el('new-status').append(option);});assignmentHistory(el('assignment-history'),detail);
 if(el('staff-saved'))el('staff-saved').textContent='';
 if(el('selected-detail'))el('selected-detail').focus();
}
function lockStaff(){
 staffEpoch++;staffKey='';clearSelection();if(!el('staff-login'))return;
 el('staff-key').value='';el('staff-records').replaceChildren();el('staff-count').textContent='Staff workspace locked.';el('staff-saved').textContent='';el('staff-prev').disabled=true;el('staff-next').disabled=true;
 if(el('staff-page-info'))el('staff-page-info').textContent='No page loaded';queueMessage('Your queue is private.','Unlock the workspace to review local demo complaints.');
}
on('staff-lock','click',lockStaff);
on('staff-login','submit',async event=>{event.preventDefault();const key=el('staff-key').value;lockStaff();staffKey=key;staffOffset=0;try{await loadStaff();}catch(error){lockStaff();fail(error);}});
on('staff-prev','click',()=>{if(!staffKey)return;staffOffset=Math.max(0,staffOffset-25);loadStaff().catch(fail);});
on('staff-next','click',()=>{if(!staffKey)return;staffOffset+=25;loadStaff().catch(fail);});
on('unassigned-only','change',()=>{staffEpoch++;staffOffset=0;clearSelection();el('staff-records').replaceChildren();if(staffKey)loadStaff().catch(fail);});
async function refreshAfterFailure(error){await loadStaff().catch(()=>{});fail(error);}
function updateTracked(record){if(el('tracking')&&el('tracking').value.trim().toUpperCase()===record.tracking_number)showTracking(record);}
async function saveStaff(event,assignment){
 event.preventDefault();if(!selected)return;
 const button=event.target.querySelector('button'),epoch=staffEpoch;button.disabled=true;
 const body={tracking_number:selected.tracking_number,expected_version:selected.version,note:el(assignment?'assignment-note':'status-note').value};
 if(assignment)body.assigned_team=el('assigned-team').value||null;else body.status=el('new-status').value;
 try{
  const updated=await call('/api/demo/staff/'+(assignment?'assignment':'status'),body,true);
  if(epoch!==staffEpoch||!staffKey)return;
  await loadStaff();if(epoch!==staffEpoch||!staffKey)return;
  el('staff-saved').textContent=assignment?`Saved demo assignment: ${updated.assigned_team||'Unassigned'}. Reselect the complaint for another update.`:`Saved local demo status: ${updated.status}. Reselect the complaint for another update.`;updateTracked(updated);
 }catch(error){if(epoch===staffEpoch&&staffKey)await refreshAfterFailure(error);}finally{button.disabled=false;}
}
on('assignment-form','submit',event=>saveStaff(event,true));on('status-form','submit',event=>saveStaff(event,false));
if(el('staff-login'))lockStaff();
