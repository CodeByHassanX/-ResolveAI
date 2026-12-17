'use strict';
const el=id=>document.getElementById(id);
let sessionToken='',staffKey='',selected=null,staffOffset=0,staffEpoch=0;
const transitions={'Submitted':['In review'],'In review':['In progress','Resolved'],'In progress':['In review','Resolved'],'Resolved':['In review']};
const node=(tag,value)=>{const n=document.createElement(tag);n.textContent=value;return n;};
function fail(error){el('demo-error').textContent=error.message;}
async function call(url,body,staff=false){const headers={'Content-Type':'application/json'};if(body)headers['X-Review-Token']=sessionToken;if(staff)headers['X-Demo-Staff-Key']=staffKey;const response=await fetch(url,{method:body?'POST':'GET',headers,body:body?JSON.stringify(body):undefined});const result=await response.json();if(!response.ok)throw new Error(typeof result.detail==='string'?result.detail:'Please check the form values and try again.');el('demo-error').textContent='';return result;}
function showTracking(record){const box=el('tracking-result');box.replaceChildren(node('h3',`${record.title} — ${record.status}`),node('p',`Local demo · ${record.tracking_number}`),node('p',record.description));const list=document.createElement('ol');record.history.forEach(e=>list.append(node('li',`${e.created_utc} · ${e.status} · ${e.note}`)));box.append(list);}
async function track(){const number=el('tracking').value.trim().toUpperCase();el('tracking-result').replaceChildren();const record=await call('/api/demo/track',{tracking_number:number});if(number===el('tracking').value.trim().toUpperCase())showTracking(record);}
el('complaint-form').addEventListener('submit',async event=>{event.preventDefault();const button=event.target.querySelector('button');button.disabled=true;try{const record=await call('/api/demo/complaints',{title:el('title').value,category:el('category').value,description:el('description').value,location:el('location').value});el('receipt').replaceChildren(node('h3','Saved in the local demo'),node('p',`Your tracking number: ${record.tracking_number}`),node('p','Save this number before leaving the page. No authority was contacted.'));el('tracking').value=record.tracking_number;showTracking(record);event.target.reset();}catch(error){fail(error);}finally{button.disabled=false;}});
el('track-form').addEventListener('submit',event=>{event.preventDefault();track().catch(fail);});
async function loadStaff(){
 const epoch=staffEpoch,page=staffOffset;
 const result=await call(`/api/demo/staff/complaints?offset=${page}&limit=25`,null,true);
 if(epoch!==staffEpoch||page!==staffOffset)return;
 el('staff-count').textContent=`${result.total} local demo complaints`;el('staff-records').replaceChildren();
 result.records.forEach(record=>{const tr=document.createElement('tr');tr.append(node('td',record.tracking_number),node('td',`${record.title}: ${record.description}`),node('td',`${record.category} · ${record.location||'No location provided'}`),node('td',record.status));const td=document.createElement('td'),button=node('button','Select');button.type='button';button.addEventListener('click',()=>{selected=record;el('status-form').hidden=false;el('selected-tracking').value=record.tracking_number;el('new-status').replaceChildren();transitions[record.status].forEach(status=>{const option=node('option',status);option.value=status;el('new-status').append(option);});});td.append(button);tr.append(td);el('staff-records').append(tr);});
 el('staff-prev').disabled=staffOffset===0;el('staff-next').disabled=staffOffset+25>=result.total;
}
function lockStaff(){staffEpoch++;staffKey='';selected=null;el('staff-key').value='';el('staff-records').replaceChildren();el('status-form').hidden=true;el('status-note').value='';el('staff-count').textContent='Staff workspace locked.';el('staff-saved').textContent='';el('staff-prev').disabled=true;el('staff-next').disabled=true;}
el('staff-lock').addEventListener('click',lockStaff);
el('staff-login').addEventListener('submit',async event=>{event.preventDefault();const key=el('staff-key').value;lockStaff();staffKey=key;staffOffset=0;try{await loadStaff();}catch(error){lockStaff();fail(error);}});
el('staff-prev').addEventListener('click',()=>{staffOffset=Math.max(0,staffOffset-25);loadStaff().catch(fail);});
el('staff-next').addEventListener('click',()=>{staffOffset+=25;loadStaff().catch(fail);});
el('status-form').addEventListener('submit',async event=>{event.preventDefault();if(!selected)return;const button=event.target.querySelector('button');button.disabled=true;try{const updated=await call('/api/demo/staff/status',{tracking_number:selected.tracking_number,status:el('new-status').value,note:el('status-note').value,expected_version:selected.version},true);el('staff-saved').textContent=`Saved local demo status: ${updated.status}`;el('status-form').hidden=true;el('status-note').value='';selected=null;await loadStaff();if(el('tracking').value===updated.tracking_number)showTracking(updated);}catch(error){selected=null;el('status-form').hidden=true;fail(error);await loadStaff().catch(fail);}finally{button.disabled=false;}});
lockStaff();
call('/api/session').then(data=>{sessionToken=data.review_token;}).catch(fail);
