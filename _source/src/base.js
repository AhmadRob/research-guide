/* Research.guide — shared script. Every page loads this once, last in <body>.
   Data comes from window.MG (set per page) and the per-language data files. */
{
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=t=>String(t).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const MG=window.MG||{}, T=MG.t||{}, root=document.documentElement;
const store={get(k){try{return localStorage.getItem(k)}catch(e){return null}},set(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
const reduce=matchMedia("(prefers-reduced-motion: reduce)").matches;

/* ---------- theme ---------- */
{const t=store.get("rg-theme");if(t)root.dataset.theme=t;else if(matchMedia("(prefers-color-scheme: dark)").matches)root.dataset.theme="dark";
 const b=$("#theme");if(b)b.onclick=()=>{root.dataset.theme=root.dataset.theme==="dark"?"light":"dark";store.set("rg-theme",root.dataset.theme)};}

/* ---------- side menu ---------- */
const side=$("#side"),scrim=$("#scrim"),mb=$("#menuBtn");
const setMenu=o=>{if(!side)return;side.classList.toggle("open",o);scrim.classList.toggle("on",o);mb&&mb.setAttribute("aria-expanded",o)};
if(mb)mb.onclick=()=>setMenu(!side.classList.contains("open"));
if(scrim)scrim.onclick=()=>setMenu(false);
/* ---------- hide or show the sidebar on desktop ---------- */
{const R=document.documentElement,desk=matchMedia("(min-width:1080px)");
 const sync=()=>{if(!mb)return;if(desk.matches){const h=R.classList.contains("side-hidden");mb.setAttribute("aria-expanded",String(!h));mb.setAttribute("aria-label",h?"Show topics":"Hide topics");mb.title=h?"Show topics":"Hide topics"}else{mb.setAttribute("aria-label","Open topics");mb.removeAttribute("title");mb.setAttribute("aria-expanded",String(!!side&&side.classList.contains("open")))}};
 if(mb)mb.onclick=()=>{if(desk.matches){const h=!R.classList.contains("side-hidden");R.classList.toggle("side-hidden",h);try{localStorage.setItem("rg-side",h?"1":"0")}catch(e){}sync()}else setMenu(!side.classList.contains("open"))};
 try{desk.addEventListener("change",sync)}catch(e){desk.addListener&&desk.addListener(sync)}
 sync()}
{const cur=$(".part a[aria-current]");if(cur&&side&&innerWidth>=1080){const r=cur.getBoundingClientRect();if(r.top>innerHeight*.7)side.scrollTop=r.top-innerHeight/2}}

/* ---------- reading depth ---------- */
{const q=$("#lvQuick"),f=$("#lvFull");
 const set=on=>{document.body.classList.toggle("quick",on);if(q){q.setAttribute("aria-pressed",on);f.setAttribute("aria-pressed",!on)}store.set("rg-depth",on?"quick":"full")};
 if(q){q.onclick=()=>set(true);f.onclick=()=>set(false);set(store.get("rg-depth")==="quick")}}

/* ---------- tables: label cells for phone layout ---------- */
$$(".tbl-wrap").forEach(w=>{const t=$("table",w);if(!t)return;const hr=t.tHead&&t.tHead.rows[0];if(!hr)return;
  let cols=0;[...hr.cells].forEach(c=>cols+=c.colSpan);
  if(cols>4||w.classList.contains("noscroll-off"))return;
  w.classList.add("stack");
  [...t.tBodies].forEach(b=>[...b.rows].forEach(r=>{let i=0;[...r.cells].forEach(c=>{let k=0,lab="";for(const h of hr.cells){if(i>=k&&i<k+h.colSpan){lab=h.textContent.trim();break}k+=h.colSpan}
    c.dataset.l=lab;if(!c.querySelector(":scope>span.cv")){const s=document.createElement("span");s.className="cv";while(c.firstChild)s.appendChild(c.firstChild);c.appendChild(s)}i+=c.colSpan})}))});

/* ---------- glossary tooltips ---------- */
const GL=window.MG_GLOSS||{};
const pop=document.createElement("div");pop.className="tip-pop";pop.setAttribute("role","tooltip");document.body.appendChild(pop);
let popFor=null,shownAt=0,shownY=0,touchAt=0;
const showTip=el=>{const g=GL[el.dataset.g];if(!g)return;if(popFor!==el)shownAt=Date.now();popFor=el;shownY=scrollY;
  pop.innerHTML=`<b>${esc(g.t)}</b>${esc(g.d)}${g.u?` <a href="${esc(MG.base+g.u)}">${esc(T.more||"More")} →</a>`:""}`;pop.classList.add("on");
  const r=el.getBoundingClientRect(),w=pop.offsetWidth,h=pop.offsetHeight;
  let x=Math.min(Math.max(10,r.left+r.width/2-w/2),innerWidth-w-10),y=r.top-h-10;if(y<80)y=r.bottom+10;
  pop.style.left=x+"px";pop.style.top=y+"px"};
const hideTip=()=>{pop.classList.remove("on");popFor=null};
$$("dfn[data-g]").forEach(d=>{d.tabIndex=0;d.addEventListener("mouseenter",()=>showTip(d));d.addEventListener("focus",()=>showTip(d));
  d.addEventListener("pointerdown",e=>{if(e.pointerType!=="mouse")touchAt=Date.now()});
  d.addEventListener("mouseleave",()=>{if(Date.now()-touchAt<1500)return;setTimeout(()=>{if(!pop.matches(":hover"))hideTip()},120)});d.addEventListener("blur",()=>setTimeout(()=>{if(!pop.contains(document.activeElement))hideTip()},120));
  d.addEventListener("click",e=>{e.stopPropagation();(popFor===d&&Date.now()-shownAt>450)?hideTip():showTip(d)})});
pop.addEventListener("mouseleave",hideTip);
document.addEventListener("click",e=>{if(popFor&&!pop.contains(e.target))hideTip()});
addEventListener("scroll",()=>{if(popFor&&Math.abs(scrollY-shownY)>60)hideTip()},{passive:true});

/* ---------- search ---------- */
{const q=$("#q"),res=$("#res"),IDX=window.MG_INDEX||[];let sel=-1;
 if(q){if(innerWidth<600)q.placeholder="Search";
  const norm=s=>s.toLowerCase().normalize("NFKD").replace(/[̀-ͯ]/g,"");
  const run=()=>{const v=norm(q.value.trim());sel=-1;if(!v){res.classList.remove("on");return}
    const words=v.split(/\s+/);
    const hits=IDX.map(e=>{const t=norm(e.t),d=norm(e.d||"");let s=0;for(const w of words){if(t===w)s+=10;else if(t.startsWith(w))s+=6;else if(t.includes(w))s+=4;else if(d.includes(w))s+=1;else return null}
      return [s+(e.k==="topic"?1:0),e]}).filter(Boolean).sort((a,b)=>b[0]-a[0]).slice(0,9);
    res.innerHTML=hits.length?hits.map(([,e])=>`<a href="${esc(MG.base+e.u)}"><span class="kind">${esc(T["k_"+e.k]||e.k)}</span><b>${esc(e.t)}</b>${e.d?`<small>${esc(e.d.slice(0,120))}</small>`:""}</a>`).join("")
      :`<div class="none"><small>${esc((T.noHits||"No match for “%s”.").replace("%s",q.value))}</small></div>`;
    res.classList.add("on")};
  q.addEventListener("input",run);q.addEventListener("focus",run);
  q.addEventListener("keydown",e=>{const a=$$("a",res);if(!a.length)return;
    if(e.key==="ArrowDown"||e.key==="ArrowUp"){e.preventDefault();sel=(sel+(e.key==="ArrowDown"?1:-1)+a.length)%a.length;a.forEach((x,i)=>x.classList.toggle("sel",i===sel));a[sel].scrollIntoView({block:"nearest"})}
    if(e.key==="Enter"){e.preventDefault();(a[sel]||a[0]).click()}});
  document.addEventListener("click",e=>{if(!e.target.closest(".search"))res.classList.remove("on")});
  addEventListener("keydown",e=>{if(e.key==="/"&&document.activeElement.tagName!=="INPUT"&&document.activeElement.tagName!=="TEXTAREA"){e.preventDefault();q.focus()}});
 }}
addEventListener("keydown",e=>{if(e.key==="Escape"){setMenu(false);hideTip();const r=$("#res");r&&r.classList.remove("on")}});

/* ---------- practice: show / hide all ---------- */
$$("[data-open-all]").forEach(b=>b.onclick=()=>$$(b.dataset.openAll==="1"?".q details":".q details").forEach(d=>d.open=b.dataset.openAll==="1"));

/* ---------- quizzes ---------- */
const mixOpts=x=>{if(x.o.some(o=>/\b(above|below|both|neither|all of|none of)\b/i.test(o)))return x;const ix=x.o.map((_,j)=>j);for(let k=ix.length-1;k>0;k--){const r=Math.floor(Math.random()*(k+1));[ix[k],ix[r]]=[ix[r],ix[k]]}return{...x,o:ix.map(j=>x.o[j]),a:ix.indexOf(x.a)}};
const quiz=(el,items)=>{items=items.map(mixOpts);let got=0,done=0;const sc=el.parentElement.querySelector(".score")||el.closest("section")?.querySelector(".score");
  el.innerHTML=items.map((x,i)=>`<div class="qz" data-i="${i}"><p>${x.q}</p><div class="opts">${x.o.map((o,j)=>`<button type="button" data-j="${j}"><span class="l">${"ABCDE"[j]}</span><span>${o}</span></button>`).join("")}</div><div class="fb" aria-live="polite"></div></div>`).join("");
  el.addEventListener("click",e=>{const b=e.target.closest(".opts button");if(!b)return;const qd=b.closest(".qz"),x=items[+qd.dataset.i];if(qd.dataset.done)return;
    qd.dataset.done=1;done++;const ok=+b.dataset.j===x.a;if(ok)got++;
    $$(".opts button",qd).forEach(o=>{if(+o.dataset.j===x.a)o.classList.add("right")});if(!ok)b.classList.add("wrong");
    const fb=$(".fb",qd);fb.innerHTML=`<b class="${ok?"ok":"no"}">${ok?(T.right||"Correct."):(T.wrong||"Not quite.")}</b> ${x.w}${x.from?` <a href="${esc(x.from)}">${esc(x.fromT)}</a>`:""}`;fb.classList.add("on");
    if(sc)sc.textContent=`${got} / ${items.length}`})};
$$(".quiz[data-quiz]").forEach(el=>{try{quiz(el,JSON.parse(el.dataset.quiz))}catch(e){el.textContent="Quiz failed to load."}});

/* ---------- hero ghost: shrink until it touches no text ---------- */
{const g=$(".hero .ghost");if(g){const hero=g.parentElement;
 const fit=()=>{g.style.fontSize="";g.style.display="";if(getComputedStyle(g).display==="none")return;
  const texts=[...hero.querySelectorAll(".crumb>*,h1,.lede,.meta>*,.layers")].flatMap(e=>{const r=document.createRange();r.selectNodeContents(e);return[...r.getClientRects(),e.getBoundingClientRect()].filter(x=>x.width)});
  let fs=parseFloat(getComputedStyle(g).fontSize);
  const hit=()=>{const b=g.getBoundingClientRect();return texts.some(t=>t.left<b.right+12&&b.left-12<t.right&&t.top<b.bottom+6&&b.top-6<t.bottom)};
  let n=0;while(hit()&&fs>40&&n<40){fs*=.9;g.style.fontSize=fs+"px";n++}
  if(hit())g.style.display="none"};
 fit();addEventListener("resize",fit);document.fonts&&document.fonts.ready.then(fit)}}

/* ---------- reveal, progress, toc ---------- */
{const els=$$(".reveal");
 if("IntersectionObserver" in window&&!reduce){const io=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){en.target.classList.add("in");io.unobserve(en.target)}}),{threshold:.04,rootMargin:"0px 0px -5% 0px"});els.forEach(s=>io.observe(s))}
 else els.forEach(s=>s.classList.add("in"));
 if(location.hash)els.forEach(s=>s.classList.add("in"));
 const prog=$("#prog"),links=$$("#toc a");
 const onScroll=()=>{const h=document.documentElement;if(prog)prog.style.width=(h.scrollTop/((h.scrollHeight-h.clientHeight)||1)*100)+"%";
   let cur="";for(const a of links){const s=document.getElementById(a.getAttribute("href").slice(1));if(s&&s.offsetParent!==null&&s.getBoundingClientRect().top<170)cur=a.getAttribute("href")}
   links.forEach(a=>a.classList.toggle("on",a.getAttribute("href")===cur))};
 addEventListener("scroll",onScroll,{passive:true});onScroll();}

