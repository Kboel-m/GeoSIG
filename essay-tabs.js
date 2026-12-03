(()=>{
const tabs=[...document.querySelectorAll('.essay-tabs [role="tab"]')];
const labels={esai1:'Materi Soal · 9 soal esai',esai2:'Materi 13–14 · 9 soal esai',kasus:'Soal Proyek SDG Sumatera Utara · 2 studi kasus'};
function resolve(){const h=decodeURIComponent(location.hash.slice(1));if(labels[h])return h;return document.getElementById(h)?.closest('.essay-panel')?.id||'esai1';}
function show(id){for(const tab of tabs){const selected=tab.getAttribute('aria-controls')===id;tab.setAttribute('aria-selected',String(selected));tab.tabIndex=selected?0:-1;document.getElementById(tab.getAttribute('aria-controls')).hidden=!selected;}document.getElementById('materi-count').textContent=labels[id];}
function activate(tab){const id=tab.getAttribute('aria-controls');history.pushState(null,'','#'+id);show(id);}
for(const [i,t] of tabs.entries()){t.addEventListener('click',e=>{e.preventDefault();activate(t);});t.addEventListener('keydown',e=>{let j;if(e.key==='ArrowRight')j=(i+1)%tabs.length;else if(e.key==='ArrowLeft')j=(i+tabs.length-1)%tabs.length;else if(e.key==='Home')j=0;else if(e.key==='End')j=tabs.length-1;else return;e.preventDefault();tabs[j].focus();activate(tabs[j]);});}
window.addEventListener('hashchange',()=>show(resolve()));window.addEventListener('popstate',()=>show(resolve()));show(resolve());
})();
