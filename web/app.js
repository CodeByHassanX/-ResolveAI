'use strict';
let offset = 0, total = 0, reviewToken = '';
const $ = id => document.getElementById(id);
const flagLabels = {invalid_creation:'Creation date needs interpretation',invalid_closure:'Closure date needs interpretation',closed_without_valid_date:'Closed status without a valid closure date',nonclosed_with_closure_date:'Closure date present while status is not Closed',closure_before_creation:'Closure date precedes creation',missing_status:'Status not recorded'};
const flagLabel = code => flagLabels[code] || 'Record needs interpretation';
async function api(path, options) {
  const result = await fetch(path, options);
  if (!result.ok) { const body = await result.json().catch(() => ({})); throw new Error(typeof body.detail === 'string' ? body.detail : `Request failed (${result.status})`); }
  return result.json();
}
function text(tag, value) { const node = document.createElement(tag); node.textContent = value; return node; }
function displayError(error) { $('error').textContent = error.message; }
async function records() {
  const params = new URLSearchParams({status:$('status').value,q:$('query').value,flagged:$('flagged').checked,offset,limit:50});
  const body = await api('/api/records?' + params);
  total = body.total;
  $('records').replaceChildren();
  body.records.forEach(row => {
    const tr = document.createElement('tr');
    [row.unique_key,row.created_date,row.closed_date || 'Not recorded',row.status || 'Not recorded',row.calendar_hours === null ? 'Excluded' : row.calendar_hours.toFixed(2)].forEach(value => tr.append(text('td',value)));
    const description = text('td',row.resolution_description || 'Not recorded');
    if(row.review_flags.length) description.append(text('span',row.review_flags.map(flagLabel).join('; ')));
    if(row.review_flags.length) description.lastChild.className='warning';
    tr.append(description); $('records').append(tr);
  });
  $('count').textContent = `${total.toLocaleString()} matching records`;
  $('page').textContent = total ? `${offset+1}–${Math.min(offset+50,total)} of ${total}` : 'No matches';
  $('previous').disabled = offset === 0; $('next').disabled = offset+50 >= total;
}
async function history() {
  const entries = await api('/api/reviews'); $('history').replaceChildren();
  if(!entries.length) $('history').append(text('li','No local reviews yet.'));
  entries.forEach(entry => $('history').append(text('li',`${entry.created_utc} · ${entry.request_id} · ${entry.decision} · ${entry.note}`)));
}
async function start() {
  const summary = await api('/api/summary');
  $('notice').textContent = `Source retrieved ${summary.retrieved_at_utc}. ${summary.limitations}`;
  [['Records',summary.records],['Recorded Closed',summary.status_counts.Closed || 0],['Recorded Pending',summary.status_counts.Pending || 0],['Needs interpretation',summary.flagged_records]].forEach(([label,value])=>{
    const card=text('div','');card.className='metric';card.append(text('span',label),text('strong',value.toLocaleString()));$('metrics').append(card);
  });
  const max=Math.max(...Object.values(summary.daily_counts));
  $('chart').setAttribute('aria-label',Object.entries(summary.daily_counts).map(([d,c])=>`${d}: ${c}`).join('; '));
  Object.entries(summary.daily_counts).forEach(([day,count])=>{const bar=text('div','');bar.className='bar';bar.style.height=`${count/max*100}%`;bar.title=`${day}: ${count} requests`;bar.append(text('span',day.slice(-2)));$('chart').append(bar);});
  reviewToken=(await api('/api/session')).review_token;
  const queue=await api('/api/workflow/review-queue');
  queue.records.forEach(row=>{const option=text('option',`${row.request_id}: ${row.flags.map(flagLabel).join('; ')}`);option.value=row.request_id;$('review-id').append(option);});
  $('review').querySelector('button').disabled=!queue.records.length;
  await Promise.all([records(),history()]);
}
$('filters').addEventListener('submit',event=>{event.preventDefault();offset=0;records().catch(displayError);});
$('previous').addEventListener('click',()=>{offset=Math.max(0,offset-50);records().catch(displayError);});
$('next').addEventListener('click',()=>{offset+=50;records().catch(displayError);});
$('review').addEventListener('submit',async event=>{event.preventDefault();try{await api('/api/reviews',{method:'POST',headers:{'Content-Type':'application/json','X-Review-Token':reviewToken},body:JSON.stringify({request_id:$('review-id').value,decision:$('decision').value,note:$('note').value})});$('saved').textContent='Saved locally. No agency action or external message was sent.';$('note').value='';await history();}catch(error){displayError(error);}});
start().catch(displayError);
