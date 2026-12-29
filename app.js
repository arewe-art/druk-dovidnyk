{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],on=(s,e,f)=>$(s)?.addEventListener(e,f);
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const mem={get(k,d){try{return JSON.parse(localStorage.getItem('druk-'+k))??d}catch{return d}},set(k,v){try{localStorage.setItem('druk-'+k,JSON.stringify(v))}catch{}}};
let tt;const toast=m=>{const t=$('#toast');($('dialog[open]')||document.body).append(t);t.textContent=m;t.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>t.classList.remove('on'),1900)};
const copy=async(t,m='Скопійовано')=>{let ok=false;try{await navigator.clipboard.writeText(t);ok=true}catch{const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';($('dialog[open]')||document.body).append(a);a.select();ok=document.execCommand('copy');a.remove()}toast(ok?m:'Не вдалося скопіювати')};

// вікна: кнопка «Назад» на телефоні закриває вікно, а не сторінку
const open=d=>{if(d.open)return;d.showModal();history.pushState({dlg:1},'')};
const shut=()=>{if($('dialog[open]')){if(history.state?.dlg)history.back();else $$('dialog[open]').forEach(d=>d.close())}};
const hideAll=()=>$$('dialog[open]').forEach(d=>d.close());
addEventListener('popstate',hideAll);
addEventListener('pageshow',e=>{if(e.persisted)hideAll()});
$$('dialog').forEach(d=>{d.addEventListener('cancel',e=>{e.preventDefault();shut()});d.addEventListener('click',e=>{
 if(e.target===d||e.target.closest('[data-x]'))return shut();
 const a=e.target.closest('a[href]');if(a&&!a.hasAttribute('download')&&!e.ctrlKey&&!e.metaKey&&a.origin===location.origin){e.preventDefault();hideAll();location.replace(a.href)}})});
$$('[data-open]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();const d=$('#'+a.dataset.open);if(d.id==='d-find')find();else open(d);if(d.id==='d-nav'){const c=$('[aria-current]',d);if(c)$('.side',d).scrollTop=c.offsetTop-d.clientHeight/2}}));

// текст блоку без кнопок
const tsv=t=>[...t.rows].map(r=>[...r.cells].map(c=>c.textContent.trim()).join('\t')).join('\n');
const text=el=>{const out=[];const walk=n=>{for(const c of n.children){if(c.matches('button,.calc,.cnt,.slide,.page-acts,.here'))continue;
 if(c.matches('h1,h2,h3,p,pre'))out.push(c.textContent.trim());else if(c.matches('table'))out.push(tsv(c));
 else if(c.matches('ol'))out.push([...c.children].map((l,i)=>`${i+1}. ${l.textContent.trim()}`).join('\n'));
 else if(c.matches('ul'))out.push([...c.children].map(l=>'• '+l.textContent.trim()).join('\n'));
 else if(c.matches('figure'))out.push($('figcaption',c).textContent);else walk(c)}};walk(el);return out.join('\n\n')};
const page=location.pathname.split('/').pop()||'./',art=$('article'),book=!!$('.book-page');
const link=s=>page+(s&&s.id&&(book||s!==art)?'#'+s.id:''),full=u=>new URL(u,location.href).href;
if(art&&page.endsWith('.html')&&page!=='chatgpt.html')mem.set('last',{u:page,t:book?'Книга':art.dataset.t});
// книга: запам'ятати місце, коли людина йде зі сторінки; на екрані нічого не міняється
if(book){const keep=()=>{if(scrollY<600)return;const s=$$('article,.sub').filter(x=>x.getBoundingClientRect().top<innerHeight*.4).pop();if(s)mem.set('book',{id:s.id,t:s.dataset.t})};addEventListener('pagehide',keep);document.addEventListener('visibilitychange',()=>{if(document.hidden)keep()})}

// нотатки
let notes=mem.get('notes',[]);if(!Array.isArray(notes))notes=[];notes=notes.map(n=>n.u?n:{t:n.t,u:'./#'+n.id,n:'До місця'});
const draw=()=>{$$('.nn').forEach(b=>{b.textContent=notes.length;b.hidden=!notes.length});
 $('#list').innerHTML=notes.length?notes.map((n,i)=>`<div><p>${esc(n.t)}</p><a href="${esc(n.u)}">${esc(n.n)}</a><button type="button" data-del="${i}">Видалити</button></div>`).join(''):'<p>Тут поки порожньо. Виділи фрагмент тексту й натисни «У нотатки» або відкрий три крапки біля заголовка.</p>';
 $$('.acts button').forEach(b=>b.disabled=!notes.length)};
const add=(t,s)=>{if(!t)return;notes.push({t,u:link(s),n:s?.dataset.t||document.title});mem.set('notes',notes);draw();toast('Додано в нотатки')};
const all=()=>notes.map(n=>`${n.t}\n(${n.n}: ${full(n.u)})`).join('\n\n———\n\n');draw();
on('#n-copy','click',()=>copy(all(),'Усі нотатки скопійовано'));
on('#n-save','click',()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+all()],{type:'text/plain'}));a.download='notatky-druk.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)});
on('#n-clear','click',()=>{if(confirm('Видалити всі нотатки?')){notes=[];mem.set('notes',notes);draw()}});
on('#list','click',e=>{const d=e.target.dataset.del;if(d!=null){notes.splice(+d,1);mem.set('notes',notes);draw()}});

// дії в тексті
let sec=null;
const tip=x=>{$('#tip-n').textContent=x.dataset.n;$('#tip-d').textContent=x.dataset.d;$('#tip-h').href=x.dataset.h;open($('#d-tip'))};
on('main','click',e=>{const x=e.target.closest('.term');if(x&&!getSelection().toString())return tip(x);
 const m=e.target.closest('[data-more]');if(m){sec=m.closest('.sub,article');$('#more-n').textContent=sec.dataset.t;return open($('#d-more'))}
 const b=e.target.closest('[data-a]');if(!b)return;const a=b.dataset.a;
 if(a==='page')copy(text(art),'Сторінку скопійовано');if(a==='pagenote')add(text(art),art);if(a==='sub')copy(text(b.closest('.sub')),'Питання скопійовано');
 if(a==='table')copy(tsv($('table',b.parentElement)),'Таблицю скопійовано, її можна вставити в Excel');if(a==='from')copy($('#'+b.dataset.from).textContent,b.dataset.from==='ins'?'Інструкцію скопійовано':'Скопійовано, тепер встав у ChatGPT');if(a==='pre')copy($('pre',b.parentElement).textContent);if(a==='ask')copy(b.textContent,'Запитання скопійовано');if(a==='tpl')copy($('#tpl').textContent,'Шаблон скопійовано')});
document.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.matches?.('.term')){e.preventDefault();tip(e.target)}if(e.key==='/'&&!e.target.matches('input,select,textarea')&&!$('dialog[open]')){e.preventDefault();find()}});
on('#d-more','click',e=>{const d=e.target.closest('[data-do]')?.dataset.do;if(!d)return;const s=sec;hideAll();if(history.state?.dlg)history.back();
 if(d==='copy')copy(text(s),'Текст скопійовано');if(d==='note')add(text(s),s);if(d==='link')copy(full(link(s)),'Посилання скопійовано')});

