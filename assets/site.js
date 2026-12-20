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


/* ---------- Research.guide tools ---------- */
const Phi=x=>{const t=1/(1+0.2316419*Math.abs(x)),d=0.3989422804*Math.exp(-x*x/2);let p=d*t*(0.3193815+t*(-0.3565638+t*(1.781478+t*(-1.821256+t*1.330274))));return x>0?1-p:p};
const Qn=p=>{/* inverse normal, Acklam */const a=[-39.69683028665376,220.9460984245205,-275.9285104469687,138.357751867269,-30.66479806614716,2.506628277459239],b=[-54.47609879822406,161.5858368580409,-155.6989798598866,66.80131188771972,-13.28068155288572],c=[-0.007784894002430293,-0.3223964580411365,-2.400758277161838,-2.549732539343734,4.374664141464968,2.938163982698783],d=[0.007784695709041462,0.3224671290700398,2.445134137142996,3.754408661907416];
 if(p<=0)return -Infinity;if(p>=1)return Infinity;const pl=0.02425;let q,r;
 if(p<pl){q=Math.sqrt(-2*Math.log(p));return(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)}
 if(p>1-pl){q=Math.sqrt(-2*Math.log(1-p));return-(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)}
 q=p-0.5;r=q*q;return(((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q/(((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)};
/* t quantile: Cornish-Fisher style expansion, good to ~3 decimals for df >= 2 */
const Qt=(p,v)=>{if(v===1)return Math.tan(Math.PI*(p-0.5));const z=Qn(p),z3=z**3,z5=z**5,z7=z**7;
 return z+(z3+z)/(4*v)+(5*z5+16*z3+3*z)/(96*v*v)+(3*z7+19*z5+17*z3-15*z)/(384*v**3)};
const f3=v=>{if(!isFinite(v))return String(v);const a=Math.abs(v);if(a>0&&a<0.1)return String(+v.toPrecision(3));return (Math.round(v*1000)/1000).toLocaleString("en",{maximumFractionDigits:3})};
const npd=(x,m=0,s=1)=>Math.exp(-(((x-m)/s)**2)/2)/(s*2.5066282746);
const svgCurve=(W,H,x0,x1,ymax,f,a,b,cls)=>{const X=x=>(x-x0)/(x1-x0)*W,Y=y=>H-6-y/ymax*(H-16);let d="",n=120;for(let i=0;i<=n;i++){const x=a+(b-a)*i/n;d+=(i?"L":"M")+X(x).toFixed(1)+","+Y(f(x)).toFixed(1)}
 return cls==="line"?`<path d="${d}" fill="none" stroke="var(--ink)" stroke-width="2"/>`:`<path d="${d}L${X(b).toFixed(1)},${Y(0)}L${X(a).toFixed(1)},${Y(0)}Z" style="${cls}"/>`};
const sel=(id,opts,v)=>`<select class="sel" id="${id}">${opts.map(o=>`<option${o==v?" selected":""}>${o}</option>`).join("")}</select>`;

/* --- CI explorer --- */
W["ci"]=el=>{
 el.innerHTML=`<div class="lab-head"><span class="mono">Confidence interval explorer</span><span class="mono">Change one thing at a time</span></div><div class="lab-pad">
 <div class="calc-grid">${stepper("ciM",7.94,0,1000,"Sample mean x̄")}${stepper("ciS",2.14,0,1000,"Std dev s")}${stepper("ciN",8,2,2000,"Measurements n")}<div class="num-in"><label for="ciC">Confidence</label>${sel("ciC",["80%","90%","95%","99%"],"90%")}</div></div>
 <svg viewBox="0 0 640 90" class="gsvg" data-o="bar"></svg><div class="readout" data-o="out"></div></div>`;
 const go=()=>{const m=+$("#ciM",el).value,s=Math.max(0,+$("#ciS",el).value),n=Math.max(2,Math.round(+$("#ciN",el).value)),c=parseFloat($("#ciC",el).value)/100,a=1-c;
  const small=n<30,q=small?Qt(1-a/2,n-1):Qn(1-a/2),h=q*s/Math.sqrt(n);
  const lo=m-h,hi=m+h,span=Math.max(h*1.6,s*1.2,1e-9),x0=m-span,x1=m+span,X=x=>20+(x-x0)/(x1-x0)*600;
  $('[data-o="bar"]',el).innerHTML=`<line x1="20" y1="60" x2="620" y2="60" stroke="var(--hair2)"/><rect x="${X(lo)}" y="34" width="${X(hi)-X(lo)}" height="18" rx="9" fill="var(--red-soft)" stroke="var(--red)"/><circle cx="${X(m)}" cy="43" r="5" fill="var(--red)"/>
   <text x="${X(lo)}" y="78" text-anchor="middle" class="ft">${f3(lo)}</text><text x="${X(hi)}" y="78" text-anchor="middle" class="ft">${f3(hi)}</text><text x="${X(m)}" y="24" text-anchor="middle" class="ft">x̄ = ${f3(m)}</text>`;
  $('[data-o="out"]',el).innerHTML=`<p><b>${Math.round(c*100)}% CI = (${f3(lo)}, ${f3(hi)})</b>. Half-width = ${small?`t<sub>${f3(1-a/2)}; ${n-1}</sub>`:`z<sub>${f3(1-a/2)}</sub>`} × s/√n = ${f3(q)} × ${f3(s)}/√${n} = <b>${f3(h)}</b>.</p>
   <p class="mono">${small?"n < 30 → t with n − 1 df":"n ≥ 30 → z (normal)"} · try ×4 on n: the width halves · try 99%: wider · double s: twice as wide</p>`};
 wireSteppers(el,go);$("#ciC",el).onchange=go;go()};

/* --- alpha and beta --- */
W["errors"]=el=>{
 el.innerHTML=`<div class="lab-head"><span class="mono">α, β and power · one-sided test</span><span class="mono">H₀: no difference · H₁: true difference Δ</span></div><div class="lab-pad">
 <div class="calc-grid"><div class="num-in"><label for="eA">α (significance level)</label>${sel("eA",["0.10","0.05","0.01","0.001"],"0.05")}</div>${stepper("eD",0.8,0,5,"True difference Δ (in σ)")}${stepper("eN",9,1,400,"Measurements n")}</div>
 <svg viewBox="0 0 640 220" class="gsvg" data-o="g"></svg><div class="readout" data-o="out"></div></div>`;
 const go=()=>{const a=+$("#eA",el).value,D=Math.max(0,+$("#eD",el).value),n=Math.max(1,Math.round(+$("#eN",el).value));
  const sh=D*Math.sqrt(n),c=Qn(1-a),beta=Phi(c-sh),x0=-4,x1=Math.max(6,sh+4),W0=640,H=200,ym=0.45,X=x=>(x-x0)/(x1-x0)*W0;
  let g=svgCurve(W0,H,x0,x1,ym,x=>npd(x),c,x1,"fill:var(--red-soft)")+svgCurve(W0,H,x0,x1,ym,x=>npd(x,sh),x0,c,"fill:var(--amber-soft)")+svgCurve(W0,H,x0,x1,ym,x=>npd(x),x0,x1,"line")+svgCurve(W0,H,x0,x1,ym,x=>npd(x,sh),x0,x1,"line").replace('stroke="var(--ink)"','stroke="var(--mid)" stroke-dasharray="6 5"');
  g+=`<line x1="${X(c)}" y1="12" x2="${X(c)}" y2="${H-6}" stroke="var(--red)" stroke-width="2"/><text x="${X(c)+6}" y="22" class="ft" style="fill:var(--red)">reject H₀ →</text><text x="${X(0)}" y="216" text-anchor="middle" class="ft">H₀ curve</text><text x="${X(sh)}" y="216" text-anchor="middle" class="ft">H₁ curve</text>`;
  $('[data-o="g"]',el).innerHTML=g;
  $('[data-o="out"]',el).innerHTML=`<p>Type I risk <b>α = ${a}</b> (violet tail) · Type II risk <b>β = ${f3(beta)}</b> (amber) · power <b>1 − β = ${f3(1-beta)}</b>.</p><p class="mono">Lower α → the line moves right → β grows. Only a bigger n (or a bigger real Δ) shrinks both.</p>`};
 wireSteppers(el,go);$("#eA",el).onchange=go;go()};

/* --- p-value --- */
W["pvalue"]=el=>{
 el.innerHTML=`<div class="lab-head"><span class="mono">p-value against α</span></div><div class="lab-pad">
 <div class="calc-grid">${stepper("pZ",-2.83,-6,6,"Test statistic z")}<div class="num-in"><label for="pA">α</label>${sel("pA",["0.10","0.05","0.01"],"0.05")}</div><div class="num-in"><label for="pT">H₁</label>${sel("pT",["two-sided ≠","upper >","lower <"],"two-sided ≠")}</div></div>
 <svg viewBox="0 0 640 210" class="gsvg" data-o="g"></svg><div class="readout" data-o="out"></div></div>`;
 $$(".stepper input",el).forEach(i=>i.step="0.01");
 const go=()=>{const z=+$("#pZ",el).value,a=+$("#pA",el).value,t=$("#pT",el).selectedIndex;
  const p=t===0?2*Phi(-Math.abs(z)):t===1?1-Phi(z):Phi(z),cv=t===0?Qn(1-a/2):Qn(1-a),x0=-4.2,x1=4.2,W0=640,H=190,ym=0.45,X=x=>(x-x0)/(x1-x0)*W0;
  const A="fill:var(--red-soft)",P="fill:var(--red)";let g="";
  if(t!==2)g+=svgCurve(W0,H,x0,x1,ym,npd,cv,x1,A);if(t!==1)g+=svgCurve(W0,H,x0,x1,ym,npd,x0,-cv,A);
  const az=Math.abs(z);if(t===0){g+=svgCurve(W0,H,x0,x1,ym,npd,az,x1,P)+svgCurve(W0,H,x0,x1,ym,npd,x0,-az,P)}else if(t===1)g+=svgCurve(W0,H,x0,x1,ym,npd,Math.min(z,x1),x1,P);else g+=svgCurve(W0,H,x0,x1,ym,npd,x0,Math.max(z,x0),P);
  g+=svgCurve(W0,H,x0,x1,ym,npd,x0,x1,"line")+`<line x1="${X(Math.max(x0,Math.min(x1,z)))}" y1="20" x2="${X(Math.max(x0,Math.min(x1,z)))}" y2="${H-6}" stroke="var(--red)" stroke-width="2"/><text x="${X(Math.max(x0+.4,Math.min(x1-.4,z)))}" y="14" text-anchor="middle" class="ft" style="fill:var(--red)">z = ${f3(z)}</text>`;
  $('[data-o="g"]',el).innerHTML=g;const rej=p<a;
  $('[data-o="out"]',el).innerHTML=`<p><b>p = ${p<0.0001?"< 0.0001":f3(p)}</b> (dark area) ${rej?"<":"≥"} α = ${a} (light + dark area) → <b class="${rej?"ok":"no"}">${rej?"reject H₀":"do not reject H₀"}</b>. Critical value ${t===0?"±":""}${f3(t===2?-cv:cv)}.</p><p class="mono">The p-value is the chance of a result at least this extreme if H₀ were true. It is not the chance that H₀ is true.</p>`};
 wireSteppers(el,go);$("#pA",el).onchange=go;$("#pT",el).onchange=go;go()};

/* --- CI coverage simulation --- */
W["coverage"]=el=>{
 el.innerHTML=`<div class="lab-head"><span class="mono">What “90% confidence” means · true μ = 50, n = 10 per experiment</span><div class="toolbar" style="margin:0"><button class="chip red" type="button" data-a="go">Run 20 experiments</button><button class="chip" type="button" data-a="clr">Reset</button></div></div><div class="lab-pad"><svg viewBox="0 0 640 260" class="gsvg" data-o="g"></svg><div class="readout" data-o="out"></div></div>`;
 let hit=0,tot=0;const g=$('[data-o="g"]',el),X=x=>20+(x-38)/24*600;
 const gauss=()=>{let u=0,v=0;while(!u)u=Math.random();while(!v)v=Math.random();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)};
 const run=()=>{let s=`<line x1="${X(50)}" y1="6" x2="${X(50)}" y2="250" stroke="var(--ink)" stroke-dasharray="4 4"/><text x="${X(50)+6}" y="16" class="ft">μ = 50</text>`,h=0;const t=Qt(0.95,9);
  for(let i=0;i<20;i++){const xs=Array.from({length:10},()=>50+8*gauss()),m=xs.reduce((a,b)=>a+b)/10,sd=Math.sqrt(xs.reduce((a,b)=>a+(b-m)**2,0)/9),w=t*sd/Math.sqrt(10),ok=m-w<=50&&50<=m+w;if(ok)h++;
   const y=26+i*11.5;s+=`<line x1="${X(m-w)}" y1="${y}" x2="${X(m+w)}" y2="${y}" stroke="${ok?"var(--mid)":"var(--red)"}" stroke-width="${ok?2:3}"/><circle cx="${X(m)}" cy="${y}" r="3" fill="${ok?"var(--ink)":"var(--red)"}"/>`}
  hit+=h;tot+=20;g.innerHTML=s;$('[data-o="out"]',el).innerHTML=`<p>This round: <b>${h} of 20</b> intervals contain μ. All rounds: <b>${hit} of ${tot}</b> = ${f3(hit/tot*100)}%. Highlighted intervals miss.</p><p class="mono">μ never moves; the intervals do. Over many experiments about 90% catch μ.</p>`};
 $('[data-a="go"]',el).onclick=run;$('[data-a="clr"]',el).onclick=()=>{hit=0;tot=0;run()};run()};

/* --- rank-sum exact distribution --- */
W["ranksum"]=el=>{
 el.innerHTML=`<div class="lab-head"><span class="mono">Wilcoxon rank-sum · exact p by counting</span></div><div class="lab-pad">
 <div class="calc-grid">${stepper("rA",4,1,10,"n_A")}${stepper("rB",6,1,10,"n_B")}<div class="num-in" style="grid-column:span 2"><label for="rR">Ranks held by A (comma separated)</label><input id="rR" class="txt" value="1, 2, 3, 4"></div></div>
 <svg viewBox="0 0 640 200" class="gsvg" data-o="g"></svg><div class="readout" data-o="out"></div></div>`;
 const C=(n,k)=>{let r=1;for(let i=1;i<=k;i++)r=r*(n-k+i)/i;return Math.round(r)};
 const go=()=>{const a=Math.max(1,Math.min(10,Math.round(+$("#rA",el).value))),b=Math.max(1,Math.min(10,Math.round(+$("#rB",el).value))),N=a+b;
  let ranks=$("#rR",el).value.split(/[ ,;]+/).map(Number).filter(x=>x>=1&&x<=N);
  const cnt={};const rec=(start,k,sum)=>{if(!k){cnt[sum]=(cnt[sum]||0)+1;return}for(let r=start;r<=N-k+1;r++)rec(r+1,k-1,sum+r)};rec(1,a,0);
  const tot=C(N,a),keys=Object.keys(cnt).map(Number).sort((x,y)=>x-y),lo=keys[0],hi=keys[keys.length-1],mx=Math.max(...Object.values(cnt));
  const okR=ranks.length===a&&new Set(ranks).size===a,W0=okR?ranks.reduce((x,y)=>x+y,0):null;
  const lowT=okR?keys.filter(k=>k<=W0).reduce((s,k)=>s+cnt[k],0)/tot:0,upT=okR?keys.filter(k=>k>=W0).reduce((s,k)=>s+cnt[k],0)/tot:0,two=Math.min(1,2*Math.min(lowT,upT));
  const X=w=>30+(w-lo)/(Math.max(1,hi-lo))*580,bw=Math.max(2,560/(hi-lo+1)*0.8);let s="";
  keys.forEach(k=>{const h=cnt[k]/mx*150,m2=lo+hi-W0,ext=okR&&(k<=Math.min(W0,m2)||k>=Math.max(W0,m2));s+=`<rect x="${X(k)-bw/2}" y="${170-h}" width="${bw}" height="${h}" rx="1" fill="${ext?"var(--red)":"var(--red-soft)"}" stroke="var(--red)" stroke-width=".6"/>`});
  s+=`<text x="${X(lo)}" y="190" text-anchor="middle" class="ft">${lo}</text><text x="${X(hi)}" y="190" text-anchor="middle" class="ft">${hi}</text><text x="320" y="190" text-anchor="middle" class="ft">rank sum of A</text>`;
  $('[data-o="g"]',el).innerHTML=s;
  $('[data-o="out"]',el).innerHTML=`<p>Ways to split ${N} ranks: <b>C(${N}, ${a}) = ${tot}</b>, all equally likely if H₀ is true. Smallest possible two-sided p = 2/${tot} = <b>${f3(2/tot)}</b> ${2/tot<0.05?"< 0.05, so rejection at 5% is possible":"≥ 0.05, so the test can never reject at 5%"}.</p>`+
   (okR?`<p>Your ranks give W = ${W0}. One-sided p = ${f3(Math.min(lowT,upT))}, two-sided p = <b>${f3(two)}</b> (dark bars).</p>`:`<p class="mono">Enter exactly ${a} different ranks between 1 and ${N}.</p>`)};
 wireSteppers(el,go);$("#rR",el).addEventListener("input",go);go()};

/* --- sample size --- */
W["samplesize"]=el=>{
 el.innerHTML=`<div class="lab-head"><span class="mono">How many measurements? n = (z·s / (e·x̄))²</span></div><div class="lab-pad">
 <div class="calc-grid">${stepper("sM",7.94,0,1e6,"Pilot mean x̄")}${stepper("sS",2.14,0,1e6,"Pilot std dev s")}${stepper("sE",3.5,0,100,"Allowed error ± e (%)")}<div class="num-in"><label for="sC">Confidence</label>${sel("sC",["90%","95%","99%"],"90%")}</div></div><div class="readout" data-o="out"></div></div>`;
 $$(".stepper input",el).forEach(i=>i.step="0.01");
 const go=()=>{const m=+$("#sM",el).value,s=+$("#sS",el).value,e=+$("#sE",el).value/100,c=parseFloat($("#sC",el).value)/100,z=Qn(1-(1-c)/2);
  const n=m>0&&e>0?(z*s/(e*m))**2:NaN;
  $('[data-o="out"]',el).innerHTML=`<p>z = ${f3(z)}, COV = s/x̄ = ${f3(s/m)} → n = (${f3(z)} × ${f3(s/m)} / ${f3(e)})² = ${f3(n)} → <b>${isFinite(n)?Math.ceil(n):"—"} measurements</b> (always round up).</p><p class="mono">Halve e → 4× n. Double s → 4× n. The slide example uses t = 1.895 instead of z and gets 213.</p>`};
 wireSteppers(el,go);$("#sC",el).onchange=go;go()};

/* --- counting --- */
W["counting"]=el=>{
 el.innerHTML=`<div class="lab-head"><span class="mono">Counting calculator</span></div><div class="lab-pad"><div class="calc-grid">${stepper("kN",10,0,40,"n (items)")}${stepper("kK",4,0,40,"k (chosen)")}</div><div class="readout" data-o="out"></div></div>`;
 const fact=n=>{let r=1n;for(let i=2n;i<=BigInt(n);i++)r*=i;return r};
 const go=()=>{const n=Math.max(0,Math.round(+$("#kN",el).value)),k=Math.max(0,Math.round(+$("#kK",el).value));
  if(k>n){$('[data-o="out"]',el).innerHTML=`<p class="mono">k must be ≤ n.</p>`;return}
  const P=fact(n)/fact(n-k),Cc=P/fact(k),fm=x=>x.toString().replace(/\B(?=(\d{3})+(?!\d))/g,",");
  $('[data-o="out"]',el).innerHTML=`<p>n! = <b>${fm(fact(n))}</b> orders of all ${n} items.</p><p>P(${n}, ${k}) = n!/(n−k)! = <b>${fm(P)}</b> ordered picks.</p><p>C(${n}, ${k}) = n!/(k!(n−k)!) = <b>${fm(Cc)}</b> groups, order ignored. Rank-sum test: this is the number of ways to give ${k} of ${n} ranks to A.</p>`};
 wireSteppers(el,go);go()};

/* ---------- topics button morph + progress tracking (saved on this device) ---------- */
(function(){
 var P="rg",K=P+"-done",D=document,R=D.documentElement;
 var q=function(s,r){return(r||D).querySelector(s)},qa=function(s,r){return[].slice.call((r||D).querySelectorAll(s))};
 /* the topics button: swap the single path for three lines that can move */
 var mb=q("#menuBtn");
 if(mb){var sv=q("svg",mb);if(sv&&!sv.classList.contains("mb")){sv.classList.add("mb");sv.innerHTML='<path class="l1" d="M4 7h16"/><path class="l2" d="M4 12h16"/><path class="l3" d="M4 17h10"/>'}
  requestAnimationFrame(function(){requestAnimationFrame(function(){R.classList.add("mb-ready")})})}
 /* progress */
 var get=function(){try{var a=JSON.parse(localStorage.getItem(K)||"[]");return Array.isArray(a)?a:[]}catch(e){return[]}};
 var put=function(a){try{localStorage.setItem(K,JSON.stringify(a))}catch(e){}};
 var file=function(h){return(h||"").split("#")[0].split("?")[0].split("/").pop()};
 var all=[];qa(".side .part a[href]").forEach(function(a){var f=file(a.getAttribute("href"));if(f&&all.indexOf(f)<0)all.push(f)});
 if(!all.length)return;
 var here=file(location.pathname)||"index.html",isTopic=all.indexOf(here)>=0&&!!q(".pager");
 var side=q("#side"),links=q(".side-links",side),box=null;
 if(side){box=D.createElement("div");box.className="prog-box";
  box.innerHTML='<div class="prog-top"><span class="mono">Your progress</span><b class="prog-n"></b></div><div class="prog-bar" role="progressbar" aria-label="Topics studied" aria-valuemin="0"><i></i></div><div class="prog-foot"><span>Saved on this device</span><button type="button" class="prog-reset">Reset</button></div>';
  if(links&&links.nextSibling)side.insertBefore(box,links.nextSibling);else side.insertBefore(box,side.firstChild);
  var rs=q(".prog-reset",box),t=0;
  rs.onclick=function(){if(rs.classList.contains("sure")){clearTimeout(t);put([]);rs.classList.remove("sure");rs.textContent="Reset";paint()}else{rs.classList.add("sure");rs.textContent="Tap again to clear";t=setTimeout(function(){rs.classList.remove("sure");rs.textContent="Reset"},3000)}}}
 var btn=null,pill=null;
 if(isTopic){var row=D.createElement("div");row.className="done-row no-print";
  row.innerHTML='<button type="button" class="chip done-btn" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path class="ck" d="M7.5 12.5l3 3 6-6.5"/></svg><span></span></button><span class="mono" style="color:var(--mid)">Ticks this topic in the sidebar. Saved on this device only.</span>';
  var pg=q(".pager");pg.parentNode.insertBefore(row,pg);btn=q(".done-btn",row);
  var meta=q(".hero .meta");if(meta){pill=D.createElement("button");pill.type="button";pill.className="mono done-pill";meta.appendChild(pill)}
  var tog=function(){var d=get(),i=d.indexOf(here);if(i<0)d.push(here);else d.splice(i,1);put(d);paint()};
  btn.onclick=tog;if(pill)pill.onclick=tog}
 function paint(){var d=get(),n=0;all.forEach(function(f){if(d.indexOf(f)>=0)n++});
  qa(".side .part a[href], .pcard li a[href]").forEach(function(a){a.classList.toggle("is-done",d.indexOf(file(a.getAttribute("href")))>=0)});
  if(box){q(".prog-n",box).textContent=n+" / "+all.length;var b=q(".prog-bar",box);b.setAttribute("aria-valuemax",all.length);b.setAttribute("aria-valuenow",n);q("i",b).style.width=(100*n/all.length)+"%"}
  if(btn){var on=d.indexOf(here)>=0;btn.setAttribute("aria-pressed",on);q("span",btn).textContent=on?"Studied":"Mark this topic as studied";
   if(pill){pill.setAttribute("aria-pressed",on);pill.textContent=on?"✓ studied":"mark as studied"}}}
 paint();
 addEventListener("storage",function(e){if(e.key===K)paint()});
})();

/* ---------- resizable panels + edge docks (desktop with a mouse) ---------- */
(function(){
 var P="rg",D=document,R=D.documentElement,W=window;
 var q=function(s,r){return(r||D).querySelector(s)};
 var side=q("#side"),toc=q("#toc"),shell=q(".shell");
 if(!shell||!side)return;
 var deskq=W.matchMedia("(min-width:1080px)"),mouseq=W.matchMedia("(hover:hover) and (pointer:fine)");
 var fine={get matches(){return deskq.matches&&mouseq.matches}};
 var get=function(k){try{return localStorage.getItem(P+"-"+k)}catch(e){return null}},
     set=function(k,v){try{if(v==null)localStorage.removeItem(P+"-"+k);else localStorage.setItem(P+"-"+k,v)}catch(e){}};
 var vis=function(el){if(!el)return false;var cs=getComputedStyle(el);if(cs.display==="none"||cs.visibility==="hidden")return false;var r=el.getBoundingClientRect();return r.width>40};
 var sideShown=function(){return vis(side)&&!R.classList.contains("side-hidden")};
 /* ----- drag handles ----- */
 function handle(kind){var h=D.createElement("div");h.className="rs-h";h.setAttribute("role","separator");h.setAttribute("aria-orientation","vertical");
  h.title="Drag to resize. Double-click to reset.";D.body.appendChild(h);
  var lo=kind==="side"?200:170,hi=kind==="side"?460:380,prop=kind==="side"?"--side-w":"--toc-w";
  h.addEventListener("pointerdown",function(e){e.preventDefault();h.setPointerCapture(e.pointerId);h.classList.add("on");R.classList.add("rs-drag");
   var mv=function(ev){var b=shell.getBoundingClientRect(),w=kind==="side"?ev.clientX-b.left:b.right-ev.clientX;w=Math.round(Math.max(lo,Math.min(hi,w)));R.style.setProperty(prop,w+"px");place()};
   var up=function(){h.removeEventListener("pointermove",mv);h.removeEventListener("pointerup",up);h.removeEventListener("pointercancel",up);h.classList.remove("on");R.classList.remove("rs-drag");
    var v=parseInt(getComputedStyle(R).getPropertyValue(prop));if(v)set(kind==="side"?"sidew":"tocw",v);place()};
   h.addEventListener("pointermove",mv);h.addEventListener("pointerup",up);h.addEventListener("pointercancel",up)});
  h.addEventListener("dblclick",function(){R.style.removeProperty(prop);set(kind==="side"?"sidew":"tocw",null);setTimeout(place,40)});
  return h}
 var hs=handle("side"),ht=toc?handle("toc"):null;
 function place(){
  var ok=fine.matches;
  if(ok&&sideShown()){var r=side.getBoundingClientRect();hs.style.left=r.right+"px";hs.classList.add("show")}else hs.classList.remove("show");
  if(ht){if(ok&&vis(toc)){var t=toc.getBoundingClientRect();ht.style.left=t.left+"px";ht.classList.add("show")}else ht.classList.remove("show")}
 }
 /* ----- docks ----- */
 function dock(kind){var d=D.createElement("nav");d.className="dock "+(kind==="side"?"l":"r");d.setAttribute("aria-label",kind==="side"?"Topics":"On this page");D.body.appendChild(d);return d}
 var dl=dock("side"),dr=toc?dock("toc"):null;
 function fill(d,kind){
  if(kind==="side"){d.innerHTML='<div class="dock-h"><b>Topics</b><span>rest at the left edge</span></div>'+side.innerHTML;
   d.style.setProperty("--dw",(parseInt(getComputedStyle(R).getPropertyValue("--side-w"))||300)+"px");
   var cur=q("[aria-current]",d);if(cur)setTimeout(function(){cur.scrollIntoView({block:"center"})},30)}
  else{d.innerHTML=toc.innerHTML;
   d.style.setProperty("--dw",(parseInt(getComputedStyle(R).getPropertyValue("--toc-w"))||260)+40+"px")}
  [].forEach.call(d.querySelectorAll("[id]"),function(n){n.removeAttribute("id")})}
 var hl=D.createElement("div");hl.className="edge-hint l";D.body.appendChild(hl);
 var hr=D.createElement("div");hr.className="edge-hint r";D.body.appendChild(hr);
 var timer=0,armed=null,open=null,leaveT=0;
 function canL(){return mouseq.matches&&!sideShown()&&!side.classList.contains("open")}
 function canR(){return mouseq.matches&&dr&&!vis(toc)}
 function show(kind){var d=kind==="side"?dl:dr;fill(d,kind);d.classList.add("open");open=kind;hl.classList.remove("go");hr.classList.remove("go")}
 function hide(){if(dl)dl.classList.remove("open");if(dr)dr.classList.remove("open");open=null;unmag()}
 /* dock magnifier: links swell as the pointer runs along them (like the blade nav) */
 var magL=[];function unmag(){magL.forEach(function(a){a.style.transform="";a.classList.remove("near")});magL=[]}
 function mag(d,y){magL=[].slice.call(d.querySelectorAll("a"));var best=null,bd=1e9;magL.forEach(function(a){var r=a.getBoundingClientRect(),c=r.top+r.height/2,dd=Math.abs(c-y),g=Math.exp(-Math.pow(dd/46,2));a.style.transform="scale("+(1+0.16*g).toFixed(3)+")";if(dd<bd){bd=dd;best=a}});magL.forEach(function(a){a.classList.toggle("near",a===best&&bd<22)})}
 function disarm(){clearTimeout(timer);armed=null;hl.classList.remove("go");hr.classList.remove("go")}
 D.addEventListener("mousemove",function(e){
  if(R.classList.contains("rs-drag"))return;
  var x=e.clientX,w=W.innerWidth,y=e.clientY,inBand=y>70;
  var edge=inBand&&x<=6&&canL()?"side":(inBand&&x>=w-7&&canR()?"toc":null);
  if(open){var d=open==="side"?dl:dr,r=d.getBoundingClientRect();
   var inside=x>=r.left-24&&x<=r.right+24&&y>=r.top-24&&y<=r.bottom+24;
   if(inside||edge===open){clearTimeout(leaveT);leaveT=0;if(!W.matchMedia("(prefers-reduced-motion:reduce)").matches)mag(d,y)}else if(!leaveT)leaveT=setTimeout(function(){hide();leaveT=0},380);
   return}
  if(edge){if(armed!==edge){disarm();armed=edge;(edge==="side"?hl:hr).classList.add("go");timer=setTimeout(function(){show(edge)},450)}}
  else if(armed)disarm()});
 D.addEventListener("mouseleave",disarm);
 D.addEventListener("keydown",function(e){if(e.key==="Escape"&&open)hide()});
 D.addEventListener("click",function(e){if(open&&e.target.closest&&e.target.closest(".dock a"))setTimeout(hide,60)});
 /* ----- keep handles in place ----- */
 var raf=0,later=function(){cancelAnimationFrame(raf);raf=requestAnimationFrame(place)};
 W.addEventListener("resize",later);W.addEventListener("scroll",later,{passive:true});
 shell.addEventListener("transitionend",later);
 new MutationObserver(function(){later();setTimeout(place,460);if(sideShown()&&open==="side")hide()}).observe(R,{attributes:true,attributeFilter:["class"]});
 [deskq,mouseq].forEach(function(m){if(m.addEventListener)m.addEventListener("change",later)});
 place();setTimeout(place,500);
})();

$$("[data-widget]").forEach(el=>{const f=W[el.dataset.widget];if(f){try{f(el);$$("input[type=number]",el).forEach(i=>i.step="any")}catch(e){console.error(e);el.innerHTML='<div class="lab-pad">This tool could not load.</div>'}}});
}