/* =====================================================================
   WIDGETS — each reads its own data-* and builds inside its element
   ===================================================================== */
const W={};
const stepper=(id,val,min=0,max=999,label="")=>`<div class="num-in"><label for="${id}">${label}</label><div class="stepper"><button type="button" data-st="-1" aria-label="minus">−</button><input id="${id}" type="number" inputmode="numeric" min="${min}" max="${max}" value="${val}"><button type="button" data-st="1" aria-label="plus">+</button></div></div>`;
const wireSteppers=(el,cb)=>{$$(".stepper",el).forEach(s=>{const i=$("input",s);$$("button",s).forEach(b=>b.onclick=()=>{const v=Math.min(+i.max,Math.max(+i.min,(+i.value||0)+ +b.dataset.st));i.value=v;cb()});i.addEventListener("input",cb)})};
const num=(el,id)=>{const v=+$("#"+id,el).value;return isFinite(v)?v:0};
const r3=v=>Math.round(v*1000)/1000;
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){[a,b]=[b,a%b]}return a||1}
const frac=(n,d)=>{if(!d)return "undefined";const g=gcd(n,d);n/=g;d/=g;return d===1?String(n):`${n}/${d} ≈ ${r3(n/d)}`};

/* --- flashcards --- */
W["flashcards"]=el=>{
 const D=window.MG_CARDS||[];const cats=[...new Set(D.map(c=>c[0]))];
 let known=new Set(JSON.parse(store.get("rg-known")||"[]")),pool=[],i=0,only=false,cat="all";
 el.innerHTML=`<div class="fc-ctrl"><div class="toolbar" style="margin:0"><select class="sel" aria-label="Topic"><option value="all">All topics</option>${cats.map(c=>`<option>${esc(c)}</option>`).join("")}</select><button class="chip" type="button" data-a="only" aria-pressed="false">Only cards to review</button></div><span class="mono" data-o="cnt"></span></div>
  <div class="fc"><div class="fc-card" tabindex="0" role="button" aria-label="Flip card"><div class="fc-face"><span class="mono" data-o="cat"></span><div class="fq" data-o="q"></div><span class="mono">tap to flip</span></div><div class="fc-face back"><span class="mono" data-o="cat2"></span><div class="fa" data-o="a"></div><div class="fnote" data-o="n"></div></div></div></div>
  <div class="fc-ctrl"><div class="toolbar" style="margin:0"><button class="chip" type="button" data-a="prev">← Previous</button><button class="chip" type="button" data-a="next">Next →</button><button class="chip" type="button" data-a="shuf">Shuffle</button></div><div class="toolbar" style="margin:0"><button class="chip" type="button" data-a="again">Review again</button><button class="chip red" type="button" data-a="ok">I know it</button></div></div>
  <div class="meter" style="margin-top:14px"><i></i></div>`;
 const o=k=>$(`[data-o="${k}"]`,el),card=$(".fc-card",el);
 const build=()=>{pool=D.map((c,k)=>k).filter(k=>(cat==="all"||D[k][0]===cat)&&(!only||!known.has(k)));i=Math.min(i,Math.max(0,pool.length-1));show()};
 const show=()=>{card.classList.remove("flip");const k=pool[i];
  $(".meter i",el).style.width=(D.length?known.size/D.length*100:0)+"%";
  if(k===undefined){o("q").textContent="All done here.";o("cat").textContent="";o("a").textContent="";o("n").textContent="";o("cnt").textContent=`${known.size} of ${D.length} known`;return}
  const c=D[k];o("cat").textContent=c[0];o("cat2").textContent=c[0]+(known.has(k)?" · known":"");o("q").textContent=c[1];o("a").textContent=c[2];o("n").textContent=c[3]||"";
  o("cnt").textContent=`${i+1} / ${pool.length} · ${known.size} of ${D.length} known`};
 card.onclick=()=>card.classList.toggle("flip");card.onkeydown=e=>{if(e.key===" "||e.key==="Enter"){e.preventDefault();card.classList.toggle("flip")}};
 const save=()=>store.set("rg-known",JSON.stringify([...known]));
 $(".sel",el).onchange=e=>{cat=e.target.value;i=0;build()};
 $$("[data-a]",el).forEach(b=>b.onclick=()=>{const a=b.dataset.a,k=pool[i];
  if(a==="only"){only=!only;b.setAttribute("aria-pressed",only);i=0;build();return}
  if(a==="prev")i=(i-1+pool.length)%Math.max(1,pool.length);
  if(a==="next")i=(i+1)%Math.max(1,pool.length);
  if(a==="shuf"){for(let x=pool.length-1;x>0;x--){const y=Math.floor(Math.random()*(x+1));[pool[x],pool[y]]=[pool[y],pool[x]]}i=0}
  if(a==="ok"&&k!==undefined){known.add(k);save();if(only){build();return}i=(i+1)%pool.length}
  if(a==="again"&&k!==undefined){known.delete(k);save();i=(i+1)%pool.length}
  show()});
 addEventListener("keydown",e=>{if(!el.isConnected||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName))return;if(e.key==="ArrowRight"){$('[data-a="next"]',el).click()}if(e.key==="ArrowLeft"){$('[data-a="prev"]',el).click()}});
 build();
};

