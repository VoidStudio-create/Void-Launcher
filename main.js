const tabs=document.querySelectorAll('[role=tab]'),panes=document.querySelectorAll('[role=tabpanel]');
tabs.forEach(t=>t.addEventListener('click',()=>{tabs.forEach(x=>x.setAttribute('aria-selected',x===t));
panes.forEach(p=>p.hidden=p.id!==t.getAttribute('aria-controls'))}));
const m=document.querySelector('.menu'),n=document.getElementById('nav');
m.addEventListener('click',()=>m.setAttribute('aria-expanded',n.classList.toggle('open')));
n.addEventListener('click',e=>{if(e.target.tagName==='A'){n.classList.remove('open');m.setAttribute('aria-expanded','false')}});
