let dirty=false;
const form=document.querySelector("main form");
form.addEventListener("input",e=>{if(e.target.id!=="filter")dirty=true;});
form.addEventListener("submit",()=>dirty=false);
window.addEventListener("beforeunload",e=>{if(dirty){e.preventDefault();e.returnValue=true;}});
if(document.querySelector("#filter")){
const filter=document.querySelector("#filter");
filter.onkeydown=e=>{if(e.key==="Enter")e.preventDefault()};
filter.oninput=e=>{
  for(const row of document.querySelectorAll(".event"))
    row.hidden=!(row.querySelector("summary").textContent+row.querySelector("[type=date]").value).toLowerCase().includes(e.target.value.toLowerCase());
};
const total = document.querySelector('#id_form-TOTAL_FORMS');
// Keep the weekday occurrence within the month. If no fifth exists use the last.
function matchingDay(day,year){
  const original=new Date(day+'T12:00:00Z');
  const m=original.getUTCMonth();
  const first=new Date(Date.UTC(Number(year),m,1));
  const offset=(original.getUTCDay()-first.getUTCDay()+7)%7;
  first.setUTCDate(1+offset+7*Math.floor((original.getUTCDate()-1)/7));
  if(first.getUTCMonth()!==m)first.setUTCDate(first.getUTCDate()-7);
  return first.toISOString().slice(0,10);
}
function addEvent(source,year) {
  if (+total.value >= 300) return alert('The limit is 300 events per draft.');
  const html = document.querySelector('#empty').innerHTML.replaceAll('__prefix__', total.value);
  document.querySelector('.events').insertAdjacentHTML(source?'beforeend':'afterbegin',html);
  const row=document.querySelector(source?'.event:last-child':'.event');
  total.value++;
  dirty=true;
  if (source) {
    for (const key of ['date','time','title','details']) {
      const field = '[name$="-'+key+'"]';
      const original = source.querySelector(field).value;
      row.querySelector(field).value = key==='date' ? matchingDay(original,year) : original;
    }
    row.querySelector('[name$="-copied"]').value='True';
    row.querySelector('[name$="-cancelled"]').checked=source.querySelector('[name$="-cancelled"]').checked;
    update(row);
  } else {
    row.open=true;
    row.querySelector('input').focus();
  }
}
function update(row) {
  const value=k=>row.querySelector('[name$="-'+k+'"]');
  const day=value('date').value;
  const date=day?new Date(day+'T12:00:00').toLocaleDateString('en-AU',{weekday:'short',day:'numeric',month:'long',year:'numeric'}):'New event';
  row.querySelector('summary').textContent=[date,value('time').value,value('title').value,
    value('DELETE').checked?'Remove':value('cancelled').checked?'Cancelled':''].join(' · ');
}
document.querySelectorAll('.event').forEach(update);
const problem=document.querySelector('.event .errorlist');
if(problem)problem.closest('details').scrollIntoView();
form.addEventListener('invalid',e=>{
  const row=e.target.closest('details');
  if(row){row.hidden=false;row.open=true;row.scrollIntoView();}
},true);
document.querySelector('.events').onchange=e=>update(e.target.closest('details'));
document.querySelector('#add').onclick=()=>addEvent();
document.querySelector('#copy').onclick=()=>{
  const from=prompt('Which year should be copied?');
  if(!from)return;
  const to=prompt('New year (same weekday within each month). Check holidays and fifth weekdays.');
  if(!to)return;
  const rows=Array.from(document.querySelectorAll('.event'));
  const inYear=(row,y)=>row.querySelector('[type=date]').value.startsWith(y+'-');
  const matches=rows.filter(r=>inYear(r,from)&&!r.querySelector('[name$="-DELETE"]').checked);
  if(!matches.length||Number(to)<1000||!/^\d{4}$/.test(to)||rows.some(r=>inYear(r,to))||matches.length+rows.length>300)
    return alert('Choose an existing year and an unused four-digit year. Maximum 300 events.');
  filter.value="";filter.oninput({target:filter});
  matches.sort((a,b)=>a.querySelector("[type=date]").name.localeCompare(b.querySelector("[type=date]").name,"en",{numeric:true})).forEach(r=>addEvent(r,to));
};
}
