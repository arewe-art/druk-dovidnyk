{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>s.replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const mem={get(k,d){try{return JSON.parse(localStorage.getItem('druk-'+k))??d}catch{return d}},set(k,v){try{localStorage.setItem('druk-'+k,JSON.stringify(v))}catch{}}};
let tt;const toast=m=>{const t=$('#toast');($('dialog[open]')||document.body).append(t);t.textContent=m;t.offsetWidth;t.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>t.classList.remove('on'),1900)};
const copy=async(t,m='Скопійовано')=>{let ok=false;try{await navigator.clipboard.writeText(t);ok=true}catch{const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';($('dialog[open]')||document.body).append(a);a.select();ok=document.execCommand('copy');a.remove()}toast(ok?m:'Не вдалося скопіювати')};
// текст блоку без кнопок, з таблицями через табуляцію
const tsv=t=>[...t.rows].map(r=>[...r.cells].map(c=>c.textContent.trim()).join('\t')).join('\n');
const text=el=>{const out=[];const walk=n=>{for(const c of n.children){if(c.matches('button,.tools,.calc,.cnt,.slide'))continue;
 if(c.matches('h2,h3'))out.push(c.dataset.t);else if(c.matches('h4,p,pre,figcaption'))out.push(c.textContent.trim());
 else if(c.matches('table'))out.push(tsv(c));else if(c.matches('ol'))out.push([...c.children].map((l,i)=>`${i+1}. ${l.textContent.trim()}`).join('\n'));
 else if(c.matches('ul'))out.push([...c.children].map(l=>'• '+l.textContent.trim()).join('\n'));
 else if(c.matches('figure'))out.push($('figcaption',c).textContent);else walk(c)}};walk(el);return out.join('\n\n')};
const url=id=>location.href.split('#')[0]+'#'+id;
// нотатки
let notes=mem.get('notes',[]);if(!Array.isArray(notes))notes=[];
const title=id=>{const h=document.getElementById(id)?.querySelector('h2,h3');return h?h.dataset.t:''};
const draw=()=>{const b=$('#n-n');b.textContent=notes.length;b.hidden=!notes.length;
 $('#list').innerHTML=notes.length?notes.map((n,i)=>`<div><p>${esc(n.t)}</p><a href="#${esc(n.id)}">${esc(title(n.id)||'До місця')}</a><button type="button" data-del="${i}">Видалити</button></div>`).join(''):'<p>Тут поки порожньо. Виділи фрагмент тексту й натисни «У нотатки» або натисни закладку біля заголовка.</p>';
 $$('.acts button').forEach(b=>b.disabled=!notes.length)};
const add=(t,id)=>{if(!t)return;notes.push({t,id});mem.set('notes',notes);draw();toast('Додано в нотатки')};
const all=()=>notes.map(n=>`${n.t}\n(${title(n.id)}: ${url(n.id)})`).join('\n\n———\n\n');
draw();
$('#b-notes').onclick=()=>$('#d-notes').showModal();$('#n-copy').onclick=()=>copy(all(),'Усі нотатки скопійовано');
$('#n-save').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+all()],{type:'text/plain'}));a.download='notatky-druk.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)};
$('#n-clear').onclick=()=>{if(confirm('Видалити всі нотатки?')){notes=[];mem.set('notes',notes);draw()}};
$('#list').onclick=e=>{const d=e.target.dataset.del;if(d!=null){notes.splice(+d,1);mem.set('notes',notes);draw()}else if(e.target.closest('a'))$('#d-notes').close()};
// кнопки в тексті
$('main').addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(!b)return;const s=b.closest('.sub,.ch'),a=b.dataset.a;
 if(a==='copy'||a==='copysub')copy(text(s),'Текст скопійовано');if(a==='note')add(text(s),s.id);if(a==='link')copy(url(s.id),'Посилання скопійовано');
 if(a==='table')copy(tsv($('table',b.parentElement)),'Таблицю скопійовано, її можна вставити в Excel');if(a==='tpl')copy($('#tpl').textContent,'Шаблон скопійовано')});
