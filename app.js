"use strict";

const cards = [...document.querySelectorAll(".card")];
const search = document.querySelector("#busca");
const category = document.querySelector("#categoria");
const status = document.querySelector("#resultado");
const destination = document.querySelector("#destino");
const form = document.querySelector("#interesse");
const feedback = document.querySelector("#mensagem");
const normalize = (text) => text.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().trim();

function updateResults() {
  const query = normalize(search.value);
  let count = 0;
  for (const card of cards) {
    const title = card.querySelector("h3").textContent;
    const matches = normalize(title).includes(query)
      && (category.value === "todos" || card.dataset.category === category.value);
    card.hidden = !matches;
    if (matches) count += 1;
  }
  status.textContent = count === 0
    ? "Nenhum destino encontrado. Experimente outra busca."
    : count === 1 ? "1 destino disponível." : `${count} destinos disponíveis.`;
}
for (const card of cards) {
  const title = card.querySelector("h3").textContent;
  destination.add(new Option(title, title));
  card.querySelector(".interest").addEventListener("click", () => {
    destination.value = title;
    feedback.textContent = "";
  });
}
search.addEventListener("input", updateResults);
category.addEventListener("change", updateResults);
destination.addEventListener("change", () => { feedback.textContent = ""; });
form.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!form.reportValidity()) return;
  feedback.textContent = `Interesse em ${destination.value} simulado com sucesso. Nenhum dado foi enviado.`;
});
document.querySelector(".filter").hidden = false;
form.hidden = false;
updateResults();
