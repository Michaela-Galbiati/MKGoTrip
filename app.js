"use strict";

const travel = window.MKTRIP || {};
const names = Object.freeze(Object.fromEntries(Object.entries(travel).map(([slug, info]) => [slug, info.name])));
const keys = Object.keys(names);
const stateKey = "mk-go-trip-v2";
const currency = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const normalize = (text) => text.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().trim();

function validDestination(slug) { return keys.includes(slug); }
function validPlan(p) {
  return p && validDestination(p.destination) && Number.isInteger(p.days) && p.days >= 1 && p.days <= 30
    && ["tranquilo", "equilibrado", "intenso"].includes(p.rhythm)
    && typeof p.budget === "number" && Number.isFinite(p.budget) && p.budget >= 0 && p.budget <= 1000000
    && (p.people===undefined || (Number.isInteger(p.people)&&p.people>=1&&p.people<=12))
    && (p.rooms===undefined || (Number.isInteger(p.rooms)&&p.rooms>=1&&p.rooms<=(p.people||1)))
    && (p.costs===undefined || (Array.isArray(p.costs)&&p.costs.length===6&&p.costs.every(x=>Number.isSafeInteger(x)&&x>=0&&x<=100000000)))
    && (p.reserve===undefined || (Number.isInteger(p.reserve)&&p.reserve>=0&&p.reserve<=50));
}
function loadState() {
  try {
    const raw = JSON.parse(sessionStorage.getItem(stateKey) || "{}");
    return {
      favorites: Array.isArray(raw.favorites) ? [...new Set(raw.favorites.filter(validDestination))].slice(0, 3) : [],
      plan: validPlan(raw.plan) ? raw.plan : null,
      query: typeof raw.query === "string" ? raw.query.slice(0, 100) : "",
      category: ["todos", "nacional", "internacional"].includes(raw.category) ? raw.category : "todos",
    };
  } catch { return { favorites: [], plan: null, query: "", category: "todos" }; }
}
let state = loadState();
function save() {
  try { sessionStorage.setItem(stateKey, JSON.stringify(state)); }
  catch { /* A blocked browser storage setting does not prevent same-page use. */ }
}
const feedback = document.querySelector("#selection-status");
function renderSelection(message = "") {
  for (const button of document.querySelectorAll("[data-favorite]")) {
    const slug = button.dataset.favorite;
    const selected = state.favorites.includes(slug);
    button.setAttribute("aria-pressed", String(selected));
    button.textContent = selected ? "Remover seleção" : "Comparar";
    button.setAttribute("aria-label", selected ? `Remover ${names[slug]} da comparação` : `Selecionar ${names[slug]} para comparar`);
  }
  for (const input of document.querySelectorAll("[data-compare-select]")) {
    input.checked = state.favorites.includes(input.dataset.compareSelect);
  }
  for (const element of document.querySelectorAll("[data-favorite-count]")) element.textContent = state.favorites.length;
  for (const card of document.querySelectorAll("[data-compare]")) card.hidden = !state.favorites.includes(card.dataset.compare);
  const empty = document.querySelector("#compare-empty");
  if (empty) empty.hidden = state.favorites.length !== 0;
  if (feedback) feedback.textContent = message;
}
function toggle(slug) {
  if (!validDestination(slug)) return;
  if (state.favorites.includes(slug)) {
    state.favorites = state.favorites.filter(item => item !== slug);
    save(); renderSelection(`${names[slug]} removido da comparação.`);
  } else if (state.favorites.length === 3) {
    renderSelection("Limite de três destinos. Remova um antes de escolher outro.");
  } else {
    state.favorites.push(slug);
    save(); renderSelection(`${names[slug]} selecionado para comparar.`);
  }
}
for (const button of document.querySelectorAll("[data-favorite]")) {
  button.addEventListener("click", () => toggle(button.dataset.favorite));
}
for (const input of document.querySelectorAll("[data-compare-select]")) {
  input.addEventListener("change", () => toggle(input.dataset.compareSelect));
}