// виділення: панель стоїть на одному місці внизу й не закриває текст
const sel=$('#sel');let picked='',from=null,st;
const showSel=()=>{const s=getSelection(),t=s.toString().trim();if(t.length<4||!s.rangeCount||!$('main').contains(s.anchorNode)){sel.hidden=true;return}
 picked=t;const n=s.anchorNode;from=(n.nodeType===3?n.parentElement:n).closest('.sub,article')||art;sel.hidden=false};
if(art){document.addEventListener('selectionchange',()=>{clearTimeout(st);st=setTimeout(showSel,350)});sel.onpointerdown=e=>e.preventDefault();
const done=()=>{getSelection().removeAllRanges();sel.hidden=true};$('#s-copy').onclick=()=>{copy(picked);done()};$('#s-note').onclick=()=>{add(picked,from);done()}}

// пошук по всіх сторінках
const norm=s=>s.toLowerCase().replace(/[’ʼ`]/g,"'");let base=null,busy=null;
const load=()=>busy||=fetch('search.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{base=j.map(([u,t,up,b])=>({u,t,up,b,T:norm(t),B:norm(b)}));search()}).catch(()=>{busy=null;$('#res').innerHTML='<p>Пошук не завантажився. Перевір інтернет і спробуй ще раз.</p>'});
const here=u=>book?'#'+(u.split('#')[1]||u.replace('.html','')):u;
const search=()=>{const q=norm($('#q').value.trim()),res=$('#res');if(q.length<2){res.innerHTML='<p>Введи слово: вильоти, крейдований, чорний, SVG…</p>';return}if(!base){res.innerHTML='<p>Завантажую…</p>';return}
 const ws=q.split(/\s+/).map(w=>w.length>5?w.slice(0,-2):w);
 const hits=base.map(x=>ws.every(w=>(x.T+' '+x.B).includes(w))?{...x,s:ws.reduce((a,w)=>a+(x.T.startsWith(w)?30:x.T.includes(w)?20:0)+Math.min(6,x.B.split(w).length-1),0),p:x.B.indexOf(ws[0])}:null).filter(Boolean).sort((a,b)=>b.s-a.s).slice(0,20);
 const re=new RegExp('('+ws.map(w=>w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')','gi'),hl=s=>s.split(re).map((p,i)=>i%2?`<mark>${esc(p)}</mark>`:esc(p)).join('');
 res.scrollTop=0;res.innerHTML=hits.length?hits.map(h=>{const a=Math.max(0,h.p-50);return`<a href="${esc(here(h.u))}"><b>${hl(h.t)}</b><small>${esc(h.up)}</small><br>${a?'…':''}${hl(h.b.slice(a,a+140))}…</a>`}).join(''):'<p>Нічого не знайшлося. Спробуй коротше слово.</p>'};
const find=()=>{open($('#d-find'));$('#q').focus();$('#q').select();load();search()};on('#q','input',search);on('#q','keydown',e=>{if(e.key==='Enter')$('#res a')?.click()});

// вигляд
const root=document.documentElement;
const mark=()=>{const f=String(mem.get('fs',0)),t=mem.get('theme','');$$('#v-fs button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===f));$$('#v-th button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===t))};
if(![-1,0,2,4].includes(mem.get('fs',0))){mem.set('fs',2);root.style.setProperty('--k',1.18)}mark();
on('#v-fs','click',e=>{const v=e.target.dataset.v;if(v==null)return;mem.set('fs',+v);root.style.setProperty('--k',1+v*.09);mark()});
on('#v-th','click',e=>{const v=e.target.dataset.v;if(v==null)return;mem.set('theme',v);if(v)root.dataset.theme=v;else delete root.dataset.theme;mark()});
let app=null;addEventListener('beforeinstallprompt',e=>{e.preventDefault();app=e;$('#v-app').hidden=false});on('#v-app','click',async()=>{if(!app)return;app.prompt();await app.userChoice;app=null;$('#v-app').hidden=true});
if(/iPhone|iPad/.test(navigator.userAgent)&&!navigator.standalone)$('#v-ios').hidden=false;
if('serviceWorker'in navigator&&location.protocol==='https:')navigator.serviceWorker.register('sw.js').catch(()=>{});
$$('.here a').forEach(a=>a.addEventListener('click',()=>a.closest('details').open=false));

// дотик: клік не настає, якщо палець гортав, тому колір з'являється лише від натискання
if(!matchMedia('(hover:hover) and (pointer:fine)').matches){const clr=()=>$$('.tap').forEach(x=>x.classList.remove('tap'));addEventListener('pageshow',clr);
document.addEventListener('click',e=>{const b=e.target.closest('.tiles a,.chips a,.start a,.cards a,.pn a,.btn,.asks button,.side a,.list button');if(!b)return;if(b.dataset.go){delete b.dataset.go;return}clr();b.classList.add('tap');
 // посилання чекає 150 мс, щоб колір устиг з'явитися до переходу
 if(b.matches('a')&&!b.hasAttribute('download')&&b.target!=='_blank'){e.preventDefault();e.stopPropagation();setTimeout(()=>{b.dataset.go=1;b.click()},150)}
 setTimeout(()=>b.classList.remove('tap'),b.matches('a')?900:220)},true)}

// зсув ножа
const cut=$('#cut');if(cut){const mv=()=>{const v=+cut.value,a=String(Math.abs(v)).replace('.',',');$$('.knife').forEach(k=>k.style.transform=`translateX(${v*14}px)`);$('#cut-o').textContent=v?`${a} мм ${v>0?'праворуч':'ліворуч'}`:'точно по лінії';$('#cut-a').textContent=v?`біла смуга ${a} мм`:'пощастило: ніж пройшов ідеально';$('#cut-b').textContent=v?'фону вистачає, зсуву не видно':'усе рівно'};cut.oninput=mv;mv()}
// калькулятор
if($('#calc')){const f=n=>String(Math.round(n*100)/100).replace('.',','),v=i=>parseFloat($(i).value);
const calc=()=>{const w=v('#c-w'),h=v('#c-h'),b=v('#c-b'),d=v('#c-d'),ok=w>0&&h>0&&b>=0&&d>0,px=n=>Math.ceil(n/25.4*d-1e-9);$('#o-mm').textContent=ok?`${f(w+2*b)} × ${f(h+2*b)} мм`:'–';$('#o-px').textContent=ok?`${px(w+2*b)} × ${px(h+2*b)} px`:'–';$('#o-s').textContent=ok&&w>10&&h>10?`${f(w-10)} × ${f(h-10)} мм`:'–';$('#c-copy').disabled=!ok};
on('#c-p','change',e=>{if(e.target.value)[$('#c-w').value,$('#c-h').value]=e.target.value.split('x');calc()});
on('#calc','input',e=>{if(e.target.matches('#c-w,#c-h')){const k=`${v('#c-w')}x${v('#c-h')}`;$('#c-p').value=[...$('#c-p').options].some(o=>o.value===k)?k:''}calc()});
on('#c-copy','click',()=>copy(`Після обрізу: ${f(v('#c-w'))} × ${f(v('#c-h'))} мм\nВильоти: ${f(v('#c-b'))} мм\nФайл: ${$('#o-mm').textContent}, ${$('#o-px').textContent} при ${f(v('#c-d'))} dpi`));calc()}
// чекліст
const cks=$$('.chk input');if(cks.length){const ck=mem.get('chk',[]);cks.forEach((c,i)=>c.checked=!!ck[i]);const cnt=()=>{const n=cks.filter(c=>c.checked).length;$('#chk-n').textContent=n===cks.length?'Усе перевірено':`${n} з ${cks.length}`;mem.set('chk',cks.map(c=>c.checked))};
cks.forEach(c=>c.onchange=cnt);on('#chk-r','click',()=>{cks.forEach(c=>c.checked=false);cnt()});cnt()}
}