/* --- test me: random mixed quiz --- */
W["testme"]=el=>{
 const ALL=window.MG_QUIZ||[];const parts=[...new Set(ALL.map(q=>q.p))];
 el.innerHTML=`<div class="lab-head"><span class="mono">${ALL.length} questions in the bank</span><div class="toolbar" style="margin:0"><select class="sel" aria-label="Part"><option value="all">All parts</option>${parts.map(p=>`<option>${esc(p)}</option>`).join("")}</select><button class="chip red" type="button">New set of 10</button></div></div><div class="lab-pad"><div class="sh" style="margin:0"><span class="score"></span></div><div class="quiz"></div></div>`;
 const go=()=>{const p=$(".sel",el).value;const pool=ALL.filter(q=>p==="all"||q.p===p).slice();for(let x=pool.length-1;x>0;x--){const y=Math.floor(Math.random()*(x+1));[pool[x],pool[y]]=[pool[y],pool[x]]}
  const set=pool.slice(0,10).map(q=>({...q,from:MG.base+q.u,fromT:"→ "+q.tt}));const qe=$(".quiz",el);const fresh=qe.cloneNode(false);qe.replaceWith(fresh);$(".score",el).textContent="";quiz(fresh,set)};
 $(".chip",el).onclick=go;$(".sel",el).onchange=go;go();
};