// виділення
const sel=$('#sel');let picked='',pid='';
const showSel=()=>{const s=getSelection(),t=s.toString().trim();if(!t||!s.rangeCount||!$('main').contains(s.anchorNode)){sel.hidden=true;return}
 const r=s.getRangeAt(0).getBoundingClientRect();picked=t;pid=(s.anchorNode.nodeType===3?s.anchorNode.parentElement:s.anchorNode).closest('.sub,.ch')?.id||'top';sel.hidden=false;
 const touch=matchMedia('(pointer:coarse)').matches,y=touch||r.top<120?r.bottom+(touch?26:10):r.top-54;
 sel.style.top=y+scrollY+'px';sel.style.left=Math.max(12,Math.min(r.left+r.width/2-sel.offsetWidth/2,innerWidth-sel.offsetWidth-12))+'px'};
let st;document.addEventListener('selectionchange',()=>{clearTimeout(st);st=setTimeout(showSel,250)});sel.onpointerdown=e=>e.preventDefault();
const done=()=>{getSelection().removeAllRanges();sel.hidden=true};$('#s-copy').onclick=()=>{copy(picked);done()};$('#s-note').onclick=()=>{add(picked,pid);done()};
// підказки до термінів
const T=[['вильот[а-яіїє]*','Вильоти','Запас фону за лінією обрізу, зазвичай 2–3 мм. Його друкують і зрізають.','Вильоти'],['безпечн[а-яіїє]+ зон[а-яіїє]*','Безпечна зона','Внутрішній відступ від обрізу. Усе важливе лежить усередині неї.','Безпечна зона'],['лін[а-яіїє]+ обрізу','Лінія обрізу','Де закінчується готовий виріб.','Обрізний формат'],['CMYK','CMYK','Чотири фарби друку: блакитна, пурпурова, жовта й чорна.','CMYK докладно'],['spot(?:-кол[а-яіїьоу]+)?','Spot-колір','Окремий канал із власною назвою: спеціальна фарба або команда, наприклад «різати».','Spot-колір докладно'],['Pantone','Pantone','Каталог готових фарб із номерами.','Pantone докладно'],['overprint','Overprint','Друк поверх нижнього кольору, без вирізання фону під об\u2019єктом.','Overprint, білило й лак'],['K100','K100','Лише чорна фарба на 100 %, без блакитної, пурпурової й жовтої.','Насичений чорний докладно'],['сум[а-яіїє]+ фарб','Сума фарб, TAC','Скільки фарби лягає в одну точку, якщо скласти чотири числа CMYK.','Сума фарб докладно'],['профіл[а-яіїєю]*','Профіль','Описує, який колір дає ця фарба на цьому папері.','Профілі'],['dpi','dpi','Скільки точок зображення припадає на дюйм, тобто на 25,4 мм.','PPI, DPI і LPI'],['растр(?:овий|ова|ове|ового|і|у|ом)?','Растр','Зображення з пікселів. Якщо збільшити, стає нечітким.','Растр'],['вектор[а-яіїє]*','Вектор','Графіка з ліній за координатами. Чітка в будь-якому розмірі.','Вектор'],['крив(?:і|их)','Криві','Текст, перетворений на векторні форми. Шрифт уже не потрібен.','Шрифти й лінії'],['ламінаці[а-яіїє]*','Ламінація','Тонка прозора плівка поверх друку. Захищає від води й подряпин.','Оздоблення'],['біг(?:уванн[а-яіїє]*|увати)','Бігування','Продавлена канавка, щоб щільний папір згинався рівно.','Оздоблення'],['крейдован[а-яіїє]*','Крейдований папір','Папір із гладким мінеральним шаром. Фарба лишається зверху, тому колір яскравий.','Крейдований папір'],['підкладк[а-яіїє]*','Підкладка','Папір, з якого знімають наліпку.','З чого складається наліпка'],['плотер[а-яіїє]*','Плотер','Машина з ножем, яка ріже за векторною лінією.','Плотер і його мітки'],['kiss cut','Kiss cut','Надріз плівки, підкладка лишається цілою.','Kiss cut'],['die cut','Die cut','Різ наскрізь, разом із підкладкою.','Die cut'],['CutContour','CutContour','Назва spot-кольору, за якою програма Roland впізнає лінію різу.','Якою має бути лінія різу'],['RIP','RIP','Програма, що перетворює файл на растрові крапки для машини.','Шлях від файлу до готового виробу'],['білил[а-яіїє]*','Білило','Окрема біла фарба для прозорих і кольорових матеріалів.','Overprint, білило й лак'],['плашк[а-яіїє]*','Плашка','Суцільна заливка фарбою, 100 %.','Як із чотирьох фарб виходять відтінки'],['муар','Муар','Небажаний візерунок від накладання растрових сіток.','Як із чотирьох фарб виходять відтінки']];
const L='A-Za-zА-Яа-яІіЇїЄєҐґ0-9',rx=new RegExp(`(?<![${L}])(?:${T.map(t=>`(${t[0]})`).join('|')})(?![${L}])`,'gi');
const skip=new Set([IDS['Словничок'],IDS['Джерела']]);
for(const box of $$('.ch')){if(skip.has(box.id))continue;for(const part of [box,...$$('.sub',box)]){const seen=new Set(),nodes=[];
 const w=document.createTreeWalker(part,NodeFilter.SHOW_TEXT,{acceptNode:n=>{const p=n.parentElement;return p.closest('.sub,.ch')===part&&p.closest('p,li,td')&&!p.closest('a,code,button,figure,.calc,.tpl,label,.cnt')?1:2}});
 while(w.nextNode())nodes.push(w.currentNode);
 for(const n of nodes){const s=n.data,f=document.createDocumentFragment();let last=0,hit=false;for(const m of s.matchAll(rx)){const i=m.slice(1).findIndex(x=>x!=null);if(seen.has(i)||IDS[T[i][3]]===part.id)continue;seen.add(i);hit=true;f.append(s.slice(last,m.index));const x=document.createElement('span');x.className='term';x.tabIndex=0;x.setAttribute('role','button');x.dataset.i=i;x.textContent=m[0];f.append(x);last=m.index+m[0].length}
 if(hit){f.append(s.slice(last));n.replaceWith(f)}}}}
