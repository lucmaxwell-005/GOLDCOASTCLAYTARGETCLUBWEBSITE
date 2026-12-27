let dirty=false;
const form=document.querySelector("main form");
form.addEventListener("input",()=>dirty=true);
form.addEventListener("submit",()=>dirty=false);
window.addEventListener("beforeunload",e=>{if(dirty){e.preventDefault();e.returnValue=true;}});
if(document.querySelector("#filter")){
document.querySelector("#filter").oninput=e=>{
  for(const row of document.querySelectorAll(".event"))
    row.hidden=!row.querySelector("summary").textContent.toLowerCase().includes(e.target.value.toLowerCase());
};
const total = document.querySelector('#id_form-TOTAL_FORMS');
function addEvent(source,year) {
  if (+total.value >= 300) return alert('The limit is 300 events per draft.');
  const html = document.querySelector('#empty').innerHTML.replaceAll('__prefix__', total.value);
  document.querySelector('.events').insertAdjacentHTML('afterbegin',html);
  const row=document.querySelector('.event');
  total.value++;
  dirty=true;
  if (source) {
    for (const key of ['date','time','title','details']) {
      const field = '[name$="-'+key+'"]';
      const original = source.querySelector(field).value;
      row.querySelector(field).value = key==='date' ? year+original.slice(4) : original;
    }
    update(row);
  } else {
    row.open=true;
    row.querySelector('input').focus();
  }
}
function update(row) {
  const value=k=>row.querySelector('[name$="-'+k+'"]');
  row.querySelector('summary').textContent=[value('date').value,value('time').value,value('title').value,
    value('DELETE').checked?'Remove':value('cancelled').checked?'Cancelled':''].join(' · ');
}
document.querySelector('.events').onchange=e=>update(e.target.closest('details'));
document.querySelector('#add').onclick=()=>addEvent();
document.querySelector('#copy').onclick=()=>{
  const from=prompt('Which year should be copied?');
  if(!from)return;
  const to=prompt('New year (same dates, check weekdays before publishing)');
  if(!to)return;
  const rows=Array.from(document.querySelectorAll('.event'));
  const inYear=(row,y)=>row.querySelector('[type=date]').value.startsWith(y+'-');
  const matches=rows.filter(r=>inYear(r,from)&&!r.querySelector('[name$="-DELETE"]').checked);
  if(!matches.length||!/^\d{4}$/.test(to)||rows.some(r=>inYear(r,to))||matches.length+rows.length>300)
    return alert('Choose an existing year and an unused four-digit year. Maximum 300 events.');
  matches.reverse().forEach(r=>addEvent(r,to));
};
}