const search = document.querySelector("#busca");
const category = document.querySelector("#categoria");
const result = document.querySelector("#resultado");
function filterCards() {
  if (!search || !category || !result) return;
  const query = normalize(search.value);
  let count = 0;
  for (const card of document.querySelectorAll(".cards [data-category]")) {
    const matches = normalize(card.querySelector("h3").textContent).includes(query)
      && (category.value === "todos" || card.dataset.category === category.value);
    card.hidden = !matches;
    if (matches) count += 1;
  }
  result.textContent = count === 0 ? "Nenhum destino encontrado. Experimente outra busca."
    : count === 1 ? "1 destino disponível." : `${count} destinos disponíveis.`;
  state.query = search.value.slice(0, 100);
  state.category = category.value;
  save();
}
if (search && category) {
  search.value = state.query;
  category.value = state.category;
  search.addEventListener("input", filterCards);
  category.addEventListener("change", filterCards);
  filterCards();
}

const track = document.querySelector("#scenario-track");
if (track) {
  const progress = document.querySelector("#scenario-progress");
  const cards = [...track.querySelectorAll(".scenario-card")];
  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const visibleIndex = () => {
    const left = track.getBoundingClientRect().left;
    return Math.max(0, cards.findIndex(card => card.getBoundingClientRect().right > left + 16));
  };
  function step(direction) {
    const index = Math.min(cards.length - 1, Math.max(0, visibleIndex() + direction));
    const target = cards[index].offsetLeft - cards[0].offsetLeft;
    track.scrollTo({left:target,behavior:motion.matches?"auto":"smooth"});
  }
  document.querySelectorAll("[data-scroll]").forEach(button=>button.addEventListener("click",()=>step(Number(button.dataset.scroll))));
  track.addEventListener("keydown",event=>{
    if (event.target!==track||!["ArrowLeft","ArrowRight"].includes(event.key)) return;
    event.preventDefault();step(event.key==="ArrowRight"?1:-1);
  });
  const update=()=>{progress.textContent=track.scrollLeft >= track.scrollWidth-track.clientWidth-4 ? cards.length+" / "+cards.length : (visibleIndex()+1)+" / "+cards.length;};
  track.addEventListener("scroll",update,{passive:true});
  window.addEventListener("resize",update);
  update();
}
const form = document.querySelector("#interesse");
if (form) {
  const byId = id=>document.getElementById(id);
  const destination=byId("destino"), days=byId("dias"), rhythm=byId("ritmo"), budget=byId("budget"), people=byId("pessoas"), rooms=byId("quartos");
  const message=byId("mensagem"), stages=byId("plan-stages"), exportButton=byId("export-plan");
  const titles={tranquilo:"Tranquilo",equilibrado:"Equilibrado",intenso:"Intenso"};
  const costIds=["passagem","hospedagem","alimentacao","transporte","passeios","extras"];
  const costNames=["Passagens ida e volta","Hospedagem","Alimentação","Transporte local","Passeios e ingressos","Extras e taxas"];
  const money=n=>currency.format(n/100);
  const moneyInput=id=>Math.round(byId(id).valueAsNumber*100);
  function costs(plan) {
    const count=plan.people||1, nRooms=plan.rooms||1, nNights=Math.max(0,plan.days-1);
    const a=plan.costs||[0,0,0,0,0,0];
    const values=[a[0]*count,a[1]*nRooms*nNights,a[2]*count*plan.days,a[3]*count*plan.days,a[4]*count*plan.days,a[5]];
    const subtotal=values.reduce((a,b)=>a+b,0);
    const buffer=Math.round(subtotal*(plan.reserve??10)/100);
    return {values,subtotal,buffer,total:subtotal+buffer,count,nRooms,nNights};
  }
  function itinerary(plan) {
    if(!plan) return [];
    const info=travel[plan.destination];
    if(plan.days===1) return [{title:info.days[0][0],parts:[info.days[0][1],info.days[0][2],"Reserve tempo para o retorno."]}];
    const out=[{title:"Chegada e reconhecimento",parts:["Chegada e deslocamento até a hospedagem", "Explorar os arredores, sem compromisso de horário","Jantar e organizar o dia seguinte"]}];
    for(let i=1;i<plan.days-1;i++){
      const base=info.days[i-1];
      if(!base){out.push({title:"Dia flexível",parts:["Revisitar um lugar favorito ou descansar","Tempo livre para atividade confirmada","Revisar o próximo deslocamento"]});continue;}
      const p=[base[1],base[2],base[3]];
      if(plan.rhythm==="tranquilo") p[1]="Tarde livre ou "+base[2].toLowerCase();
      if(plan.rhythm==="intenso") p[2]+="; acrescente uma parada próxima se sobrar tempo.";
      out.push({title:base[0],parts:p});
    }
    out.push({title:"Encerramento e retorno",parts:["Check-out e organização da bagagem","Tempo de margem para deslocamento e eventual conexão","Retorno, conforme horário contratado"]});
    return out;
  }
  function renderPlan(plan) {
    byId("plan-title").textContent=plan?names[plan.destination]:"Ainda sem plano";
    byId("plan-days").textContent=plan?plan.days+" "+(plan.days===1?"dia":"dias"):"—";
    byId("plan-daily").textContent=plan?(plan.budget?currency.format(plan.budget/plan.days):"Não definido"):"—";
    byId("plan-rhythm").textContent=plan?titles[plan.rhythm]:"—";
    byId("cost-breakdown").replaceChildren();
    const overview=byId("cost-per-person"), status=byId("cost-status");
    status.textContent="";
    if(!plan) {
      byId("cost-total").textContent="—";overview.textContent="Preencha os custos para calcular.";
      const li=document.createElement("li");li.textContent="Escolha um destino e simule seu plano.";stages.replaceChildren(li);
      byId("plan-source").textContent="Sugestões ilustrativas; verifique horários, deslocamentos e acesso antes de viajar.";
      exportButton.disabled=true;return;
    }
    const c=costs(plan), hasCosts=c.subtotal>0;
    byId("cost-total").textContent=hasCosts?money(c.total):"Custos não informados";
    overview.textContent=hasCosts?money(Math.round(c.total/c.count))+" por pessoa · "+money(Math.round(c.total/plan.days))+" por dia do grupo · "+c.nNights+" noites, "+c.nRooms+" quarto(s)":"Insira suas cotações ou carregue um exemplo para obter o total.";
    if(hasCosts&&plan.budget) {
      const diff=Math.round(plan.budget*100)-c.total;
      status.textContent=diff>=0?"Dentro do limite · sobra de "+money(diff):"Acima do limite · faltam "+money(-diff);
      status.dataset.level=diff>=0?"ok":"over";
    }
    [...costNames,"Reserva para imprevistos"].forEach((label,i)=>{
      const value=i===6?c.buffer:c.values[i], dt=document.createElement("dt"), dd=document.createElement("dd");
      dt.textContent=label;dd.textContent=money(value);
      const bar=document.createElement("span");bar.className="cost-bar";bar.style.setProperty("--amount",(c.total?value/c.total*100:0)+"%");dd.append(bar);
      byId("cost-breakdown").append(dt,dd);
    });
    stages.replaceChildren(...itinerary(plan).map((day,i)=>{
      const li=document.createElement("li"), top=document.createElement("strong"), dl=document.createElement("dl");
      top.textContent="Dia "+(i+1)+" · "+day.title;
      ["Manhã","Tarde","Noite"].forEach((label,j)=>{let dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent=label;dd.textContent=day.parts[j];dl.append(dt,dd);});
      li.append(top,dl);return li;
    }));
    const a=document.createElement("a");a.href=travel[plan.destination].source;a.textContent=travel[plan.destination].sourceName+" ↗";a.target="_blank";a.rel="noopener noreferrer";
    byId("plan-source").replaceChildren("Agenda ilustrativa. Confira detalhes em ",a,". Verifique acesso, documentação, seguro e horários.");
    exportButton.disabled=false;
  }
  const query=new URLSearchParams(location.search);
  function loadForm(plan) {
    destination.value=plan.destination; days.value=plan.days;rhythm.value=plan.rhythm;budget.value=plan.budget;
    people.value=plan.people||1;rooms.value=plan.rooms||1;
    costIds.forEach((id,i)=>byId(id).value=((plan.costs||[0,0,0,0,0,0])[i]||0)/100);
    byId("reserva").value=plan.reserve??10;
  }
  function applyExample(){
    if(!validDestination(destination.value)){byId("example-status").textContent="Escolha um destino primeiro.";return;}
    const [hotel,food,local,activity,flight]=travel[destination.value].base;
    const profile=byId("perfil").value, factor={economico:.7,conforto:1,premium:1.6}[profile]||1;
    const vals=[flight,hotel*factor,food*factor,local*factor,activity*factor,150*Number(people.value||1)];
    costIds.forEach((id,i)=>byId(id).value=Math.round(vals[i]/5)*5);
    byId("example-status").textContent="Hipóteses de demonstração carregadas. Substitua pelos preços que você encontrar, inclusive passagem e taxas.";
  }
  if(state.plan) {loadForm(state.plan);renderPlan(state.plan);}
  const urlDestination=query.get("destino");
  if(validDestination(urlDestination)) {
    if(state.plan&&state.plan.destination!==urlDestination){state.plan=null;save();renderPlan(null);}
    destination.value=urlDestination;
  }
  for(const [field,key,min,max] of [[days,"dias",1,30],[people,"pessoas",1,12]]) {
    const x=Number(query.get(key));if(Number.isInteger(x)&&x>=min&&x<=max)field.value=x;
  }
  if(query.has("pessoas")) rooms.value=Math.ceil(Number(people.value)/2);
  if(Object.hasOwn(titles,query.get("ritmo")))rhythm.value=query.get("ritmo");
  byId("apply-example").addEventListener("click",applyExample);
  function submitPlan() {
    if(!form.reportValidity())return;
    const plan={destination:destination.value,days:days.valueAsNumber,rhythm:rhythm.value,budget:budget.valueAsNumber,people:people.valueAsNumber,rooms:rooms.valueAsNumber,costs:costIds.map(moneyInput),reserve:byId("reserva").valueAsNumber};
    if(!validPlan(plan)||plan.rooms>plan.people){message.textContent="O número de quartos não pode ultrapassar o de viajantes.";return;}
    state.plan=plan;save();renderPlan(plan);message.textContent="Interesse em "+names[plan.destination]+" simulado com sucesso. Nenhum dado foi enviado.";
  }
  form.addEventListener("submit",event=>{event.preventDefault();submitPlan();});
  if(query.get("exemplo")==="1"&&validDestination(destination.value)){applyExample();submitPlan();query.delete("exemplo");history.replaceState(null,"",location.pathname+"?"+query.toString());}
  form.addEventListener("reset",()=>{state.plan=null;save();renderPlan(null);message.textContent="Plano limpo.";byId("example-status").textContent="";history.replaceState(null,"",location.pathname);});
  form.addEventListener("input",()=>{message.textContent="";});
  exportButton.addEventListener("click",()=>{
    const plan=state.plan;if(!plan)return;
    const c=costs(plan);
    const lines=["MK GO! TRIP · Plano de viagem",names[plan.destination]+" | "+plan.days+" dias | "+c.count+" viajante(s)", "Valores informados/simulados em BRL. Não é cotação nem reserva.", "", ...costNames.map((n,i)=>n+": "+money(c.values[i])),"Reserva: "+money(c.buffer),"Total: "+money(c.total),"Por pessoa: "+money(Math.round(c.total/c.count)),"",...itinerary(plan).map((d,i)=>"Dia "+(i+1)+" · "+d.title+"\n"+["Manhã","Tarde","Noite"].map((n,j)=>n+": "+d.parts[j]).join("\n")),"","Fonte de turismo: "+travel[plan.destination].source];
    const url=URL.createObjectURL(new Blob([lines.join("\n")],{type:"text/plain;charset=utf-8"}));
    const a=document.createElement("a");a.href=url;a.download="mkgotrip-"+plan.destination+".txt";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  window.addEventListener("pageshow",event=>{
    if(!event.persisted)return;state=loadState();const currentQuery=new URLSearchParams(location.search).get("destino");
    if(state.plan&&(!validDestination(currentQuery)||currentQuery===state.plan.destination)){loadForm(state.plan);renderPlan(state.plan);}
    else{form.reset();destination.value=validDestination(currentQuery)?currentQuery:"";renderPlan(null);}
    message.textContent="";
  });
}
const clear = document.querySelector("#clear-session");
if (clear) clear.addEventListener("click", () => {
  state = { favorites: [], plan: null, query: "", category: "todos" };
  save();
  document.querySelector("#clear-status").textContent = "Seleção e plano limpos nesta aba.";
});
renderSelection();
window.addEventListener("pageshow", (event) => {
  if (event.persisted) { state = loadState(); renderSelection(); if (search && category) {
    search.value = state.query; category.value = state.category; filterCards();
  } }
});

if("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches){
  const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{
    if(entry.isIntersecting){entry.target.classList.add("reveal-visible");observer.unobserve(entry.target);}
  }),{threshold:.17});
  document.querySelectorAll(".edition-heading,.day-cards,.planning-links,.routes-grid .scenario-card,.page-intro").forEach(e=>observer.observe(e));
}

