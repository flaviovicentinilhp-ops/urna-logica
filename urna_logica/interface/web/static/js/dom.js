// Cria elementos sem montar HTML em texto: todo conteúdo entra como texto (CSP e T-WEB-10).

export function el(etiqueta, atributos = {}, ...filhos) {
  return preencher(document.createElement(etiqueta), atributos, filhos);
}

// Largura de um texto como o SVG o desenha (o canvas mede a fonte do sistema com outro espaçamento),
// para pôr rótulos e colunas no lugar. O texto de medida fica no <svg> escondido da página.
let medidor = null;

export function larguraDoTexto(frase, tamanho, peso = 600) {
  if (!medidor) {
    medidor = svg('text', {class: 'medidor'});
    document.querySelector('svg').append(medidor);
  }
  medidor.style.fontSize = `${tamanho}px`;
  medidor.style.fontWeight = peso;
  medidor.textContent = frase;
  return medidor.getComputedTextLength();
}

// Para desenhar SVG: o namespace é o do <svg> que já está na página.
export function svg(etiqueta, atributos = {}, ...filhos) {
  const espaco = document.querySelector('svg').namespaceURI;
  return preencher(document.createElementNS(espaco, etiqueta), atributos, filhos);
}

// Atributos falsos ficam de fora; aoClicar vira um tratador de clique.
function preencher(elemento, atributos, filhos) {
  for (const [nome, valor] of Object.entries(atributos)) {
    if (valor === false || valor === null || valor === undefined) continue;
    if (nome === 'aoClicar') elemento.addEventListener('click', valor);
    else elemento.setAttribute(nome, valor === true ? '' : valor);
  }
  elemento.append(...filhos.flat(Infinity)
    .filter((filho) => filho !== false && filho !== null && filho !== undefined && filho !== ''));
  return elemento;
}
