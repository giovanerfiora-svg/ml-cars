"use strict";

const porId = id => document.getElementById(id);
const form = porId("veiculo");
const km = porId("km");
const controle = porId("controle");
const motor = porId("potencia");
const comparar = porId("comparar");
const preco = porId("preco");
const aviso = porId("aviso");
const referencia = porId("referencia");
const formato = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const motores = document.querySelectorAll(".motores button");
let atual;
let fixo;
let timer;
let versao = 0;

function exibir() {
  preco.value = formato.format(atual.valor);
  aviso.textContent = "";
  comparar.disabled = false;
  comparar.textContent = fixo ? "Encerrar comparação" : "Fixar preço para comparar";
  referencia.hidden = !fixo;
  if (!fixo) return;
  const delta = Math.round((atual.valor - fixo.valor) * 100) / 100;
  aviso.textContent = delta === 0 ? "Altere os dados para comparar" :
    formato.format(Math.abs(delta)) + (delta > 0 ? " a mais" : " a menos");
  referencia.textContent = fixo.perfil + " · " + formato.format(fixo.valor);
}

async function calcular(id) {
  const dados = Object.fromEntries(new FormData(form));
  try {
    const resposta = await fetch("/api/estimar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(dados)
    });
    const resultado = await resposta.json();
    if (id !== versao) return;
    if (!resposta.ok) {
      aviso.textContent = resultado.erro;
      return;
    }
    const perfil = [dados.ano, Number(dados.km).toLocaleString("pt-BR") + " km",
      dados.potencia.replace(".", ",") + " L"].join(" · ");
    atual = { valor: resultado.preco_estimado, perfil };
    exibir();
  } catch {
    if (id === versao) aviso.textContent = "Sem conexão com o servidor. Recarregue a página.";
  }
}

function atualizar() {
  clearTimeout(timer);
  versao++;
  controle.value = km.value || km.min;
  for (const botao of motores) {
    botao.setAttribute("aria-pressed", botao.textContent === motor.value.replace(".", ","));
  }
  preco.value = "—";
  comparar.disabled = !fixo;
  aviso.textContent = "Calculando…";
  if (!form.checkValidity()) {
    aviso.textContent = "Complete os campos e confira a faixa de quilometragem.";
    return;
  }
  timer = setTimeout(calcular, 160, versao);
}

form.addEventListener("submit", evento => evento.preventDefault());
form.addEventListener("input", evento => {
  if (evento.target === controle) km.value = controle.value;
  atualizar();
});
form.addEventListener("reset", () => {
  fixo = null;
  referencia.hidden = true;
  setTimeout(atualizar);
});
for (const botao of motores) {
  botao.onclick = () => {
    motor.value = botao.textContent;
    atualizar();
  };
}
comparar.onclick = () => {
  fixo = fixo ? null : atual;
  if (preco.value !== "—") exibir();
  else {
    referencia.hidden = true;
    comparar.disabled = true;
    comparar.textContent = "Fixar preço para comparar";
  }
};
porId("ajuda").onclick = () => document.querySelector("dialog").showModal();
atualizar();
