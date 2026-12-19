'use strict';
const UI=require('./i18n');
let offset = 0, recordsRequest = 0, reviewToken = '';
const $ = id => document.getElementById(id);
const flagLabels = {invalid_creation:'Creation date needs interpretation',invalid_closure:'Closure date needs interpretation',closed_without_valid_date:'Closed status without a valid closure date',nonclosed_with_closure_date:'Closure date present while status is not Closed',closure_before_creation:'Closure date precedes creation',missing_status:'Status not recorded'};
const flagLabel = code => flagLabels[code] || 'Record needs interpretation';
async function api(path, options) {
  const result = await fetch(path, options);
  if (!result.ok) { const body = await result.json().catch(() => ({})); throw new Error(typeof body.detail === 'string' ? body.detail : `Request failed (${result.status})`); }
  return result.json();
}
function text(tag, value) { const node = document.createElement(tag); UI.set(node,value); return node; }
function displayError(error) { UI.set($('error'),error.message); }
async function records() {
  const request = ++recordsRequest;
  const params = new URLSearchParams({status:$('status').value,q:$('query').value,flagged:$('flagged').checked,offset,limit:50});
  let body;
  try { body = await api('/api/records?' + params); }
  catch (error) {
    if (request !== recordsRequest) return;
    throw error;
  }
  if (request !== recordsRequest) return;
  const total = body.total;
  $('records').replaceChildren();
  body.records.forEach(row => {
    const tr = document.createElement('tr');
    [row.unique_key,row.created_date,row.closed_date || 'Not recorded',row.status || 'Not recorded',row.calendar_hours === null ? 'Excluded' : row.calendar_hours.toFixed(2)].forEach(value => tr.append(text('td',value)));
    const description = text('td','Not recorded');
    if(row.resolution_description){
      description.textContent=row.resolution_description;
      description.dir='auto';
    }
    if(row.review_flags.length) description.append(text('span',t=>row.review_flags.map(code=>t(flagLabel(code))).join('; ')));
    if(row.review_flags.length) description.lastChild.className='warning';
    tr.append(description); $('records').append(tr);
  });
  const start=body.offset+1,end=Math.min(body.offset+50,total);
  UI.set($('count'),(_,rtl)=>rtl?`مطابق ریکارڈ: ${total}`:`${total.toLocaleString()} matching ${total===1?'record':'records'}`);
  UI.set($('page'),total?(_,rtl)=>rtl?`${total} میں سے ${start} تا ${end}`:`${start}–${end} of ${total}`:'No matches');
  $('previous').disabled = offset === 0; $('next').disabled = offset+50 >= total;
}
async function history() {
  const entries = await api('/api/reviews'); $('history').replaceChildren();
  if(!entries.length) $('history').append(text('li','No local reviews yet.'));
  entries.forEach(entry => $('history').append(text('li',(t,rtl)=>{
    const labels={reviewed:'Reviewed',needs_followup:'Needs follow-up',dismissed:'Dismissed'};
    return `${entry.created_utc} · ${entry.request_id} · ${t(labels[entry.decision]||entry.decision)} · ${entry.note}`;
  })));
}
async function start() {
  let summary;
  try {
    summary = await api('/api/summary');
  } catch (error) {
    // The complaint portal works even when the optional snapshot is absent.
    UI.set($('notice'), error.message);
    return;
  }
  UI.set($('notice'),(_,rtl)=>rtl?
    `ریکارڈ حاصل کرنے کا وقت ${summary.retrieved_at_utc}۔ یہ سردیوں کے ایک مہینے کے اعداد ہیں۔ دورانیہ مرمت یا معاہدے کی تصدیق نہیں کرتا۔ نشاندہی کے بعد انسانی جائزہ ضروری ہے۔`:
    `Source retrieved ${summary.retrieved_at_utc}. ${summary.limitations}`);
  [['Records',summary.records],['Recorded Closed',summary.status_counts.Closed || 0],['Recorded Pending',summary.status_counts.Pending || 0],['Needs interpretation',summary.flagged_records]].forEach(([label,value])=>{
    const card=text('div','');card.className='metric';card.append(text('span',label),text('strong',value.toLocaleString()));$('metrics').append(card);
  });
  const max=Math.max(...Object.values(summary.daily_counts));
  $('chart').setAttribute('aria-label',Object.entries(summary.daily_counts).map(([d,c])=>`${d}: ${c}`).join('; '));
  Object.entries(summary.daily_counts).forEach(([day,count])=>{const bar=text('div','');bar.className='bar';bar.style.height=`${count/max*100}%`;UI.attribute(bar,'title',(_,rtl)=>`${day}: ${count} ${rtl?'درخواستیں':'requests'}`);bar.append(text('span',day.slice(-2)));$('chart').append(bar);});
  $('research-data').hidden = false;
  reviewToken=(await api('/api/session')).review_token;
  const queue=await api('/api/workflow/review-queue');
  queue.records.forEach(row=>{const option=text('option',t=>`${row.request_id}: ${row.flags.map(code=>t(flagLabel(code))).join('; ')}`);option.value=row.request_id;$('review-id').append(option);});
  $('review').querySelector('button').disabled=!queue.records.length;
  await Promise.all([records(),history()]);
}
$('filters').addEventListener('submit',event=>{event.preventDefault();offset=0;records().catch(displayError);});
$('previous').addEventListener('click',()=>{offset=Math.max(0,offset-50);records().catch(displayError);});
$('next').addEventListener('click',()=>{offset+=50;records().catch(displayError);});
$('review').addEventListener('submit',async event=>{event.preventDefault();try{await api('/api/reviews',{method:'POST',headers:{'Content-Type':'application/json','X-Review-Token':reviewToken},body:JSON.stringify({request_id:$('review-id').value,decision:$('decision').value,note:$('note').value})});UI.set($('saved'),'Saved locally. No agency action or external message was sent.');$('note').value='';await history();}catch(error){displayError(error);}});
start().catch(displayError);
