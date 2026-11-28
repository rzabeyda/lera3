const h=document.documentElement;
function fillCourses(){
 const s=document.getElementById('course');if(!s)return;const cur=s.value;
 s.innerHTML=window.COURSES.map(c=>`<option value="${c.slug}">${h.dataset.l==='ru'?c.ru:c.et} (${c.p} €)</option>`).join('');
 if(cur)s.value=cur;
}
function setL(l){h.dataset.l=l;h.lang=l;localStorage.setItem('l',l);document.title=h.dataset['t'+l[0].toUpperCase()+l.slice(1)]||document.title;fillCourses()}
document.querySelectorAll('[data-set]').forEach(b=>b.onclick=()=>setL(b.dataset.set));
setL(localStorage.getItem('l')||((navigator.language||'').toLowerCase().startsWith('ru')?'ru':'et'));
const y=document.getElementById('y');if(y)y.textContent=new Date().getFullYear();
const nav=document.getElementById('nav');
document.getElementById('burger').onclick=()=>nav.classList.toggle('open');
nav.querySelectorAll('a').forEach(a=>a.onclick=()=>nav.classList.remove('open'));
const qs=new URLSearchParams(location.search),k=qs.get('kursus')||qs.get('k');
if(k&&document.getElementById('course'))document.getElementById('course').value=k;
document.querySelectorAll('.chipf').forEach(b=>b.onclick=()=>{
 document.querySelectorAll('.chipf').forEach(x=>x.classList.toggle('on',x===b));
 document.querySelectorAll('.crow').forEach(r=>r.style.display=(b.dataset.f==='all'||r.dataset.dir===b.dataset.f)?'':'none');
});
const f=document.getElementById('f');
if(f)f.onsubmit=async e=>{
 e.preventDefault();const L=h.dataset.l,d=Object.fromEntries(new FormData(f));d.lang=L;
 const sel=f.course,cn=sel.options[sel.selectedIndex].text,c=window.COURSES.find(x=>x.slug===d.course);
 d.course=c?c.ru+' / '+c.et:d.course;
 const ok=document.getElementById('ok'),er=document.getElementById('err');ok.style.display=er.style.display='none';
 try{const r=await fetch('/api/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});
  if(!r.ok)throw 0;
  ok.style.display='block';
  const sb=(L==='et'?'Avaldus: ':'Заявка: ')+cn+' — '+d.name;
  const bd=(L==='et'?'Nimi':'Имя')+': '+d.name+'\n'+(L==='et'?'Telefon':'Телефон')+': '+d.phone+'\nE-mail: '+d.email+'\n'+(L==='et'?'Koolitus':'Курс')+': '+cn+(d.msg?'\n\n'+d.msg:'');
  const keep=sel.value;f.reset();sel.value=keep;
  location.href='mailto:antireope@gmail.com?subject='+encodeURIComponent(sb)+'&body='+encodeURIComponent(bd);
 }catch(_){er.style.display='block'}
};