;window.__mgMenuOptions={"bg": "#192e45", "fg": "#fff1df", "accent": "#df9c5c", "title": "MK Go! Trip"};
;(()=>{
  if(window.__mgMenuInstalled)return;window.__mgMenuInstalled=true;
  const opts=window.__mgMenuOptions||{}, mobile=matchMedia('(max-width:800px)');
  let original=null,trigger=null,layer=null,scrollBefore='',open=false;
  const label='Menu', cleanName=n=>(n.innerText||n.textContent||'').trim().replace(/\s+/g,' ');
  const init=()=>{
    const nav=document.querySelector('header nav[aria-label], .sidebar nav[aria-label]');
    if(!nav||!nav.querySelector('a[href]')){if(open)close(false);return}
    if(nav===original&&trigger?.isConnected)return;
    if(open)close(false);
    trigger?.remove();original=nav;
    nav.setAttribute('data-mg-menu-source','');document.documentElement.setAttribute('data-mg-menu-ready','');
    const sidebar=!!nav.closest('.sidebar');document.documentElement.classList.toggle('mg-sidebar-menu',sidebar);
    trigger=document.createElement('button');trigger.className='mg-menu-open';trigger.type='button';trigger.setAttribute('aria-expanded','false');trigger.setAttribute('aria-controls','mg-menu-layer');trigger.setAttribute('aria-label','Abrir menu');trigger.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg><span>Menu</span>';
    if(sidebar){const old=document.querySelector('header .mobile-toggle');if(old)old.after(trigger);else document.querySelector('header')?.append(trigger)}
    else nav.before(trigger);
    trigger.addEventListener('click',show);
  };
  function ensure(){
    if(layer)return;
    layer=document.createElement('dialog');layer.className='mg-menu-layer';layer.id='mg-menu-layer';layer.setAttribute('aria-labelledby','mg-menu-title');
    layer.style.setProperty('--mg-nav-bg',opts.bg||'#fefcf9');layer.style.setProperty('--mg-nav-fg',opts.fg||'#18253b');layer.style.setProperty('--mg-nav-accent',opts.accent||'#6ea4ec');
    layer.innerHTML='<div class="mg-menu-head"><strong class="mg-menu-title" id="mg-menu-title"></strong><button type="button" class="mg-menu-close" aria-label="Fechar menu">×</button></div><div class="mg-menu-links"></div>';
    layer.querySelector('.mg-menu-title').textContent=opts.title||label;
    layer.querySelector('.mg-menu-close').addEventListener('click',()=>close(true));
    layer.addEventListener('cancel',e=>{e.preventDefault();close(true)});
    layer.addEventListener('click',e=>{if(e.target===layer){const r=layer.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close(true)}});
    layer.addEventListener('keydown',e=>{if(e.key!=='Tab')return;const all=[...layer.querySelectorAll('button,a[href]')];if(!all.length)return;if(e.shiftKey&&document.activeElement===all[0]){e.preventDefault();all.at(-1).focus()}else if(!e.shiftKey&&document.activeElement===all.at(-1)){e.preventDefault();all[0].focus()}});
    document.body.append(layer);
  }
  function show(){if(open||!mobile.matches||!original?.isConnected)return;
    ensure();const list=layer.querySelector('.mg-menu-links');list.replaceChildren();
    const entries=[...original.querySelectorAll('a[href]')];
    if(original.closest('.sidebar'))entries.push(...original.closest('.sidebar').querySelectorAll('.side-bottom button'));
    for(const item of entries){const kind=item.matches('a')?'a':'button';const link=document.createElement(kind);if(kind==='a')link.href=item.href;else link.type='button';
      link.textContent=cleanName(item)||item.getAttribute('aria-label')||'Opção';if(item.getAttribute('aria-current'))link.setAttribute('aria-current',item.getAttribute('aria-current'));
      link.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();close(false);item.click()});list.append(link)}
    if(typeof layer.showModal!=='function')return;
    open=true;scrollBefore=document.documentElement.style.overflow;document.documentElement.classList.add('mg-menu-scroll');trigger.setAttribute('aria-expanded','true');layer.showModal();layer.querySelector('.mg-menu-close').focus();
  }
  function close(restore=true){if(!open)return;open=false;layer?.close();document.documentElement.classList.remove('mg-menu-scroll');document.documentElement.style.overflow=scrollBefore;trigger?.setAttribute('aria-expanded','false');if(restore&&trigger?.isConnected&&mobile.matches)trigger.focus({preventScroll:true})}
  mobile.addEventListener('change',()=>close(false));window.addEventListener('hashchange',()=>close(false));window.addEventListener('popstate',()=>close(false));
  const run=()=>{init();new MutationObserver(init).observe(document.body,{childList:true,subtree:true})};if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',run,{once:true});else run();
})()