const tip=$('#tip');let cur=null,ht;
const show=x=>{clearTimeout(ht);const t=T[+x.dataset.i];cur=x;tip.innerHTML=`<b>${esc(t[1])}</b>${esc(t[2])}<br><a href="#${IDS[t[3]]}">Докладніше</a>`;tip.hidden=false;x.setAttribute('aria-describedby','tip');const r=x.getClientRects()[0],h=tip.offsetHeight;tip.style.top=(r.bottom+h+12>innerHeight?r.top-h-8:r.bottom+8)+scrollY+'px';tip.style.left=Math.max(16,Math.min(r.left,innerWidth-tip.offsetWidth-16))+'px'};
const hide=()=>{tip.hidden=true;cur?.removeAttribute('aria-describedby');cur=null};
document.addEventListener('pointerover',e=>{if(e.pointerType!=='mouse')return;const x=e.target.closest?.('.term');if(x)show(x);else if(e.target.closest?.('#tip'))clearTimeout(ht);else if(cur){clearTimeout(ht);ht=setTimeout(hide,250)}});
document.addEventListener('click',e=>{const x=e.target.closest('.term');if(x)show(x);else if(!e.target.closest('#tip')||e.target.closest('a'))hide()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){hide();menu(false)}if(e.key==='Enter'&&e.target.matches?.('.term'))show(e.target);if(e.key==='/'&&!e.target.matches('input,select,textarea')&&!$('dialog[open]')){e.preventDefault();find()}});
// меню, прогрес, активний розділ
const nav=$('#nav');function menu(o){nav.classList.toggle('open',o);$('#b-menu').setAttribute('aria-expanded',o);document.body.style.overflow=o?'hidden':''}
$('#b-menu').onclick=()=>menu(!nav.classList.contains('open'));nav.onclick=e=>{if(e.target.closest('a'))menu(false)};$('.home').onclick=()=>menu(false);
const chs=$$('.ch'),subs=$$('.sub');let act='';
const spy=()=>{const y=130,c=chs.filter(x=>x.getBoundingClientRect().top<y).pop(),s=subs.filter(x=>x.getBoundingClientRect().top<y).pop();
 $('#prog').style.transform=`scaleX(${Math.min(1,scrollY/(document.documentElement.scrollHeight-innerHeight||1))})`;
 const k=(c?.id||'')+'|'+(s&&c?.contains(s)?s.id:'');if(k===act)return;act=k;$$('.on,.cur',nav).forEach(x=>x.classList.remove('on','cur'));if(!c)return;
 const a=$(`a[href="#${c.id}"]`,nav);a.parentElement.classList.add('on');const b=k.split('|')[1]&&$(`a[href="#${k.split('|')[1]}"]`,nav);b&&b.classList.add('cur');
 if(!nav.classList.contains('open')){const t=b||a,r=t.getBoundingClientRect(),n=nav.getBoundingClientRect();if(r.top<n.top+20||r.bottom>n.bottom-20)nav.scrollTop+=r.top-n.top-n.height/3}};
