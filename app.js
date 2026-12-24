"use strict";

const names = Object.freeze({
  india: "Índia", "new-york": "New York", londres: "Londres", "sao-paulo": "São Paulo",
  "fernando-de-noronha": "Fernando de Noronha", "rio-de-janeiro": "Rio de Janeiro",
});
const keys = Object.keys(names);
const stateKey = "mk-go-trip-v2";
const currency = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const normalize = (text) => text.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().trim();

function validDestination(slug) { return keys.includes(slug); }
function validPlan(p) {
  return p && validDestination(p.destination) && Number.isInteger(p.days) && p.days >= 1 && p.days <= 30
    && ["tranquilo", "equilibrado", "intenso"].includes(p.rhythm)
    && typeof p.budget === "number" && Number.isFinite(p.budget) && p.budget >= 0 && p.budget <= 1000000;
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

const form = document.querySelector("#interesse");
if (form) {
  const destination = document.querySelector("#destino");
  const days = document.querySelector("#dias");
  const rhythm = document.querySelector("#ritmo");
  const budget = document.querySelector("#budget");
  const message = document.querySelector("#mensagem");
  const titles = { tranquilo: "Tranquilo", equilibrado: "Equilibrado", intenso: "Intenso" };
  const stages = document.querySelector("#plan-stages");
  function renderPlan(plan) {
    document.querySelector("#plan-title").textContent = plan ? names[plan.destination] : "Ainda sem plano";
    document.querySelector("#plan-days").textContent = plan ? `${plan.days} ${plan.days === 1 ? "dia" : "dias"}` : "—";
    document.querySelector("#plan-daily").textContent = plan ? (plan.budget ? currency.format(plan.budget / plan.days) : "Não definido") : "—";
    document.querySelector("#plan-rhythm").textContent = plan ? titles[plan.rhythm] : "—";
    const suggestions = !plan ? ["Escolha um destino e simule seu plano."]
      : plan.days === 1 ? ["Organize um percurso curto, com margem para descanso e imprevistos."]
      : [
        "Dia inicial: organizar chegada e escolher prioridades.",
        ...(plan.days > 2 ? [`Dias intermediários: ${plan.rhythm === "tranquilo" ? "reserve um período flexível para cada atividade." : plan.rhythm === "intenso" ? "liste atrações desejadas e confira trajetos antes de organizar a agenda." : "combine explorações e períodos livres de descanso."}`] : []),
        "Último dia: prever tempo de encerramento e retorno.",
      ];
    stages.replaceChildren(...suggestions.map(text => {
      const item = document.createElement("li"); item.textContent = text; return item;
    }));
  }
  const urlDestination = new URLSearchParams(location.search).get("destino");
  if (state.plan) {
    destination.value = state.plan.destination;
    days.value = state.plan.days;
    rhythm.value = state.plan.rhythm;
    budget.value = state.plan.budget;
    renderPlan(state.plan);
  }
  if (validDestination(urlDestination)) {
    destination.value = urlDestination;
    if (state.plan && state.plan.destination !== urlDestination) {
      state.plan = null; save(); renderPlan(null);
    }
  }
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const plan = { destination: destination.value, days: days.valueAsNumber, rhythm: rhythm.value, budget: budget.valueAsNumber };
    if (!validPlan(plan)) return;
    state.plan = plan; save(); renderPlan(plan);
    message.textContent = `Interesse em ${names[plan.destination]} simulado com sucesso. Nenhum dado foi enviado.`;
  });
  form.addEventListener("reset", () => {
    state.plan = null; save(); renderPlan(null); message.textContent = "Plano limpo.";
    history.replaceState(null, "", location.pathname);
  });
  form.addEventListener("input", () => { message.textContent = ""; });
  window.addEventListener("pageshow", (event) => {
    if (!event.persisted) return;
    state = loadState();
    const currentQuery = new URLSearchParams(location.search).get("destino");
    if (state.plan && (!validDestination(currentQuery) || currentQuery === state.plan.destination)) {
      destination.value = state.plan.destination;
      days.value = state.plan.days;
      rhythm.value = state.plan.rhythm;
      budget.value = state.plan.budget;
      renderPlan(state.plan);
    } else {
      destination.value = validDestination(currentQuery) ? currentQuery : "";
      days.value = "5"; rhythm.value = "equilibrado"; budget.value = "0";
      renderPlan(null);
    }
    message.textContent = "";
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