let raf=0;addEventListener('scroll',()=>{raf||=requestAnimationFrame(()=>{raf=0;spy()})},{passive:true});addEventListener('resize',spy);spy();
// пряме посилання: стати точно на розділ, коли довантажились шрифти
if(location.hash.length>1){let moved=false;['wheel','touchstart','keydown','pointerdown'].forEach(e=>addEventListener(e,()=>moved=true,{once:true,passive:true}));const go=()=>{if(!moved)document.getElementById(location.hash.slice(1))?.scrollIntoView({behavior:'instant'})};go();document.fonts?.ready.then(()=>setTimeout(go,60));addEventListener('load',()=>setTimeout(go,120))}
// розмір тексту
let fs=mem.get('fs',0);const size=()=>{fs=Math.max(-1,Math.min(4,+fs||0));document.documentElement.style.setProperty('--fs',(innerWidth<600?16:17)+fs*1.5+'px');mem.set('fs',fs)};if(fs)size();
$('#b-more').onclick=()=>{fs++;size()};$('#b-less').onclick=()=>{fs--;size()};
// пошук
const norm=s=>s.toLowerCase().replace(/[’ʼ`]/g,"'");
const base=[...chs,...subs].map(el=>{const c=el.cloneNode(true);if(el.matches('.ch'))$$('.sub',c).forEach(x=>x.remove());$$('.tools,button,.calc',c).forEach(x=>x.remove());const h=$('h2,h3',c),t=h.dataset.t;h.remove();$$('p,li,td,th,b,span,dt,dd,h4,figcaption',c).forEach(x=>x.append(' '));return{id:el.id,t,up:el.matches('.sub')?$('h2',el.parentElement).dataset.t:'',b:c.textContent.replace(/\s+/g,' ').trim()}});
const search=()=>{const q=norm($('#q').value.trim()),res=$('#res');if(q.length<2){res.innerHTML='<p>Введи слово: вильоти, крейдований, чорний, SVG…</p>';return}
 const ws=q.split(/\s+/).map(w=>w.length>5?w.slice(0,-2):w);
 const hits=base.map(x=>{const t=norm(x.t),b=norm(x.b);if(!ws.every(w=>(t+' '+b).includes(w)))return null;return{...x,s:ws.reduce((a,w)=>a+(t.includes(w)?20:0)+Math.min(6,b.split(w).length-1),0),p:b.indexOf(ws[0])}}).filter(Boolean).sort((a,b)=>b.s-a.s).slice(0,14);
 const re=new RegExp('('+ws.map(w=>w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')','gi');const hl=s=>s.split(re).map((p,i)=>i%2?`<mark>${esc(p)}</mark>`:esc(p)).join('');
 res.innerHTML=hits.length?hits.map(h=>{const a=Math.max(0,h.p-50);return`<a href="#${h.id}"><b>${hl(h.t)}</b>${h.up?`<small>${esc(h.up)}</small><br>`:''}${a?'…':''}${hl(h.b.slice(a,a+150))}…</a>`}).join(''):'<p>Нічого не знайшлося. Спробуй коротше слово.</p>'};
const find=()=>{$('#d-find').showModal();$('#q').select();search()};$('#b-find').onclick=find;$('#q').oninput=search;
$('#d-find form').onsubmit=e=>{if(e.submitter&&e.submitter.matches('.tb')&&document.activeElement!==$('#q'))return;e.preventDefault();const a=$('#res a');if(a)a.click();};
$('#d-find form button').onclick=e=>{if(e.detail){e.preventDefault();$('#d-find').close()}};
$('#res').onclick=e=>{if(e.target.closest('a'))$('#d-find').close()};
$$('dialog').forEach(d=>d.addEventListener('click',e=>{if(e.target===d)d.close()}));
// зсув ножа
const cut=$('#cut'),mv=()=>{const v=+cut.value,a=Math.abs(v);$$('.knife').forEach(k=>k.style.transform=`translateX(${v*14}px)`);$('#cut-o').textContent=v?`${String(a).replace('.',',')} мм ${v>0?'праворуч':'ліворуч'}`:'точно по лінії';$('#cut-a').textContent=v?`з\u2019явилася біла смуга ${String(a).replace('.',',')} мм`:'пощастило: ніж пройшов ідеально';$('#cut-b').textContent=v?'фону вистачає, зсуву не видно':'усе рівно'};cut.oninput=mv;mv();
// калькулятор
const f=n=>String(Math.round(n*100)/100).replace('.',','),v=i=>parseFloat($(i).value);
const calc=()=>{const w=v('#c-w'),h=v('#c-h'),b=v('#c-b'),d=v('#c-d'),ok=w>0&&h>0&&b>=0&&d>0,px=n=>Math.ceil(n/25.4*d-1e-9);$('#o-mm').textContent=ok?`${f(w+2*b)} × ${f(h+2*b)} мм`:'–';$('#o-px').textContent=ok?`${px(w+2*b)} × ${px(h+2*b)} px`:'–';$('#o-s').textContent=ok&&w>10&&h>10?`${f(w-10)} × ${f(h-10)} мм`:'–';$('#c-copy').disabled=!ok};
$('#c-p').onchange=e=>{if(e.target.value){[$('#c-w').value,$('#c-h').value]=e.target.value.split('x')}calc()};
$('#calc').oninput=e=>{if(e.target.matches('#c-w,#c-h')){const k=`${v('#c-w')}x${v('#c-h')}`;$('#c-p').value=[...$('#c-p').options].some(o=>o.value===k)?k:''}calc()};
$('#c-copy').onclick=()=>copy(`Після обрізу: ${f(v('#c-w'))} × ${f(v('#c-h'))} мм\nВильоти: ${f(v('#c-b'))} мм\nФайл: ${$('#o-mm').textContent}, ${$('#o-px').textContent} при ${f(v('#c-d'))} dpi`);calc();
// чекліст
const cks=$$('.chk input'),ck=mem.get('chk',[]);cks.forEach((c,i)=>c.checked=!!ck[i]);const cnt=()=>{const n=cks.filter(c=>c.checked).length;$('#chk-n').textContent=n===cks.length?'Усе перевірено':`${n} з ${cks.length}`;mem.set('chk',cks.map(c=>c.checked))};
cks.forEach(c=>c.onchange=cnt);$('#chk-r').onclick=()=>{cks.forEach(c=>c.checked=false);cnt()};cnt();
}
