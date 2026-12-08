# interface-web - checks

Build: `python3 -m compileall -q -x '/(outputs|EP|contexto-urna|\.claude|\.git|\.specs|docs)/' .`
Run suite: `python3 -m unittest -v`
Plan: `.specs/features/interface-web/plan.md`

## Intent

264 checks in 10 slices · 0 one-way doors · 0 open

Um check por critério: Cn prova o critério n. A afirmação é o texto do próprio critério
(com os exemplos), copiado por script, sem paráfrase (AD-021).

## Checks

### W1 - T15 e T16 - servidor e casca: a abertura no navegador e o menu respondendo (P1)

**C1** - WHEN `python3 -m urna_logica` roda com a porta 8765 livre THEN o sistema SHALL escutar em 127.0.0.1:8765, chamar `webbrowser.open` com esse endereço e escrever no terminal "Urna Lógica em http://127.0.0.1:8765/ (Ctrl+C para sair)" (design §11.4; DEC-24; L22) (AC 1)
Proof: run suite | test_c001 (tests.test_web_servidor.TestWebServidor.test_c001) ... ok

**C2** - WHEN a porta 8765 está ocupada THEN o sistema SHALL escutar na primeira porta livre de 8766 a 8775 e escrever esse endereço: com a 8765 presa por um socket do teste, o endereço escrito é http://127.0.0.1:8766/ (design §11.4; DEC-24) (AC 2)
Proof: run suite | test_c002 (tests.test_web_servidor.TestWebServidor.test_c002) ... ok

**C3** - IF as portas de 8765 a 8775 estão todas ocupadas THEN o sistema SHALL escrever "nenhuma porta livre entre 8765 e 8775; use --porta N" e sair com código 1, sem traceback (design §11.4; DEC-24; L22) (AC 3)
Proof: walk - a rota do critério conferido no navegador

**C4** - WHEN `--porta 9000` é dado com a 9000 livre THEN o sistema SHALL escutar só em 127.0.0.1:9000 (design §11.4; DEC-24) (AC 4)
Proof: run suite | test_c004 (tests.test_web_servidor.TestWebServidor.test_c004) ... ok

**C5** - IF `--porta 9000` é dado com a 9000 ocupada THEN o sistema SHALL escrever "porta 9000 ocupada" e sair com código 1, sem tentar outra porta (design §11.4; DEC-24; L22) (AC 5)
Proof: run suite | test_c005 (tests.test_web_servidor.TestWebServidor.test_c005) ... ok

**C6** - WHEN `--sem-navegador` é dado THEN o sistema SHALL subir o servidor sem chamar `webbrowser.open`, conferido por um dublê que registra as chamadas (design §11.4; DEC-24) (AC 6)
Proof: run suite | test_c006 (tests.test_web_servidor.TestWebServidor.test_c006) ... ok

**C7** - WHEN `--texto` é dado THEN o sistema SHALL abrir o menu textual do RF01 sem criar socket: com `socket.socket` trocado por um dublê que lança erro, o menu aparece igual (RNF-06; DEC-24; REQ-GER-09) (AC 7)
Proof: walk - a rota do critério conferido no navegador

**C8** - WHEN o usuário aperta Ctrl+C no terminal do servidor THEN o sistema SHALL fechar o socket e sair com código 0, sem traceback (design §11.4; DEC-24; L22) (AC 8)
Proof: run suite | test_c008 (tests.test_web_servidor.TestWebServidor.test_c008) ... ok

**C9** - WHILE o servidor está no ar, ele SHALL estar ligado só a 127.0.0.1 (`server_address[0] == "127.0.0.1"`), e uma conexão ao IPv4 da máquina fora do loopback, na mesma porta, é recusada (T-WEB-09; DEC-24) (AC 9)
Proof: run suite | test_c009 (tests.test_web_servidor.TestWebServidor.test_c009) ... ok

**C10** - WHEN todo `import` e `from … import` de `urna_logica/` é lido por `ast` THEN cada nome SHALL estar em `sys.stdlib_module_names` ou começar por `urna_logica` (T-WEB-09; REQ-GER-10; RNF-06) (AC 10)
Proof: walk - a rota do critério conferido no navegador

**C11** - WHEN o servidor responde qualquer pedido (página, arquivo, API ou erro) THEN ele SHALL mandar `Content-Security-Policy: default-src 'self'; base-uri 'none'; frame-ancestors 'none'` e `X-Content-Type-Options: nosniff` (design §11.4; T-WEB-10; DEC-24) (AC 11)
Proof: run suite | test_c011 (tests.test_web_servidor.TestWebServidor.test_c011) ... ok

**C12** - WHEN a resposta é de `/api/` THEN o servidor SHALL mandar também `Cache-Control: no-store` e `Content-Type: application/json; charset=utf-8`, com o JSON em UTF-8 sem escapar acentos (design §11.4; DEC-24) (AC 12)
Proof: run suite | test_c012 (tests.test_web_servidor.TestWebServidor.test_c012) ... ok

**C13** - WHEN chega `GET /` THEN o servidor SHALL devolver `static/index.html` com 200 e `Content-Type: text/html; charset=utf-8` (design §11.4; DEC-24) (AC 13)
Proof: run suite | test_c013 (tests.test_web_servidor.TestWebServidor.test_c013) ... ok

**C14** - WHEN chega `GET /static/<caminho>` de um arquivo de `static/` THEN o servidor SHALL devolvê-lo com o tipo da tabela fixa (`.html` → `text/html; charset=utf-8`; `.css` → `text/css; charset=utf-8`; `.js` → `text/javascript; charset=utf-8`; `.svg` → `image/svg+xml`; `.txt` → `text/plain; charset=utf-8`), os mesmos com `mimetypes.guess_type` trocado por um dublê que devolve `text/plain` (design §11.4; DEC-24; Armadilha A12) (AC 14)
Proof: run suite | test_c014 (tests.test_web_servidor.TestWebServidor.test_c014) ... ok

**C15** - IF o cabeçalho `Host` não é `127.0.0.1:<porta>` nem `localhost:<porta>` THEN o servidor SHALL responder 403 com `{"ok": false, "motivo": "host não permitido"}`, também em `GET /`; recusados: `outro.invalid:8765`, `127.0.0.1:9999`, `127.0.0.1.outro.invalid:8765` e `Host` ausente (design §11.4; T-WEB-09; L9) (AC 15)
Proof: run suite | test_c015 (tests.test_web_servidor.TestWebServidor.test_c015) ... ok

**C16** - IF a rota não existe, o caminho sai de `static/` ou aponta para uma pasta THEN o servidor SHALL responder 404 com `{"ok": false, "motivo": "não encontrado"}`, sem listar pasta; recusados, mandados crus por `http.client`: `/static/../dominio/mapa.py`, `/static/../servidor.py`, `/static/../../../dominio/mapa.py`, `/static/%2e%2e/servidor.py`, `/static/..%2fservidor.py`, `/static/css/` e `/api/fase/6/iniciar` (T-WEB-09; Armadilha A13) (AC 16)
Proof: run suite | test_c016 (tests.test_web_servidor.TestWebServidor.test_c016) ... ok

**C17** - IF o método não é o da rota THEN o servidor SHALL responder 405 com `{"ok": false, "motivo": "método não permitido"}` e o cabeçalho `Allow`: `POST /api/estado` → `Allow: GET`; `PUT /`, `DELETE /` e `PATCH /` → `Allow: GET`; `OPTIONS /api/estado` → 405 sem cabeçalho `Access-Control-*` (T-WEB-09; Armadilha A15; L9) (AC 17)
Proof: run suite | test_c017 (tests.test_web_servidor.TestWebServidor.test_c017) ... ok

**C18** - IF uma exceção escapa da `Api` THEN o servidor SHALL responder 500 com `{"ok": false, "motivo": "erro interno"}`, escrever o traceback só no terminal e responder 200 ao pedido seguinte, provado com um dublê da `Api` que lança erro em `GET /api/estado` (DEC-24; L9) (AC 18)
Proof: run suite | test_c018 (tests.test_web_servidor.TestWebServidor.test_c018) ... ok

**C19** - WHEN o servidor acaba de subir THEN `GET /api/estado` SHALL devolver `ok: true`, `motivo ""`, `selos []`, `nomes_selos ["Arquivo", "Custódia", "Rota", "Estados", "Auditoria"]` e `fases` com as chaves "1" a "5" nulas (design §9 e §11.4; DEC-24; L5; L8) (AC 19)
Proof: run suite | test_c019 (tests.test_web_servidor.TestWebServidor.test_c019) ... ok

**C20** - WHERE `static/` é servido, o sistema SHALL NOT carregar nada de fora de 127.0.0.1: nenhum `src=`, `href=`, `url(`, `@import`, `import … from` ou `fetch(` com esquema ou com `//`, e "http://" e "https://" só aparecem como o identificador de namespace "http://www.w3.org/2000/svg" dentro dos arquivos `.svg` e no texto de `static/icones/LICENSE-lucide.txt`; o JavaScript cria SVG com o `namespaceURI` de um `<svg>` da página (T-WEB-10; AD-013; DEC-24) (AC 20)
Proof: run suite | test_c020 (tests.test_web_servidor.TestWebServidor.test_c020) ... ok

**C21** - WHEN `#/?movimento=0` abre no Chrome sem janela THEN o registro de rede SHALL ter só pedidos a 127.0.0.1, e o console SHALL NOT ter erro nem violação de CSP (T-WEB-10; AD-013; DEC-24) (AC 21)
Proof: run suite | test_c021 (tests.test_web_servidor.TestWebServidor.test_c021) ... ok

**C22** - WHEN os arquivos de `static/` são somados THEN o total SHALL ser de no máximo 1 500 000 bytes (T-WEB-10; DEC-24) (AC 22)
Proof: run suite | test_c022 (tests.test_web_servidor.TestWebServidor.test_c022) ... ok

**C23** - WHEN `static/icones/` e `static/css/tokens.css` são comparados com `outputs/identidade/` THEN os 15 SVG, o `LICENSE-lucide.txt` e o `tokens.css` SHALL ser iguais byte a byte, e cada ícone novo (como `fila`, `pilha` e `cadeado-aberto`) SHALL trazer a origem num comentário do SVG (tasks §0 regra 8; identidade §7; T-WEB-10; DEC-26) (AC 23)
Proof: run suite | test_c023 (tests.test_web_servidor.TestWebServidor.test_c023) ... ok

**C24** - WHEN `static/` é varrido THEN ele SHALL NOT ter `<script>` sem `src`, `<style>`, atributo `style=`, atributo `on…=`, `setAttribute('style'`, `eval(`, `new Function(` nem `innerHTML` com texto da API (design §11.4; T-WEB-10; DEC-24) (AC 24)
Proof: run suite | test_c024 (tests.test_web_servidor.TestWebServidor.test_c024) ... ok

**C25** - WHEN `static/` é varrido THEN ele SHALL usar só as pilhas `--fonte` e `--fonte-mono` de `tokens.css`, sem `@font-face`, sem arquivo de fonte e sem as fontes Inter, Roboto ou Space Grotesk (identidade §3, §12 e §13; DEC-26; L29) (AC 25)
Proof: run suite | test_c025 (tests.test_web_servidor.TestWebServidor.test_c025) ... ok

**C26** - WHEN `static/js/` é varrido THEN ele SHALL ter zero `.sort(`, zero motivos de recusa ("fechada (requer", "não é a esperada", "nada a desfazer", "pilha temporária cheia", "fase concluída", "falta: selo", "repetido") e nenhuma lista de arestas, portas, pistas ou registros (tasks §0 regra 8; DEC-25; CLAUDE.md) (AC 26)
Proof: run suite | test_c026 (tests.test_web_servidor.TestWebServidor.test_c026) ... ok

**C27** - WHEN `static/` é varrido por "Lucide" THEN a busca SHALL achar só `static/icones/LICENSE-lucide.txt`, e nenhuma tela mostra nome, logotipo ou marca de terceiros (DEC-26; REQ-GER-01; CLAUDE.md) (AC 27)
Proof: run suite | test_c027 (tests.test_web_servidor.TestWebServidor.test_c027) ... ok

**C28** - WHEN o CSS de `static/` é lido THEN `--algoritmo`, `--algoritmo-tinta` e `--algoritmo-claro` SHALL aparecer só em regras cujo seletor tem a classe `algoritmo` (identidade §1 e §6; DEC-26) (AC 28)
Proof: run suite | test_c028 (tests.test_web_servidor.TestWebServidor.test_c028) ... ok

**C29** - WHEN alguém abre `#/?movimento=0` num servidor novo THEN the system SHALL show a abertura com o sobretítulo "Verídia, 2042 · Comissão Independente de Verificação", o título "Urna Lógica", o subtítulo "O Enigma da Eleição de Verídia", os cinco selos vazados com nome (Arquivo, Custódia, Rota, Estados e Auditoria), o `cadeado` do Cofre com "0 de 5 selos", a frase "Um selo por fase. O Cofre de Verificação só abre com os cinco.", a manchete "Cinco selos. Um cofre. Nenhum palpite.", o menu Jogar 1, Resolver 2, Instruções 3, Resultados 4 e Sair 0 com o foco em Jogar, os comandos "? ajuda" e "P projetor", a nota "Verídia, seus locais, registros e candidatos são fictícios." e nenhum azul, in `.specs/features/interface-web/captures/abertura.png` (T-WEB-11; RF01; REQ-GER-01; DEC-26) (AC 29)
Proof: browser - #/?movimento=0 com movimento=0, salvar `captures/abertura.running.png`
Proof: run suite | test_c029 (tests.test_web_servidor.TestWebServidor.test_c029) ... ok

**C30** - WHEN o jogador aperta 1, 2, 3 ou 4 na abertura THEN o endereço SHALL passar a `#/jogar`, `#/resolver`, `#/instrucoes/1` ou `#/resultados`, respectivamente (RF01; T-MEN-01) (AC 30)
Proof: walk - #/jogar conferido no navegador

**C31** - IF o jogador aperta na abertura um algarismo que não é 1, 2, 3, 4 nem 0 THEN a região `aria-live` SHALL anunciar "opção inválida: escolha 1, 2, 3, 4 ou 0" e a abertura continua na tela (RF01; T-MEN-01) (AC 31)
Proof: walk - a rota do critério conferido no navegador

**C32** - IF o endereço está fora da gramática de rotas, como `#/xyz`, THEN o sistema SHALL mostrar "Endereço desconhecido: #/xyz" e o botão "Voltar ao menu", que leva a `#/` (REQ-GER-09; L20) (AC 32)
Proof: walk - #/xyz conferido no navegador

**C33** - WHILE qualquer tela está aberta, o sistema SHALL desenhar um palco de 1920 × 1080 escalado por `transform: scale(…)` para caber na janela, centralizado e sem barra de rolagem, em 1920 × 1080 e em 1280 × 720 (identidade §4; T-WEB-12; DEC-26) (AC 33)
Proof: walk - a rota do critério conferido no navegador

**C34** - WHILE qualquer tela está aberta, cada nó de texto do palco SHALL ter `getComputedStyle(…).fontSize` de 20 px ou mais, medido antes da escala (identidade §3 e §10; T-WEB-12; DEC-26) (AC 34)
Proof: walk - a rota do critério conferido no navegador

**C35** - WHILE o tema escuro do sistema está emulado (`prefers-color-scheme: dark`), a captura da abertura SHALL ser igual, pixel a pixel, à do tema claro (identidade §10 e §12; DEC-26) (AC 35)
Proof: walk - a rota do critério conferido no navegador

**C36** - WHEN o jogador aperta P THEN o sistema SHALL ligar o modo projetor (fios de 3 px, `--mut` trocado por `--ink-2`, coluna lateral só com manchete e placar, velocidade padrão de 0,75×), e P de novo o desliga (identidade §10; T-WEB-12; DEC-26) (AC 36)
Proof: walk - a rota do critério conferido no navegador

**C37** - WHEN um controle recebe foco pelo teclado THEN o sistema SHALL desenhar nele um contorno de 3 px em tinta, afastado 3 px (identidade §10 e §11; T-WEB-12) (AC 37)
Proof: walk - a rota do critério conferido no navegador

**C38** - WHILE qualquer tela além da abertura está aberta, a faixa superior SHALL mostrar os cinco pontos, o `cadeado` e "<n> de 5 selos", com cheio exatamente o ponto de cada número de `selos`: com um dublê da API que devolve `selos [3]`, só o terceiro ponto fica cheio e o texto é "1 de 5 selos"; na abertura, os selos aparecem com nome no corpo (identidade §5; DEC-26; Armadilha A19) (AC 38)
Proof: walk - a rota do critério conferido no navegador

**C39** - WHEN um evento `{"t": "selo", "i": 3}` é reproduzido THEN o terceiro ponto SHALL encher em 0,6 s e a manchete SHALL anunciar "Selo 3 recuperado: Rota", com o nome tirado de `nomes_selos`, provado com um dublê da API (identidade §5; DEC-27; L20) (AC 39)
Proof: walk - a rota do critério conferido no navegador

**C40** - WHEN um botão é desenhado THEN ele SHALL ter altura mínima de 56 px, raio de 8 px e o atalho escrito ao lado, como "U desfazer", cheio em tinta na ação principal e só texto na secundária (identidade §5; DEC-26) (AC 40)
Proof: walk - a rota do critério conferido no navegador

**C41** - IF a API responde 4xx ou 500 THEN o sistema SHALL mostrar o `motivo` da resposta, como "campo inválido: politica", e manter a última tela desenhada, provado com um dublê da API (RNF-03; DEC-24; L9) (AC 41)
Proof: run suite | test_c041 (tests.test_web_servidor.TestWebServidor.test_c041) ... ok

**C42** - WHERE uma fixture de `tests/web/fixtures/` corresponde a uma rota que a API já serve, a fixture SHALL ser igual à resposta real dessa rota, menos `tempo_ms` (tasks §2 T16; DEC-25; L31) (AC 42)
Proof: run suite | test_c042 (tests.test_web_servidor.TestWebServidor.test_c042) ... ok

**C43** - WHEN a fatia W1 fecha THEN `docs/notas/T16.md` SHALL existir com a seção "Para explicar na apresentação" (a ideia, a complexidade e onde o código está) (tasks §0 regra 4; REQ-IAG-02; CLAUDE.md) (AC 43)
Proof: walk - a rota do critério conferido no navegador

**C44** - WHILE as fatias W1 a W10 são construídas, cada commit de fatia SHALL acrescentar a `docs/uso_iag.md` uma linha com as 6 colunas do §14.4 do EP (número, ferramenta e data, objetivo, trecho aproveitado, alterações e como foi validado) (tasks §0 regra 5; REQ-IAG-01; CLAUDE.md) (AC 44)
Proof: walk - a rota do critério conferido no navegador

**C45** - WHEN uma tela abre sem `movimento=0` e sem `prefers-reduced-motion: reduce` THEN o sistema SHALL fazer uma entrada orquestrada: a manchete, depois o visual principal e por fim os números, com 70 ms entre o início de uma revelação e o da seguinte, cada revelação de 0,6 a 1,4 s e a curva `--curva-entra`; em `document.getAnimations()`, no Resolver de S1 com BFS, a manchete começa em t, o mapa e a árvore em t + 70 ms e o placar em t + 140 ms (início = `startTime` mais o `delay` do efeito), cada `duration` fica entre 600 e 1 400 ms e o `easing` é `cubic-bezier(0.22, 1, 0.36, 1)`; numa tela sem números, entram só a manchete e o visual; com `movimento=0` ou `prefers-reduced-motion: reduce`, a tela SHALL aparecer já no lugar, sem animação de entrada (identidade §8.1, §8.2 e §8.5; DEC-27) (AC 45)
Proof: walk - a rota do critério conferido no navegador

**C46** - WHEN o endereço passa de uma tela a outra, como de `#/` para `#/jogar` pela tecla 1, THEN a tela anterior SHALL sair em 0,3 s com a curva `--curva-sai`, animando só `opacity` e `transform`, e a entrada da tela nova (critério 45) SHALL começar depois do fim da saída: em `document.getAnimations()`, a saída tem `duration` 300 ms e `easing` `cubic-bezier(0.55, 0, 1, 0.45)`, e o início da manchete nova não é anterior ao fim da saída; com `movimento=0` ou `prefers-reduced-motion: reduce`, a troca SHALL ser imediata, sem animação de saída (identidade §8.1, §8.2 e §8.5; DEC-27) (AC 46)
Proof: walk - #/ conferido no navegador

### W2 - T15 e T17 - Fase 3 com S0 e S1 jogável no navegador (P1)

**C47** - IF um `POST` chega sem `Content-Type: application/json` THEN o servidor SHALL responder 415 com `{"ok": false, "motivo": "envie Content-Type: application/json"}`; `application/json; charset=utf-8` também vale (design §11.4; T-WEB-09; L9) (AC 47)
Proof: run suite | test_c047 (tests.test_web_fase3.TestWebFase3.test_c047) ... ok

**C48** - IF o corpo de um `POST` não é um objeto JSON em UTF-8 THEN o servidor SHALL responder 400 com `{"ok": false, "motivo": "JSON malformado"}`; exemplos: `{"acao":`, `[1,2]` e o byte `\xff` (design §11.4; T-WEB-09) (AC 48)
Proof: run suite | test_c048 (tests.test_web_fase3.TestWebFase3.test_c048) ... ok

**C49** - IF um campo do corpo foge do contrato da rota THEN a API SHALL responder 400 com `{"ok": false, "motivo": "campo inválido: <campo>"}` sem tocar em sessão nem progresso: `{"cenario": "s9"}` em `/api/fase/3/iniciar` → "campo inválido: cenario"; `/api/fase/3/acao` sem `acao` → "campo inválido: acao" (design §11.4; DEC-24; L9) (AC 49)
Proof: run suite | test_c049 (tests.test_web_fase3.TestWebFase3.test_c049) ... ok

**C50** - IF a ação é bem formada e o domínio a recusa THEN a API SHALL responder 200, não 4xx: `{"tipo": "MOVER", "destino": "F"}` a partir de A em S1 volta `ok: false`, `resultado "BLOQUEADO"` e `motivo "sem conexão"` (design §11.4; T-S1-03; DEC-25) (AC 50)
Proof: walk - a rota do critério conferido no navegador

**C51** - IF um pedido tem mais de um defeito THEN o servidor SHALL responder pelo primeiro na ordem Host 403, rota 404, método 405, `Content-Type` 415, JSON 400 e campo 400: `GET /api/fase/3/acao` com `Host: outro.invalid:8765` → 403; `POST /api/fase/6/iniciar` sem `Content-Type` → 404 (T-WEB-09; DEC-24; L9) (AC 51)
Proof: run suite | test_c051 (tests.test_web_fase3.TestWebFase3.test_c051) ... ok

**C52** - IF chega `GET /api/fase/3/acao` THEN o servidor SHALL responder 405 com `{"ok": false, "motivo": "método não permitido"}` e `Allow: POST` (T-WEB-09; DEC-24) (AC 52)
Proof: run suite | test_c052 (tests.test_web_fase3.TestWebFase3.test_c052) ... ok

**C53** - WHEN chega `POST /api/fase/3/iniciar` com `{"cenario": "s1"}` THEN a API SHALL responder `ok: true`, `resultado null`, `eventos []`, `estado` com `cenario "s1"`, `pos "A"`, `pistas []`, `portas []`, `k 0`, `energia 6`, `chave [0,0,0,0,6]`, `trilha []` e `historico []`, e `saidas` com `MOVER(B)` e `MOVER(C)`, as duas com `ok: true` (T-S1-01; T-SES-02; design §11.4) (AC 53)
Proof: run suite | test_c053 (tests.test_web_fase3.TestWebFase3.test_c053) ... ok

**C54** - WHEN uma rota `/api/fase/3/…` responde 200 THEN o corpo SHALL ter as oito chaves `ok`, `motivo`, `resultado`, `aviso`, `estado`, `saidas`, `eventos` e `selos`, com `motivo ""` quando `ok` é verdadeiro e `aviso ""` sem aviso (tasks §3; design §11.4; DEC-25) (AC 54)
Proof: run suite | test_c054 (tests.test_web_fase3.TestWebFase3.test_c054) ... ok

**C55** - WHEN S0 está em `(B, ∅, ∅, 0, 3)` e chega `MOVER(F)` THEN a API SHALL responder 200 com `ok: false`, `resultado "BLOQUEADO"`, `motivo "porta AUT@BF fechada (requer AUT)"` e `eventos []`, com o corpo de `GET /api/estado` idêntico antes e depois e um `desfazer` seguinte desfazendo o `MOVER(B)` (T-WEB-05; T-S0-02; T-SES-01; AD-008) (AC 55)
Proof: run suite | test_c055 (tests.test_web_fase3.TestWebFase3.test_c055) ... ok

**C56** - WHEN S0 está em `(B, ∅, ∅, 0, 3)` THEN `saidas` SHALL ser, nesta ordem, `MOVER(A)` livre, `MOVER(D)` livre e `MOVER(F)` com `ok: false` e "porta AUT@BF fechada (requer AUT)" (design §11.2 e §11.4; T-WEB-01; AD-008) (AC 56)
Proof: walk - a rota do critério conferido no navegador

**C57** - IF `POST /api/fase/3/desfazer` chega com a Fase 3 iniciada e sem histórico THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "nada a desfazer" (T-WEB-05; T-SES-03) (AC 57)
Proof: run suite | test_c057 (tests.test_web_fase3.TestWebFase3.test_c057) ... ok

**C58** - WHEN S1 recebe `MOVER` B, D e F pela API THEN `resultado` SHALL ser `ACEITO`, `ACEITO` e `OBJETIVO`, sem evento `selo` e com `selos` ainda `[]`, porque o selo 3 é de S2 (T-SES-05; REQ-TST-10; design §9) (AC 58)
Proof: walk - a rota do critério conferido no navegador

**C59** - WHILE a Fase 3 está concluída, WHEN chega `MOVER(D)` ou `desfazer` THEN a API SHALL responder 200 com `BLOQUEADO` e "fase concluída", e `reiniciar` e `GET /api/estado` continuam valendo (T-SES-05; AD-014) (AC 59)
Proof: run suite | test_c059 (tests.test_web_fase3.TestWebFase3.test_c059) ... ok

**C60** - WHEN chega `POST /api/fase/3/reiniciar` depois de B e D em S1 THEN a API SHALL voltar ao estado `(A, ∅, ∅, 0, 6)` com `historico []`, `resultado null` e `eventos []`, e `selos` fica igual (RF02; REQ-GER-05; REQ-GER-06; T-SES-04) (AC 60)
Proof: run suite | test_c060 (tests.test_web_fase3.TestWebFase3.test_c060) ... ok

**C61** - IF `acao`, `desfazer` ou `reiniciar` chega para a Fase 3 antes de `iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "fase 3 não iniciada" (DEC-25; L9) (AC 61)
Proof: walk - a rota do critério conferido no navegador

**C62** - WHILE a Fase 3 está em andamento, `GET /api/estado` SHALL trazer em `fases["3"]` o `estado` e as `saidas` da última resposta 200 da Fase 3 (design §11.4; DEC-24; L5) (AC 62)
Proof: run suite | test_c062 (tests.test_web_fase3.TestWebFase3.test_c062) ... ok

**C63** - WHEN cada estado não objetivo alcançável de S0 e de S1 é reproduzido pela API e cada ação candidata é tentada por `POST /api/fase/3/acao` e desfeita THEN as ações aceitas SHALL ser as de `sucessores`, e `saidas` traz o mesmo conjunto, com o motivo de cada recusa igual ao de `validar` (T-WEB-01; T-INT-01; T-MAP-03) (AC 63)
Proof: run suite | test_c063 (tests.test_web_fase3.TestWebFase3.test_c063) ... ok

**C64** - WHEN uma jogada é aceita THEN refazer os eventos sobre o estado anterior SHALL dar o `estado` da resposta: `andar` troca `pos` e `energia` e põe `para` no fim da `trilha`, `pista` acrescenta a pista, `porta` acrescenta a porta e `mecanismo` não muda campo (T-WEB-01; design §11.5; DEC-25) (AC 64)
Proof: run suite | test_c064 (tests.test_web_fase3.TestWebFase3.test_c064) ... ok

**C65** - WHEN S1 está em `(B, ∅, ∅, 0, 5)` e recebe `MOVER(D)` THEN `eventos` SHALL ser exatamente `[{"t":"andar","de":"B","para":"D","energia":4}, {"t":"pista","id":"AUT"}, {"t":"porta","id":"AUT@DF"}, {"t":"porta","id":"AUT@EF"}]`, e o estado tem `pos "D"`, `pistas ["AUT"]`, `portas ["AUT@DF","AUT@EF"]`, `k 0`, `energia 4` e `chave [3,1,3,0,4]` (T-S1-02; design §11.5; L12) (AC 65)
Proof: walk - a rota do critério conferido no navegador

**C66** - WHEN a ficha volta a um vértice cuja pista já foi coletada THEN `eventos` SHALL ter só o `andar`: em S1, na sequência B, D, B, D, a quarta resposta traz só `{"t":"andar","de":"B","para":"D","energia":2}` (design §11.5; DEC-25; L12) (AC 66)
Proof: run suite | test_c066 (tests.test_web_fase3.TestWebFase3.test_c066) ... ok

**C67** - WHEN `desfazer` reverte um `MOVER` THEN `eventos` SHALL ser um único `andar` no sentido inverso, com a energia restaurada: em S1, depois de B e D, `desfazer` devolve `[{"t":"andar","de":"D","para":"B","energia":5}]` e o estado `(B, ∅, ∅, 0, 5)` com `chave [1,0,0,0,5]` (design §11.5; T-SES-02; L12) (AC 67)
Proof: walk - a rota do critério conferido no navegador

**C68** - WHEN chega `GET /api/cenario/s1` THEN a API SHALL responder `ok: true` e `cenario` com `id`, `nome`, os 6 `vertices` com `x` e `y` dentro da caixa 0 0 1200 800, as 7 `arestas`, as `portas` com `id`, `aresta` e `requisito`, `inicio "A"`, `destino "F"` e `energia_inicial 6` (design §7.2; AD-010; DEC-25; L3) (AC 68)
Proof: run suite | test_c068 (tests.test_web_fase3.TestWebFase3.test_c068) ... ok

**C69** - IF chega `GET /api/cenario/s9` THEN a API SHALL responder 404 com `{"ok": false, "motivo": "não encontrado"}` (T-WEB-09; L3; L9) (AC 69)
Proof: run suite | test_c069 (tests.test_web_fase3.TestWebFase3.test_c069) ... ok

**C70** - WHEN uma tela de fase abre sem `cenario` nem `jogadas` na rota THEN o sistema SHALL retomar a partida da sessão lida em `GET /api/estado` ou, sem partida, chamar `iniciar`; na Fase 3 sem partida, mostra as abas de mapa sem mapa e chama `iniciar` com o cenário da aba escolhida (design §11.4; DEC-25; L5) (AC 70)
Proof: run suite | test_c070 (tests.test_web_fase3.TestWebFase3.test_c070) ... ok

**C71** - WHEN uma rota traz `cenario` ou `jogadas` THEN o sistema SHALL chamar `iniciar` e depois a API uma vez por ficha de `jogadas`, na ordem, seguindo depois de uma recusa, e mostrar a tela da última resposta (identidade §4; design §11.6; DEC-25; L6) (AC 71)
Proof: run suite | test_c071 (tests.test_web_fase3.TestWebFase3.test_c071) ... ok

**C72** - WHEN o jogador faz uma jogada THEN o endereço SHALL passar, por `history.replaceState`, a uma rota que reproduz a tela atual: depois de B e D em S1, `#/fase/3?cenario=s1&jogadas=B,D` (identidade §4; design §11.6; DEC-25; L6) (AC 72)
Proof: walk - #/fase/3?cenario=s1&jogadas=B,D conferido no navegador

**C73** - WHEN `#/jogar` abre THEN o sistema SHALL listar as fases 1 a 5 nessa ordem, a da narrativa, com os títulos "O Arquivo Embaralhado", "A Central de Triagem", "O Mapa das Seções", "O Cofre dos Estados" e "A Auditoria Final" e a situação de cada uma (concluída quando o selo dela está em `selos`; em andamento quando `fases[n]` não é nulo), e as teclas 1 a 5 SHALL abrir `#/fase/<n>` em qualquer ordem, sem impor a da lista: com `selos` [], a tecla 4 abre `#/fase/4` sem recusa, e a 5 abre a Fase 5 travada, com o motivo (critério 218) (RF01; SUG-01; DEC-15; AMB-15; design §11.1) (AC 73)
Proof: walk - #/jogar conferido no navegador

**C74** - WHEN a Fase 3 abre num cenário THEN o sistema SHALL buscar `GET /api/cenario/<id>` e desenhar o mapa em SVG com os `x` e `y` dele, um `cadeado` em cada aresta de porta fechada, a ficha (`pessoa`), `casa` em A, `alvo` em F, a energia em segmentos, a trilha e a chave como o único texto em mono (identidade §3 e §9.4; DEC-26; L2; L3) (AC 74)
Proof: run suite | test_c074 (tests.test_web_fase3.TestWebFase3.test_c074) ... ok

**C75** - WHEN o jogador clica num vértice, aperta a letra dele ou escolhe uma saída com as setas e Enter THEN o sistema SHALL mandar `MOVER {destino}` e desenhar o `estado` da resposta (identidade §9.4 e §10; DEC-25; L24) (AC 75)
Proof: run suite | test_c075 (tests.test_web_fase3.TestWebFase3.test_c075) ... ok

**C76** - WHEN `saidas` chega THEN a coluna lateral SHALL listar cada saída com o destino e, se recusada, o motivo de `validar` sem mudança, como "F: porta AUT@BF fechada (requer AUT)" (design §11.2; identidade §9.4; AD-008; REQ-GER-04) (AC 76)
Proof: walk - a rota do critério conferido no navegador

**C77** - WHEN um `andar` é reproduzido THEN a ficha SHALL andar pela aresta de `de` até `para`, um segmento de energia esvazia e a trilha se desenha atrás por `stroke-dashoffset`, em 0,6 s (identidade §8 e §9.4; DEC-27) (AC 77)
Proof: walk - a rota do critério conferido no navegador

**C78** - WHEN `pista` e `porta` são reproduzidos THEN a pista SHALL aparecer na ficha com a marca da cor dela (`--dado-1` para AUT, `--dado-2` para SEQ) e o rótulo escrito, e o `cadeado` da aresta da porta se abre (identidade §6 e §9.4; DEC-27) (AC 78)
Proof: walk - a rota do critério conferido no navegador

**C79** - WHEN uma resposta com eventos chega THEN o sistema SHALL reproduzir os eventos e, no fim, redesenhar a tela a partir do `estado` da resposta: com um dublê da API que devolve `energia 9` depois de um `andar` com `energia 4`, o último quadro mostra 9 (identidade §8.3; DEC-25; T-WEB-12; Armadilha A1) (AC 79)
Proof: run suite | test_c079 (tests.test_web_fase3.TestWebFase3.test_c079) ... ok

**C80** - WHEN a rota leva `movimento=0`, ou o navegador pede `prefers-reduced-motion: reduce`, THEN o sistema SHALL trocar o estado sem deslocamento e mostrar as contagens prontas, e as capturas de `#/fase/3?cenario=s1&jogadas=B,D` com `movimento=0`, depois de End e no fim da animação completa são iguais pixel a pixel (identidade §8.3 e §8.5; design §11.6; T-WEB-12) (AC 80)
Proof: walk - #/fase/3?cenario=s1&jogadas=B,D conferido no navegador

**C81** - WHILE uma animação roda, o sistema SHALL animar só `transform`, `opacity` e `stroke-dashoffset`, sem duração abaixo de 0,3 s e com revelações de 0,6 a 1,4 s (identidade §8.1 e §8.6; DEC-27) (AC 81)
Proof: walk - a rota do critério conferido no navegador

**C82** - WHEN uma resposta de jogada chega THEN o sistema SHALL anunciar numa única região `aria-live="polite"` o texto "<resultado>: <motivo ou aviso>", ou só "<resultado>" quando os dois estão vazios, como "BLOQUEADO: porta AUT@BF fechada (requer AUT)" (identidade §10; T-WEB-12) (AC 82)
Proof: run suite | test_c082 (tests.test_web_fase3.TestWebFase3.test_c082) ... ok

**C83** - WHEN o jogador aperta U, R ou Esc numa tela de fase THEN o sistema SHALL, respectivamente, chamar `desfazer`, pedir confirmação e chamar `reiniciar` só com R de novo, e voltar para `#/`; num campo de texto, as teclas só escrevem (identidade §10; REQ-GER-06; L24) (AC 83)
Proof: walk - #/ conferido no navegador

**C84** - WHEN o jogador escolhe S0 ou S1 nas abas de mapa durante uma partida THEN o sistema SHALL pedir a confirmação "Trocar de mapa reinicia a Fase 3." e, confirmada, chamar `iniciar` com o cenário novo (REQ-GER-05; L5; L20) (AC 84)
Proof: walk - a rota do critério conferido no navegador

**C85** - WHEN S1 chega a F THEN a manchete SHALL dizer "Rota concluída: A → B → D → F", montada da trilha de `estado` com `inicio` na frente, sem anúncio de selo (design §9; REQ-GER-09; L20) (AC 85)
Proof: walk - a rota do critério conferido no navegador

**C86** - WHEN alguém abre `#/fase/3?cenario=s1&movimento=0` num servidor novo THEN the system SHALL show a Fase 3 em S1 no início, com o sobretítulo "FASE 3 · O MAPA DAS SEÇÕES", o mapa de 6 vértices e 7 arestas, os cadeados em D–F e E–F, a ficha em A, a energia 6 de 6, a chave (0,0,0,0,6) e as saídas B e C livres, in `.specs/features/interface-web/captures/fase3-s1-inicial.png` (T-WEB-11; DEC-26) (AC 86)
Proof: browser - #/fase/3?cenario=s1&movimento=0 com movimento=0, salvar `captures/fase3-s1-inicial.running.png`
Proof: run suite | test_c256 (tests.test_web_telas.TestWebTelas.test_c256) ... ok

**C87** - WHEN alguém abre `#/fase/3?cenario=s1&jogadas=B,D&movimento=0` num servidor novo THEN the system SHALL show a ficha em D com a pista AUT, D–F e E–F abertas, a trilha A → B → D, a energia 4 de 6, a chave (3,1,3,0,4), ACEITO e as saídas B, C e F livres, in `.specs/features/interface-web/captures/fase3-s1-bd.png` (T-WEB-11; T-S1-02; DEC-26) (AC 87)
Proof: browser - #/fase/3?cenario=s1&jogadas=B,D&movimento=0 com movimento=0, salvar `captures/fase3-s1-bd.running.png`
Proof: run suite | test_c256 (tests.test_web_telas.TestWebTelas.test_c256) ... ok

**C88** - WHEN alguém abre `#/fase/3?cenario=s0&jogadas=B,F&movimento=0` num servidor novo THEN the system SHALL show a ficha em B, a energia 3 de 4, BLOQUEADO com "porta AUT@BF fechada (requer AUT)" e as saídas A e D livres e F com o motivo, in `.specs/features/interface-web/captures/fase3-s0-recusa.png` (T-WEB-11; T-S0-02; AD-008) (AC 88)
Proof: browser - #/fase/3?cenario=s0&jogadas=B,F&movimento=0 com movimento=0, salvar `captures/fase3-s0-recusa.running.png`
Proof: run suite | test_c256 (tests.test_web_telas.TestWebTelas.test_c256) ... ok

### W3 - T15 e T17 - Resolver de S0 e S1 animado, fecha o Incremento 2 (P1)

**C89** - WHEN chega `POST /api/resolver` com `{"cenario":"s1","algoritmo":"bfs","politica":"exata","eventos":true}` THEN a API SHALL responder `sucesso: true`, `rota ["A","B","D","F"]`, que passa em `validar_rota`, `metricas` com `descobertos 17`, `visitados 11`, `expandidos 10`, `duplicados 7`, `max_fronteira 7`, `comprimento 3` e `energia_gasta 3`, e `eventos` com 17 `descobrir`, 11 `visitar`, 10 `expandir`, 7 `duplicado` e 1 `objetivo`, 46 no total (T-WEB-03; T-S1-09; T-S1-12) (AC 89)
Proof: run suite | test_c089 (tests.test_web_resolver.TestWebResolver.test_c089) ... ok

**C90** - WHEN a resposta de S1 com BFS exata chega THEN os `visitar` SHALL sair na ordem de `ordem_visita`, com os rótulos `(A,∅,e6) (B,∅,e5) (C,∅,e5) (A,∅,e4) (D,{AUT},e4) (E,{SEQ},e4) (B,∅,e3) (C,∅,e3) (B,{AUT},e3) (C,{AUT},e3) (F,{AUT},e3)` (T-WEB-03; T-S1-09) (AC 90)
Proof: run suite | test_c090 (tests.test_web_resolver.TestWebResolver.test_c090) ... ok

**C91** - WHEN o Resolver roda S0 com BFS exata THEN a API SHALL devolver a rota A-B-D-B-F, 10 `descobrir`, 10 `visitar`, 9 `expandir`, 1 `duplicado`, `max_fronteira 4` e os `visitar` na ordem `(A,∅,e4) (B,∅,e3) (A,∅,e2) (D,{AUT},e2) (B,∅,e1) (B,{AUT},e1) (A,∅,e0) (D,{AUT},e0) (A,{AUT},e0) (F,{AUT},e0)` (T-WEB-03; T-S0-03) (AC 91)
Proof: walk - a rota do critério conferido no navegador

**C92** - WHEN o Resolver roda S1 com DFS recursiva THEN a API SHALL devolver a rota A-B-A-B-D-F, 16 `descobrir`, 16 `visitar`, `prof_max 6` e `max_fronteira null`, com os `visitar` começando por `(A,∅,e6) (B,∅,e5) (A,∅,e4) (B,∅,e3) (A,∅,e2) (B,∅,e1) (A,∅,e0) (D,{AUT},e0)` (T-WEB-03; T-S1-10) (AC 92)
Proof: walk - a rota do critério conferido no navegador

**C93** - WHEN a árvore é refeita só pelos `descobrir` THEN `arvore[id].pai` SHALL ser o `pai` do `descobrir` de mesmo `no`, com a raiz de `pai null`; em S1 com BFS, o nó 4 é `{"id":4,"pai":1,"acao":{"tipo":"MOVER","destino":"D"},"chave":[3,1,3,0,4],"profundidade":2,"rotulo":"(D,{AUT},e4)","estado":{"pos":"D","pistas":["AUT"],"portas":["AUT@DF","AUT@EF"],"k":0,"energia":4}}` (T-WEB-03; design §7.7; REQ-F5-09) (AC 93)
Proof: walk - a rota do critério conferido no navegador

**C94** - WHEN a mesma requisição vem com `"eventos": false` THEN `eventos` SHALL ser `[]`, e `sucesso`, `rota`, `acoes`, `metricas` (menos `tempo_ms`), `ordem_visita` e `arvore` são idênticos aos da resposta com eventos (design §11.5; DEC-25) (AC 94)
Proof: run suite | test_c094 (tests.test_web_resolver.TestWebResolver.test_c094) ... ok

**C95** - WHEN chega `"eventos": true` THEN a API SHALL tirar `tempo_ms` de uma execução sem observador: com o `Coletor` trocado por um dublê que espera 1 ms por evento, o `tempo_ms` de S1 com BFS fica abaixo de 46 ms (REQ-MET-01; design §11.5; L11; Armadilha A21) (AC 95)
Proof: walk - a rota do critério conferido no navegador

**C96** - WHEN o Resolver responde S1 com BFS THEN `fronteira_final` SHALL trazer os 6 nós descobertos e não visitados, na ordem da fila: (C,{SEQ},e3), (A,∅,e2), (D,{AUT},e2), (E,{SEQ},e2), (A,{AUT},e2) e (E,{AUT,SEQ},e2) (T-S1-09; L14) (AC 96)
Proof: walk - a rota do critério conferido no navegador

**C97** - IF `POST /api/resolver` chega com `"algoritmo": "a*"` THEN a API SHALL responder 400 com "campo inválido: algoritmo" (design §11.4; T-WEB-09; L9) (AC 97)
Proof: run suite | test_c097 (tests.test_web_resolver.TestWebResolver.test_c097) ... ok

**C98** - WHEN `#/resolver` abre sem `cenario` THEN o sistema SHALL listar os cenários S0, S1, S2, S3 e custódia, com as teclas 1 a 5, e a opção "BFS e DFS lado a lado", com a tecla L, que liga e desliga; escolher um cenário leva a `#/resolver?cenario=<id>&algoritmo=bfs&politica=exata`, ou a `algoritmo=bfs,dfs` com a opção ligada (design §11.1; RF07; DEC-25) (AC 98)
Proof: walk - #/resolver conferido no navegador

**C99** - WHEN a tela do Resolver abre com `cenario` THEN a faixa SHALL mostrar o sobretítulo "Resolver · Cenário S1" em versal, as abas BFS e DFS, o rótulo "visitados:" com as abas exata e dominância, os selos e os comandos "Esc menu", "? ajuda" e "P projetor", com as abas da rota sublinhadas (identidade §5; design §11.1; DEC-26) (AC 99)
Proof: walk - a rota do critério conferido no navegador

**C100** - WHEN a tela do Resolver abre com `cenario`, ou o jogador troca a aba de algoritmo ou de política, THEN o sistema SHALL mandar `POST /api/resolver` com `"eventos": true`, uma vez por algoritmo, gravar a rota nova com `history.replaceState` e reproduzir a resposta desde o passo 1, ou ir direto ao último quadro quando a rota leva `movimento=0` (design §11.1; RF07; DEC-25; L6) (AC 100)
Proof: run suite | test_c100 (tests.test_web_resolver.TestWebResolver.test_c100) ... ok

**C101** - WHEN a rota leva `algoritmo=dfs_iterativa` THEN o sistema SHALL mandar `"algoritmo": "dfs_iterativa"` e reproduzir a resposta como a da DFS (AD-007; design §11.4; REQ-F3-05; L6) (AC 101)
Proof: run suite | test_c101 (tests.test_web_resolver.TestWebResolver.test_c101) ... ok

**C102** - WHILE a reprodução do Resolver está na tela, o rodapé SHALL mostrar "passo N de M", a régua com uma marca por passo (maior a cada 5, cursor no atual), "Reproduzir" (Espaço) quando parada, "Pausar" (Espaço) enquanto reproduz, "Reproduzir do início" (Espaço) no último quadro, "Avançar" (→), "Pular para o fim" (End) e "Velocidade" com 0,5×, 1×, 2× e 4×, com 1× marcado ao abrir (identidade §8.4 e §10; DEC-27) (AC 102)
Proof: walk - a rota do critério conferido no navegador

**C103** - WHEN a BFS é reproduzida THEN a árvore SHALL crescer nó a nó em ondas por `profundidade`, ligando cada `descobrir` ao `pai`; cada `visitar` enche o nó em `--algoritmo-tinta` e escreve o estado na ordem de visita; o placar conta junto; e, no fim, a rota acende em azul de 6 px e a ficha a percorre (identidade §6 e §9.5; REQ-F3-06; REQ-F5-09; DEC-27) (AC 103)
Proof: walk - a rota do critério conferido no navegador

**C104** - WHEN um `duplicado` é reproduzido THEN o nó `de` SHALL piscar em cinza e a contagem de duplicados sobe um (identidade §6; DEC-27) (AC 104)
Proof: walk - a rota do critério conferido no navegador

**C105** - WHEN a DFS é reproduzida THEN o sistema SHALL mostrar o mergulho e a volta, com a pilha de chamadas ao lado igual ao caminho da raiz até o nó atual pelos `pai` (identidade §9.5; DEC-27) (AC 105)
Proof: walk - a rota do critério conferido no navegador

**C106** - WHILE a reprodução do Resolver mostra o evento k, o painel do passo SHALL mostrar "Passo k · <tipo do evento>"; o rótulo e a chave do nó do evento (no `duplicado`, o nó já registrado com a `chave` do evento), como "(D,{AUT},e4) · chave (3,1,3,0,4)"; a chave lida parte por parte a partir de `arvore[no].estado`, como "posição D · pistas {AUT} · portas AUT@DF e AUT@EF liberadas · cadeia 0 · energia 4", com "pistas ∅" e "nenhuma porta liberada" nos vazios; o pai e a aresta, como "filho de (B,∅,e5), por B → D", ou "raiz da busca"; e o evento seguinte, como "próximo passo: expandir (D,{AUT},e4)", ou, no `objetivo`, "objetivo: F é o destino, fim da busca" (identidade §9.5; REQ-F4-02; REQ-F3-06; DEC-27) (AC 106)
Proof: walk - a rota do critério conferido no navegador

**C107** - WHILE a reprodução do Resolver mostra um evento antes do último, a manchete e o lede SHALL narrar o evento: manchete "A fila não pula nível." na BFS e "A DFS mergulha e volta." na DFS; lede, num `visitar` da BFS, "Sai da frente da fila <rótulo>: o <n>º visitado", mais " e o primeiro com a pista <id>" quando nenhum visitado antes tinha a pista, e ponto final; num `visitar` da DFS, "Visita <rótulo>: o <n>º visitado, na profundidade <p>."; num `descobrir`, "<rótulo> entra no fim da fila, filho de <pai>." na BFS e "<rótulo> é descoberto, filho de <pai>." na DFS; num `expandir`, "Expande <rótulo>: os sucessores saem na ordem das ações."; num `duplicado`, "<rótulo> já estava na AVL e não entra." (identidade §9.5; DEC-27; L20) (AC 107)
Proof: walk - a rota do critério conferido no navegador

**C108** - WHILE a reprodução do Resolver mostra o evento k, cada vértice do mapa SHALL aparecer como atual (claro com contorno) se o nó do evento está nele, senão visitado (cheio) se algum nó visitado até k está nele, senão na fila (anel azul) se algum nó da fila está nele, senão não descoberto (anel cinza tracejado): no passo 19 de S1, A, B e C visitados, D atual, E na fila e F não descoberto (identidade §6 e §9.5; DEC-27) (AC 108)
Proof: walk - a rota do critério conferido no navegador

**C109** - WHILE a reprodução do Resolver mostra o evento k, o sistema SHALL listar os visitados até k, na ordem, sob "visitados, na ordem; embaixo, o passo em que cada um entrou na fila", cada um com o número do evento `descobrir` dele, e, na BFS, a fila entre "frente →" e "← fim", sob "fila: entra pelo fim, sai pela frente", com o mesmo número: no passo 19 de S1, (A,∅,e6) 1, (B,∅,e5) 4, (C,∅,e5) 5, (A,∅,e4) 8 e (D,{AUT},e4) 9, e a fila (E,{SEQ},e4) 14, (B,∅,e3) 17 e (C,∅,e3) 18 (identidade §9.3 e §9.5; REQ-F3-06; DEC-27) (AC 109)
Proof: walk - a rota do critério conferido no navegador

**C110** - WHILE a reprodução do Resolver mostra o evento k, a contagem de duplicados até k SHALL aparecer a 44 px com "duplicados" e, num passo antes do último com 1 ou 2 duplicados, os rótulos deles, como "(A,∅,e4) e (D,{AUT},e4) já estavam na AVL"; nos outros casos, "já estavam na AVL e não entraram na fila"; com 1, no singular ("duplicado", "já estava", "entrou") (AD-012; identidade §9.5; DEC-27) (AC 110)
Proof: walk - a rota do critério conferido no navegador

**C111** - WHEN o Resolver chega ao último quadro THEN a manchete SHALL ser "A <BFS ou DFS> achou <rota> visitando <n> estados", montada de `rota` e `metricas.visitados`, como "A BFS achou A-B-D-F visitando 11 estados", ou "A <BFS ou DFS> não achou rota visitando <n> estados" sem solução, sem lede; e, em todo quadro, a grade tem um ponto por estado descoberto até ali, até 10 por linha, cheio para visitado e vazado para o que está na fila, com a frase "<v> de <d> estados descobertos foram visitados", como "11 de 17 estados descobertos foram visitados" (identidade §5 e §9.5; AD-017; DEC-26) (AC 111)
Proof: walk - a rota do critério conferido no navegador

**C112** - WHILE a reprodução do Resolver mostra o evento k, cada porta do mapa SHALL aparecer com `cadeado-aberto` quando está em `estado.portas` do nó do evento e com `cadeado` quando não está: no passo 19 e no último quadro de S1, D–F e E–F abertas (AD-011; DEC-25) (AC 112)
Proof: walk - a rota do critério conferido no navegador

**C113** - WHEN a rota leva `passo=<k>` THEN o sistema SHALL parar a reprodução depois de k eventos, ou de k passos agrupados, e mostrar "passo k de M", "Reproduzir" e "eventos da API · pausado" (DEC-27; L6) (AC 113)
Proof: walk - a rota do critério conferido no navegador

**C114** - WHEN "lado a lado" está ligado THEN as duas colunas SHALL mostrar o mesmo cenário, cada uma com a rota e os números da sua resposta a 44 px: S1 BFS 17/11/10/7 e DFS 16/16/15/5 (identidade §9.5; T-S1-10; AD-012) (AC 114)
Proof: run suite | test_c114 (tests.test_web_resolver.TestWebResolver.test_c114) ... ok

**C115** - WHILE o Resolver reproduz, o selo de execução SHALL ficar cheio e pulsando, com "eventos da API · reproduzindo"; parado antes do fim, cheio e parado, com "eventos da API · pausado"; e, no último quadro, vazado, com "eventos da API · resultado final" (identidade §5; DEC-27) (AC 115)
Proof: walk - a rota do critério conferido no navegador

**C116** - WHEN a reprodução do Resolver para num passo ou chega ao último quadro THEN a região `aria-live` SHALL anunciar o passo e o placar, como, na BFS de S1, "Passo 19 de 46: visitar (D,{AUT},e4). 8 descobertos, 5 visitados, 4 expandidos, 2 duplicados." e "Fim da BFS em 46 passos: rota A-B-D-F; 17 descobertos, 11 visitados, 10 expandidos, 7 duplicados." (identidade §10; T-WEB-12) (AC 116)
Proof: walk - a rota do critério conferido no navegador

**C117** - WHEN alguém abre `#/resolver?cenario=s1&algoritmo=bfs&politica=exata&movimento=0` num servidor novo THEN the system SHALL show a BFS de S1 no último quadro: a manchete "A BFS achou A-B-D-F visitando 11 estados", o placar 17, 11 e 10 a 128 px, "7 duplicados" a 44 px com "já estavam na AVL e não entraram na fila", a grade "11 de 17 estados descobertos foram visitados", a rota A-B-D-F em azul de 6 px com a ficha em F e os cadeados de D–F e E–F abertos, o painel "Passo 46 · objetivo" com "(F,{AUT},e3) · chave (5,1,3,0,3)", a árvore de 17 nós em 5 profundidades, os 11 visitados com os passos 1, 4, 5, 8, 9, 14, 17, 18, 21, 22 e 23, a fila final de 6 estados, "passo 46 de 46", "Reproduzir do início" e "eventos da API · resultado final" vazado, in `.specs/features/interface-web/captures/resolver-s1-bfs.png` (T-WEB-11; T-S1-09; AD-012; AD-017) (AC 117)
Proof: browser - #/resolver?cenario=s1&algoritmo=bfs&politica=exata&movimento=0 com movimento=0, salvar `captures/resolver-s1-bfs.running.png`
Proof: run suite | test_c256 (tests.test_web_telas.TestWebTelas.test_c256) ... ok

**C118** - WHEN alguém abre `#/resolver?cenario=s1&algoritmo=bfs&politica=exata&passo=19&movimento=0` num servidor novo THEN the system SHALL show o quadro depois dos 19 primeiros eventos: a manchete "A fila não pula nível." com o lede "Sai da frente da fila (D,{AUT},e4): o 5º visitado e o primeiro com a pista AUT.", o placar 8, 5 e 4, "2 duplicados" com "(A,∅,e4) e (D,{AUT},e4) já estavam na AVL", a grade "5 de 8 estados descobertos foram visitados", o painel "Passo 19 · visitar" com "(D,{AUT},e4) · chave (3,1,3,0,4)", "filho de (B,∅,e5), por B → D" e "próximo passo: expandir (D,{AUT},e4)", F não descoberto, "passo 19 de 46", "Reproduzir" e "eventos da API · pausado" cheio, in `.specs/features/interface-web/captures/resolver-s1-bfs-passo19.png` (T-WEB-11; DEC-27) (AC 118)
Proof: browser - #/resolver?cenario=s1&algoritmo=bfs&politica=exata&passo=19&movimento=0 com movimento=0, salvar `captures/resolver-s1-bfs-passo19.running.png`
Proof: run suite | test_c256 (tests.test_web_telas.TestWebTelas.test_c256) ... ok

**C119** - WHEN alguém abre `#/resolver?cenario=s1&algoritmo=bfs,dfs&politica=exata&movimento=0` num servidor novo THEN the system SHALL show as duas colunas no mesmo cenário, a BFS A-B-D-F com 17/11/10/7 e a DFS A-B-A-B-D-F com 16/16/15/5 e profundidade máxima 6, com os números a 44 px, in `.specs/features/interface-web/captures/resolver-s1-lado-a-lado.png` (T-WEB-11; T-S1-10; AD-012) (AC 119)
Proof: browser - #/resolver?cenario=s1&algoritmo=bfs,dfs&politica=exata&movimento=0 com movimento=0, salvar `captures/resolver-s1-lado-a-lado.running.png`
Proof: run suite | test_c256 (tests.test_web_telas.TestWebTelas.test_c256) ... ok

**C120** - WHEN W3 integra no `main` THEN, em `git log --reverse`, o commit dela SHALL vir depois dos commits de S6, S7, S8 e S20 do plano `nucleo` e antes do primeiro commit de S21 (T08, onda C), e nele `python3 -m unittest` SHALL sair com 0, com os critérios de T-WEB-01, T-WEB-03, T-WEB-05, T-WEB-09 e T-WEB-10 de W1 a W3 passando e as capturas das telas de S1 (critérios 86, 87, 117, 118 e 119) aprovadas: o Incremento 2 fecha antes do resto da interface (tasks §1, Incremento 2; tasks §2; AD-004) (AC 120)
Proof: walk - a rota do critério conferido no navegador

### W4 - T15 e T17 - Fase 1 com cartões que se reordenam e Comparar algoritmos (P1)

**C121** - WHEN chega `POST /api/ordenar` com `{"algoritmo":"bubble","criterio":["zona","secao","timestamp"],"seed":2026,"eventos":true}` THEN `contadores` SHALL ter `comparacoes 63` e `movimentacoes 99`, e `eventos`, 63 `comparar` e 99 `mover`; com `merge`, 27 e 88; com `quick`, 54 e 95 (T-WEB-02; T-ORD-09) (AC 121)
Proof: run suite | test_c121 (tests.test_web_fase1.TestWebFase1.test_c121) ... ok

**C122** - WHEN os `mover` de cada resposta do critério 121 são refeitos sobre `vetor_inicial`, com as posições `v[i]`, `aux[i]`, `tmp` e `pivo`, THEN o resultado SHALL ser `vetor`: VR-0072, VR-0052, VR-0090, VR-0007, VR-0033, VR-0026, VR-0038, VR-0061, VR-0014, VR-0019, VR-0045, VR-0081 (T-WEB-02; T-ORD-03) (AC 122)
Proof: run suite | test_c122 (tests.test_web_fase1.TestWebFase1.test_c122) ... ok

**C123** - WHEN chega `seed 2026` sem `n` THEN `vetor_inicial` SHALL ser VR-0026, VR-0014, VR-0061, VR-0072, VR-0033, VR-0052, VR-0019, VR-0081, VR-0045, VR-0038, VR-0090, VR-0007 (T-REGV-05; design §11.4; L10) (AC 123)
Proof: walk - a rota do critério conferido no navegador

**C124** - WHEN a requisição do critério 121 vem com `"eventos": false` THEN `contadores` (menos `tempo_ms`) e `vetor` SHALL ser idênticos e `eventos` é `[]` (T-WEB-02; DEC-25) (AC 124)
Proof: walk - a rota do critério conferido no navegador

**C125** - IF chegam `"eventos": true` e `n` 17 THEN a API SHALL responder 400 com `{"ok": false, "motivo": "animação limitada a 16 registros"}`; com `n` 16, responde 200 com eventos (T-WEB-02; design §11.4; L10) (AC 125)
Proof: walk - a rota do critério conferido no navegador

**C126** - WHEN chega `{"algoritmo":"merge","criterio":["zona"],"seed":2026}` THEN `primeiro_erro` SHALL ser `{"posicao":5,"antes":"VR-0061","depois":"VR-0033","campo":"secao","mensagem":"VR-0061 (02/014) antes de VR-0033 (02/009): seção"}` e `conservado` é verdadeiro (T-ORD-04; REQ-F1-09; L10) (AC 126)
Proof: walk - a rota do critério conferido no navegador

**C127** - WHEN chega `{"n":5000,"seed":3,"criterio":["zona"],"algoritmo":"quick","eventos":false}` THEN a API SHALL ordenar `embaralhar(gerar_registros(5000, 3), 3)` e devolver `"comparacoes": 10057` e `"movimentacoes": 15171`; com `merge`, 48469 e 123616 (T-ORD-10; REQ-MET-01; L10) (AC 127)
Proof: walk - a rota do critério conferido no navegador

**C128** - IF `n` fica fora de 0 a 5000, `seed` não é inteiro maior ou igual a 0, `algoritmo` não é `bubble`, `merge` nem `quick`, ou `criterio` não tem de 1 a 4 campos distintos e conhecidos THEN a API SHALL responder 400 com "campo inválido: <campo>": `"n": 5001` → "campo inválido: n" (design §11.4; RNF-03; L10) (AC 128)
Proof: walk - a rota do critério conferido no navegador

**C129** - WHEN chega `POST /api/fase/1/iniciar` THEN `estado` SHALL ter `seed 2026`, os 12 registros na ordem de T-REGV-05, `criterio null`, `algoritmo null`, `ultima_ordenacao null`, `ultima_comparacao null` e `historico []`, e `saidas` são `ORDENAR`, `VALIDAR` e `COMPARAR_ALGORITMOS`, cada uma com o `ok` e o `motivo` de `validar` (design §5.7; T-REGV-05; L26) (AC 129)
Proof: run suite | test_c129 (tests.test_web_fase1.TestWebFase1.test_c129) ... ok

**C130** - WHILE a Fase 1 está na tela, as abas de critério SHALL oferecer como prontas só "zona" e "zona, seção", mais "montar…", que liga a escolha de 1 a 4 campos distintos, clicados nos rótulos do cabeçalho na ordem de prioridade, e manda `ESCOLHER_CRITERIO {campos}` com "Confirmar"; uma aba pronta também manda `ESCOLHER_CRITERIO {campos}`, e a tela sublinha a aba de `estado.criterio`, nenhuma com `estado.criterio` nulo. "zona, seção, horário" SHALL NOT ser aba pronta: com um `estado.criterio` que não é aba pronta, como `["zona","secao","timestamp"]`, a aba sublinhada SHALL ser "montar…", com os campos escritos nela, aqui "zona, seção, horário" (REQ-F1-05; REQ-F1-08; SUG-02; design §5.7; AD-019) (AC 130)
Proof: walk - a rota do critério conferido no navegador

**C131** - WHEN o jogador escolhe Bubble, Merge ou Quick nas abas THEN o sistema SHALL mandar `ESCOLHER_ALGORITMO {algoritmo}` e sublinhar a aba de `estado.algoritmo` (design §5.7; identidade §5; REQ-F1-05) (AC 131)
Proof: walk - a rota do critério conferido no navegador

**C132** - WHEN o jogador aperta "Ordenar" (O) THEN o sistema SHALL mandar `ORDENAR` e reproduzir os eventos: a cada `comparar`, os dois cartões ganham contorno azul; a cada `mover`, o cartão desliza com FLIP; o placar C e M conta junto; e o último quadro vem de `estado.vetor` e de `estado.ultima_ordenacao` (identidade §9.2; DEC-25; DEC-27) (AC 132)
Proof: walk - a rota do critério conferido no navegador

**C133** - WHEN o jogador aperta "Validar" (V) e a resposta traz `fora_de_ordem {a, b, campo}` THEN o sistema SHALL contornar com `--recusa` os cartões das posições `a` e `b` e mostrar o callout "POR QUE FOI RECUSADO" com o `motivo` (identidade §9.2; T-ORD-04; REQ-F1-09; L12) (AC 133)
Proof: run suite | test_c133 (tests.test_web_fase1.TestWebFase1.test_c133) ... ok

**C134** - WHEN o jogador aperta "Validar" (V) com o vetor na ordem de auditoria e conservado THEN a resposta SHALL ser `OBJETIVO` com o evento `{"t":"selo","i":1}` e o 1 em `selos`, e `ORDENAR` não concede o selo 1 em caso nenhum (design §9; REQ-GER-12; REQ-F1-08) (AC 134)
Proof: run suite | test_c134 (tests.test_web_fase1.TestWebFase1.test_c134) ... ok

**C135** - WHEN o jogador aperta "Comparar algoritmos" (C) com o critério de auditoria THEN o sistema SHALL mandar `COMPARAR_ALGORITMOS`, reproduzir ao mesmo tempo três raias, uma por valor de `raia`, e terminar no placar de `estado.ultima_comparacao`: comparações 63, 27 e 54 e movimentações 99, 88 e 95, a 44 px (identidade §9.2; REQ-F1-07; AD-012; L17) (AC 135)
Proof: walk - a rota do critério conferido no navegador

**C136** - WHEN o jogador aperta "Reembaralhar" e digita uma semente THEN o sistema SHALL mandar `REEMBARALHAR {seed}` e desenhar os cartões de `estado.vetor`; com "abc", a recusa "semente deve ser um número inteiro" vem do domínio (design §5.7; REQ-F1-04; RNF-03) (AC 136)
Proof: walk - a rota do critério conferido no navegador

**C137** - IF `POST /api/fase/1/desfazer` chega com a Fase 1 iniciada e sem histórico THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "nada a desfazer" (T-WEB-05; T-SES-03) (AC 137)
Proof: run suite | test_c137 (tests.test_web_fase1.TestWebFase1.test_c137) ... ok

**C138** - IF `acao`, `desfazer` ou `reiniciar` chega para a Fase 1 antes de `iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "fase 1 não iniciada" (DEC-25; L9) (AC 138)
Proof: walk - a rota do critério conferido no navegador

**C139** - WHEN alguém abre `#/fase/1?movimento=0` num servidor novo THEN the system SHALL show o sobretítulo "FASE 1 · O ARQUIVO EMBARALHADO", a semente 2026 e os doze cartões na ordem de T-REGV-05, cada um com a faixa da zona, com critério e algoritmo sem escolha, in `.specs/features/interface-web/captures/fase1-inicial.png` (T-WEB-11; REQ-F1-09) (AC 139)
Proof: browser - #/fase/1?movimento=0 com movimento=0, salvar `captures/fase1-inicial.running.png`
Proof: run suite | test_c139 (tests.test_web_fase1.TestWebFase1.test_c139) ... ok

**C140** - WHEN alguém abre `#/fase/1?jogadas=criterio:zona,algoritmo:merge,ordenar,validar&movimento=0` num servidor novo THEN the system SHALL show o vetor VR-0072, VR-0052, VR-0090, VR-0007, VR-0026, VR-0061, VR-0033, VR-0038, VR-0014, VR-0019, VR-0081, VR-0045, o par das posições 5 e 6 (VR-0061, VR-0033) com contorno `--recusa`, o callout "POR QUE FOI RECUSADO" com "VR-0061 (02/014) antes de VR-0033 (02/009): seção", BLOQUEADO e o placar C 29 e M 88, in `.specs/features/interface-web/captures/fase1-erro-zona.png` (T-WEB-11; T-ORD-04; REQ-F1-09) (AC 140)
Proof: browser - #/fase/1?jogadas=criterio:zona,algoritmo:merge,ordenar,validar&movimento=0 com movimento=0, salvar `captures/fase1-erro-zona.running.png`
Proof: run suite | test_c140 (tests.test_web_fase1.TestWebFase1.test_c140) ... ok

**C141** - WHEN alguém abre `#/fase/1?jogadas=criterio:zona.secao.timestamp,comparar&movimento=0` num servidor novo THEN the system SHALL show as três raias Bubble, Merge e Quick no último quadro, com comparações 63, 27 e 54 e movimentações 99, 88 e 95 a 44 px, in `.specs/features/interface-web/captures/fase1-comparar.png` (T-WEB-11; T-ORD-09; AD-012) (AC 141)
Proof: browser - #/fase/1?jogadas=criterio:zona.secao.timestamp,comparar&movimento=0 com movimento=0, salvar `captures/fase1-comparar.running.png`
Proof: run suite | test_c141 (tests.test_web_fase1.TestWebFase1.test_c141) ... ok

**C142** - WHEN alguém abre `#/fase/1?jogadas=criterio:zona.secao.timestamp,algoritmo:merge,ordenar,validar&movimento=0` num servidor novo THEN the system SHALL show o vetor na ordem de T-ORD-03, o placar C 27 e M 88, OBJETIVO e o ponto 1 cheio, in `.specs/features/interface-web/captures/fase1-sucesso.png` (T-WEB-11; T-ORD-03; REQ-GER-12) (AC 142)
Proof: browser - #/fase/1?jogadas=criterio:zona.secao.timestamp,algoritmo:merge,ordenar,validar&movimento=0 com movimento=0, salvar `captures/fase1-sucesso.running.png`
Proof: run suite | test_c142 (tests.test_web_fase1.TestWebFase1.test_c142) ... ok

**C143** - WHILE a resposta de `ORDENAR` ou de `COMPARAR_ALGORITMOS` é reproduzida na Fase 1, o rodapé SHALL mostrar os controles de passo do Resolver (critério 102): "passo N de M", "Pausar" ou "Reproduzir" (Espaço), "Avançar" (→), "Pular para o fim" (End) e "Velocidade" com 0,5×, 1×, 2× e 4×; e o selo de execução SHALL ficar cheio e pulsando, com "eventos da API · reproduzindo" (critério 115). Com Merge, a regra de auditoria e a semente 2026, a resposta de `ORDENAR` tem 115 eventos (27 `comparar` e 88 `mover`), e a rota `#/fase/1?jogadas=criterio:zona.secao.timestamp,algoritmo:merge,ordenar&passo=40` SHALL parar a reprodução da última ficha em "passo 40 de 115", com "Reproduzir" e "eventos da API · pausado". No último quadro, o selo SHALL ficar vazado, com "eventos da API · resultado final", e o rodapé SHALL voltar às ações da fase, como na captura `fase1-comparar`; a resposta de outra ação, como `VALIDAR`, SHALL tirar o selo da tela, como nas capturas `fase1-erro-zona` e `fase1-sucesso` (identidade §4, §5 e §8.4; DEC-27; T-WEB-02) (AC 143)
Proof: run suite | test_c143 (tests.test_web_fase1.TestWebFase1.test_c143) ... ok

### W5 - T15 e T17 - Fase 2 com fila, pilha, lista e arquivo animados (P1)

**C144** - WHEN chega `POST /api/fase/2/iniciar` THEN `estado` SHALL ter `fila ["E1","E2","E3","E4","E5","E6"]`, `pilha []`, `capacidade 3`, `lista []`, `arquivo []`, `alvo ["E2","E4","E1","E6"]`, `esperada "E2"` e `historico []`, e `saidas` vêm na ordem `ACEITAR`, `GUARDAR`, `ARQUIVAR`, `RETIRAR`, cada uma com o `ok` e o `motivo` de `validar` (design §6.1; REQ-F2-08; D22) (AC 144)
Proof: run suite | test_c144 (tests.test_web_fase2.TestWebFase2.test_c144) ... ok

**C145** - WHEN a Fase 2 recebe `GUARDAR`, `ACEITAR`, `GUARDAR` e `RETIRAR` pela API THEN o `RETIRAR` SHALL voltar 200 com `ok: false`, `BLOQUEADO` e "topo E3 não é a esperada (E4)", com estado e histórico iguais aos de antes (T-WEB-05; T-F2-04) (AC 145)
Proof: walk - a rota do critério conferido no navegador

**C146** - WHEN a solução de T-F2-02 (`GUARDAR`, `ACEITAR`, `ARQUIVAR`, `ACEITAR`, `ARQUIVAR`, `RETIRAR`, `ACEITAR`) é jogada pela API THEN cada uma das 7 respostas SHALL trazer um único `transferir` com `frente: false`, nesta ordem: E1 fila→pilha, E2 fila→lista, E3 fila→arquivo, E4 fila→lista, E5 fila→arquivo, E1 pilha→lista e E6 fila→lista; e a sétima tem `OBJETIVO`, o evento `{"t":"selo","i":2}` depois do `transferir` e o 2 em `selos` (T-WEB-06; T-F2-02; REQ-GER-12) (AC 146)
Proof: walk - a rota do critério conferido no navegador

**C147** - WHEN `GUARDAR`, `ACEITAR` e `ARQUIVAR` são seguidos de três `desfazer` THEN as respostas SHALL trazer, nesta ordem, `transferir` E3 arquivo→fila, E2 lista→fila e E1 pilha→fila, os três com `frente: true`, e o último estado é o inicial, com a fila E1…E6 e pilha, lista, arquivo e histórico vazios (T-WEB-06; T-F2-06; REQ-GER-06) (AC 147)
Proof: walk - a rota do critério conferido no navegador

**C148** - WHEN um `transferir` é emitido THEN ele SHALL trazer `sai` e `entra` com a extremidade usada em cada estrutura: `GUARDAR` → `"sai":"frente","entra":"topo"`; `RETIRAR` → `"sai":"topo","entra":"fim"`; o desfazer de `ACEITAR` → `"sai":"fim","entra":"frente"`; o desfazer de `GUARDAR` → `"sai":"topo","entra":"frente"` (T-WEB-06; AD-005; DEC-25) (AC 148)
Proof: walk - a rota do critério conferido no navegador

**C149** - WHEN os `transferir` de uma partida são refeitos sobre o estado inicial, tirando o item de `de` pela extremidade `sai` e pondo em `para` pela extremidade `entra`, THEN cada resultado SHALL ser o `estado` da resposta (T-WEB-06; AD-005; DEC-25) (AC 149)
Proof: run suite | test_c149 (tests.test_web_fase2.TestWebFase2.test_c149) ... ok

**C150** - WHEN chega `GUARDAR` e depois `desfazer` THEN a fila SHALL ser exatamente E1, E2, E3, E4, E5, E6 (T-F2-10; REQ-GER-06) (AC 150)
Proof: walk - a rota do critério conferido no navegador

**C151** - WHEN, depois de `GUARDAR`, `ACEITAR` e `GUARDAR`, chega `POST /api/fase/2/dica` com `{}` THEN a API SHALL responder `ok: true`, `resultado null` e `aviso "sem saída"`, com estado e histórico intactos, e depois de um `desfazer` a mesma rota responde `aviso "há solução"` (T-F2-04; design §6.1; D12; L18) (AC 151)
Proof: run suite | test_c151 (tests.test_web_fase2.TestWebFase2.test_c151) ... ok

**C152** - WHEN `GUARDAR` é aceito três vezes seguidas THEN a terceira resposta SHALL ter `ACEITO` e `aviso "sem jogadas: desfaça ou reinicie"` (design §6.1; REQ-GER-04; D12) (AC 152)
Proof: run suite | test_c152 (tests.test_web_fase2.TestWebFase2.test_c152) ... ok

**C153** - WHEN 8 pedidos `POST /api/fase/2/acao` com `{"acao": {"tipo": "GUARDAR"}}` chegam juntos numa Fase 2 recém-iniciada THEN a API SHALL atendê-los um de cada vez: exatamente 3 voltam `ACEITO`, 5 voltam `BLOQUEADO` com "pilha temporária cheia (capacidade 3)", e a pilha final é E1, E2, E3 (design §11.4; T-F2-05; Armadilha A18) (AC 153)
Proof: run suite | test_c153 (tests.test_web_fase2.TestWebFase2.test_c153) ... ok

**C154** - WHEN chega `{"cenario": "custodia", "algoritmo": "bfs"}` em `POST /api/resolver` THEN a API SHALL devolver `sucesso: true` e 7 ações que, jogadas pela sessão da Fase 2, vencem, sem mudar `selos` (T-F2-08; REQ-GER-12; D22) (AC 154)
Proof: run suite | test_c154 (tests.test_web_fase2.TestWebFase2.test_c154) ... ok

**C155** - WHEN chega `POST /api/fase/2/reiniciar` depois de `GUARDAR` e `ACEITAR` THEN a fila SHALL voltar a E1…E6, com pilha, lista, arquivo e histórico vazios, e `selos` fica igual (RF02; REQ-GER-05; T-F2-07; T-SES-04) (AC 155)
Proof: run suite | test_c155 (tests.test_web_fase2.TestWebFase2.test_c155) ... ok

**C156** - IF `POST /api/fase/2/desfazer` chega com a Fase 2 iniciada e sem histórico THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "nada a desfazer" (T-WEB-05; T-SES-03) (AC 156)
Proof: run suite | test_c156 (tests.test_web_fase2.TestWebFase2.test_c156) ... ok

**C157** - IF `acao`, `desfazer`, `reiniciar` ou `dica` chega para a Fase 2 antes de `iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "fase 2 não iniciada" (DEC-25; L9) (AC 157)
Proof: walk - a rota do critério conferido no navegador

**C158** - WHEN uma resposta da Fase 2 chega THEN o sistema SHALL desenhar fila, pilha, lista e arquivo lado a lado a partir de `estado`: a fila na horizontal com "frente →" e "← fim", a pilha na vertical com três vagas e o topo marcado, a lista com setas ⇄ e início e fim marcados, e o arquivo com o ícone `banco` (identidade §9.3; REQ-F2-08; DEC-26) (AC 158)
Proof: run suite | test_c158 (tests.test_web_fase2.TestWebFase2.test_c158) ... ok

**C159** - WHEN um `transferir` é reproduzido THEN o cartão do `item` SHALL viajar em arco da estrutura `de` para a estrutura `para`, saindo pela extremidade `sai` e entrando pela `entra`, em 0,6 s, e o último quadro vem de `estado` (identidade §9.3; DEC-27; AD-005) (AC 159)
Proof: walk - a rota do critério conferido no navegador

**C160** - WHEN a resposta é `BLOQUEADO` THEN o cartão em jogo SHALL balançar por 0,3 s e o callout mostra o `motivo` (identidade §9.3; REQ-GER-04) (AC 160)
Proof: run suite | test_c160 (tests.test_web_fase2.TestWebFase2.test_c160) ... ok

**C161** - WHEN o jogador aperta U na Fase 2 THEN o arco SHALL ir ao contrário e a tela escreve a transferência desfeita com as extremidades, como "E2: lista (fim) → fila (frente)", montada de `item`, `de`, `sai`, `para` e `entra` (identidade §9.3; REQ-GER-06; AD-005) (AC 161)
Proof: walk - a rota do critério conferido no navegador

**C162** - WHEN o jogador aperta "Há saída?" (H) THEN o sistema SHALL chamar `POST /api/fase/2/dica` e mostrar o `aviso` ("sem saída" ou "há solução") na manchete (identidade §9.3; REQ-GER-04; D12) (AC 162)
Proof: run suite | test_c162 (tests.test_web_fase2.TestWebFase2.test_c162) ... ok

**C163** - WHEN o jogador aperta A, G, Q ou T na Fase 2 THEN o sistema SHALL mandar `ACEITAR`, `GUARDAR`, `ARQUIVAR` ou `RETIRAR`, respectivamente, e desenhar a resposta (identidade §10; REQ-F2-08; L24) (AC 163)
Proof: run suite | test_c163 (tests.test_web_fase2.TestWebFase2.test_c163) ... ok

**C164** - WHEN o jogador escolhe "custódia" na escolha do cenário do Resolver THEN o sistema SHALL mandar `POST /api/resolver` com `"cenario": "custodia"` e mostrar, sob o sobretítulo "Resolver · Custódia", sem mapa e sem as abas de política, as 7 ações da solução, o placar e a árvore da resposta, sem mudar a faixa de selos (design §11.1; REQ-GER-12; T-F2-08) (AC 164)
Proof: run suite | test_c164 (tests.test_web_fase2.TestWebFase2.test_c164) ... ok

**C165** - WHEN alguém abre `#/fase/2?movimento=0` num servidor novo THEN the system SHALL show a fila E1, E2, E3, E4, E5, E6 com "frente →" e "← fim", a pilha com 3 vagas vazias e o topo marcado, a lista dupla vazia com início e fim, o arquivo vazio com o `banco`, o alvo E2, E4, E1, E6 e a esperada E2, in `.specs/features/interface-web/captures/fase2-inicial.png` (T-WEB-11; REQ-F2-08) (AC 165)
Proof: browser - #/fase/2?movimento=0 com movimento=0, salvar `captures/fase2-inicial.running.png`
Proof: run suite | test_c165 (tests.test_web_fase2.TestWebFase2.test_c165) ... ok

**C166** - WHEN alguém abre `#/fase/2?jogadas=guardar,aceitar,guardar,retirar&movimento=0` num servidor novo THEN the system SHALL show a fila E4, E5, E6, a pilha com E1 na base e E3 no topo, a lista E2, a esperada E4, o callout com "topo E3 não é a esperada (E4)" e BLOQUEADO, in `.specs/features/interface-web/captures/fase2-armadilha.png` (T-WEB-11; T-F2-04) (AC 166)
Proof: browser - #/fase/2?jogadas=guardar,aceitar,guardar,retirar&movimento=0 com movimento=0, salvar `captures/fase2-armadilha.running.png`
Proof: run suite | test_c166 (tests.test_web_fase2.TestWebFase2.test_c166) ... ok

**C167** - WHEN alguém abre `#/fase/2?jogadas=guardar,aceitar,arquivar,aceitar,arquivar,retirar,aceitar&movimento=0` num servidor novo THEN the system SHALL show a lista E2 ⇄ E4 ⇄ E1 ⇄ E6, o arquivo E3 e E5, fila e pilha vazias, OBJETIVO e o ponto 2 cheio, in `.specs/features/interface-web/captures/fase2-vitoria.png` (T-WEB-11; T-F2-02) (AC 167)
Proof: browser - #/fase/2?jogadas=guardar,aceitar,arquivar,aceitar,arquivar,retirar,aceitar&movimento=0 com movimento=0, salvar `captures/fase2-vitoria.running.png`
Proof: run suite | test_c167 (tests.test_web_fase2.TestWebFase2.test_c167) ... ok

### W6 - T15 e T17 - S2 jogável, dominância no Resolver e selo 3 (P1)

**C168** - WHEN S2 recebe `MOVER(B)` e depois `MOVER(A)` THEN a segunda resposta SHALL ter `resultado "ACEITO"`, `aviso "JÁ EXPLORADO"` e `estado.energia` 6 (T-F4-05; DEC-04; design §11.4) (AC 168)
Proof: run suite | test_c168 (tests.test_web_s2.TestWebS2.test_c168) ... ok

**C169** - WHEN S2 recebe `MOVER(H)` no início THEN `eventos` SHALL ser `[{"t":"andar","de":"A","para":"H","energia":7}, {"t":"mecanismo","id":"PAINEL"}, {"t":"porta","id":"PAINEL@BD"}]` e o estado `(H, ∅, {PAINEL@BD}, 0, 7)` (design §7.2 e §11.5; DEC-25) (AC 169)
Proof: walk - a rota do critério conferido no navegador

**C170** - WHEN S2 é jogada pela API com C, E, G, D e F THEN a última resposta SHALL ter `OBJETIVO`, o evento `{"t":"selo","i":3}` e o 3 em `selos`, e resolver S2 por `POST /api/resolver` não muda `selos` (T-INT-02; T-S2-05; REQ-GER-12) (AC 170)
Proof: run suite | test_c170 (tests.test_web_s2.TestWebS2.test_c170) ... ok

**C171** - WHEN o selo 3 já foi ganho e chega `POST /api/fase/3/reiniciar` THEN `selos` SHALL continuar com o 3 (REQ-GER-05; T-SES-04) (AC 171)
Proof: run suite | test_c171 (tests.test_web_s2.TestWebS2.test_c171) ... ok

**C172** - WHEN cada estado não objetivo alcançável de S2 é reproduzido pela API e cada ação candidata é tentada e desfeita THEN as ações aceitas SHALL ser as de `sucessores`, e `saidas` traz o mesmo conjunto com os motivos de `validar` (T-WEB-01; T-INT-01) (AC 172)
Proof: walk - a rota do critério conferido no navegador

**C173** - WHEN chega `"politica": "dominancia"` THEN o Resolver SHALL devolver os números da dominância: S1 BFS com 11/8/7/6 e `max_fronteira 4`, e S2 BFS com A-C-E-G-D-F, 23/17/16/11 e `max_fronteira 8` (T-S1-14; T-S2-07) (AC 173)
Proof: walk - a rota do critério conferido no navegador

**C174** - WHEN o jogador escolhe S2 na escolha do cenário do Resolver, ou a aba "dominância", THEN o sistema SHALL mandar `POST /api/resolver` com `"cenario": "s2"` ou `"politica": "dominancia"` e reproduzir a resposta como a de S1; com a dominância, os duplicados dizem "dominados por um estado da AVL" no lugar de "já estavam na AVL" (design §11.1; identidade §5; REQ-F3-06; DEC-04) (AC 174)
Proof: run suite | test_c174 (tests.test_web_s2.TestWebS2.test_c174) ... ok

**C175** - WHEN o jogador escolhe a aba S2 nas abas de mapa da Fase 3 THEN o sistema SHALL pedir "Trocar de mapa reinicia a Fase 3." quando há partida e chamar `iniciar` com `"cenario": "s2"` (REQ-GER-05; L5) (AC 175)
Proof: walk - a rota do critério conferido no navegador

**C176** - WHEN `mecanismo` e `porta` são reproduzidos em S2 THEN a `engrenagem` de H SHALL ganhar a marca `--dado-3` com o rótulo PAINEL e o `cadeado` de B–D se abre (identidade §6, §7 e §9.4; DEC-27) (AC 176)
Proof: walk - a rota do critério conferido no navegador

**C177** - WHEN S2 chega a F THEN a manchete SHALL dizer "Rota concluída: A → C → E → G → D → F", montada da trilha de `estado`, e o selo 3 é anunciado com "Selo 3 recuperado: Rota" (design §9; REQ-GER-12; L20) (AC 177)
Proof: walk - a rota do critério conferido no navegador

**C178** - WHEN alguém abre `#/fase/3?cenario=s2&movimento=0` num servidor novo THEN the system SHALL show S2 com 8 vértices e 10 arestas, seis cadeados (B–D por PAINEL; C–G, D–G e E–G por SEQ; D–F e F–H por AUT), a ficha em A, a energia 8 de 8 e as saídas B, C e H, in `.specs/features/interface-web/captures/fase3-s2-inicial.png` (T-WEB-11; REQ-F3-03) (AC 178)
Proof: browser - #/fase/3?cenario=s2&movimento=0 com movimento=0, salvar `captures/fase3-s2-inicial.running.png`
Proof: run suite | test_c178 (tests.test_web_s2.TestWebS2.test_c178) ... ok

**C179** - WHEN alguém abre `#/fase/3?cenario=s2&jogadas=B,A&movimento=0` num servidor novo THEN the system SHALL show a ficha em A, a trilha A → B → A, a energia 6 de 8 e ACEITO com o aviso "JÁ EXPLORADO", in `.specs/features/interface-web/captures/fase3-s2-ja-explorado.png` (T-WEB-11; T-F4-05) (AC 179)
Proof: browser - #/fase/3?cenario=s2&jogadas=B,A&movimento=0 com movimento=0, salvar `captures/fase3-s2-ja-explorado.running.png`
Proof: run suite | test_c179 (tests.test_web_s2.TestWebS2.test_c179) ... ok

**C180** - WHEN alguém abre `#/fase/3?cenario=s2&jogadas=C,E,G,D,F&movimento=0` num servidor novo THEN the system SHALL show a ficha em F, as pistas SEQ e AUT, a trilha A → C → E → G → D → F, a energia 3 de 8, OBJETIVO e o ponto 3 cheio, in `.specs/features/interface-web/captures/fase3-s2-objetivo.png` (T-WEB-11; T-S2-05) (AC 180)
Proof: browser - #/fase/3?cenario=s2&jogadas=C,E,G,D,F&movimento=0 com movimento=0, salvar `captures/fase3-s2-objetivo.running.png`
Proof: run suite | test_c180 (tests.test_web_s2.TestWebS2.test_c180) ... ok

### W7 - T15 e T17 - Fase 4 com o estado que parece igual e a AVL animada (P1)

**C181** - WHEN `AVL(ao_evento=Coletor())` recebe as chaves da BFS exata de S0 na ordem de descoberta `(0,0,0,0,4) (1,0,0,0,3) (0,0,0,0,2) (2,1,1,0,2) (1,0,0,0,1) (1,1,1,0,1) (0,0,0,0,0) (2,1,1,0,0) (0,1,1,0,0) (3,1,1,0,0)` THEN o JSON de `para_json` SHALL ter `rotacao` RR com `no [0,0,0,0,4]` e LR com `no [2,1,1,0,2]`, nessa ordem, e 3 primitivas (T-WEB-04; T-S0-07) (AC 181)
Proof: run suite | test_c181 (tests.test_web_fase4.TestWebFase4.test_c181) ... ok

**C182** - WHEN a AVL recebe as 17 chaves da BFS exata de S1 na ordem de descoberta THEN os `rotacao` SHALL somar LL 1, RR 4, LR 1 e RL 0, com 7 primitivas (T-WEB-04; T-S1-13) (AC 182)
Proof: walk - a rota do critério conferido no navegador

**C183** - WHEN a AVL recebe 10, 20, 30, 40, 50 e 25 THEN os `rotacao` SHALL ser `{"caso":"RR","no":10}`, `{"caso":"RR","no":30}` e `{"caso":"RL","no":20}`, cada um logo depois de um `desbalanceado` com `fb` −2 no mesmo nó, e o `inserir` de 25 tem `caminho [20, 40, 30]` (T-WEB-04; T-AVL-05) (AC 183)
Proof: walk - a rota do critério conferido no navegador

**C184** - WHEN um `arvore {nos}` é refeito como árvore THEN ele SHALL passar em `verificar_invariantes`, e o retrato de antes da rotação vai só em `desbalanceado.nos` (T-WEB-04; AD-005) (AC 184)
Proof: walk - a rota do critério conferido no navegador

**C185** - WHERE a busca usa `VisitadosAVL`, WHEN o Resolver roda S1 com BFS exata THEN `metricas` SHALL trazer `altura_avl 5`, `rotacoes {"LL":1,"RR":4,"LR":1,"RL":0}` e `rotacoes_primitivas 7`, e `eventos` não traz eventos da AVL (T-S1-13; REQ-MET-01; L12) (AC 185)
Proof: walk - a rota do critério conferido no navegador

**C186** - WHEN chega `POST /api/fase/4/iniciar` THEN `estado.parte` SHALL ser "A", com o par 1 de 6 de S1 (`(E,{SEQ},e2)` pela rota A-B-A-C-E e `(E,{AUT,SEQ},e2)` pela rota A-B-D-C-E) e as chaves ocultas, e `saidas` são as respostas possíveis da pergunta atual (design §8.3 e §8.4; T-F4-01; D19; SUG-04) (AC 186)
Proof: run suite | test_c186 (tests.test_web_fase4.TestWebFase4.test_c186) ... ok

**C187** - WHEN a Parte B chega à sequência `[10,30,20]` e insere as três chaves pela API THEN a terceira resposta SHALL trazer `inserir` e `desbalanceado {"no":10,"fb":-2,"nos":[…]}` e esperar a identificação; `IDENTIFICAR_ROTACAO` com `LL` volta `BLOQUEADO` com "fb(10) = −2 e fb(30) = +1 → caso RL", e com `RL`, `ACEITO` com `rotacao {"caso":"RL","no":10}` e `arvore` (T-F4-09; T-WEB-04; D19) (AC 187)
Proof: run suite | test_c187 (tests.test_web_fase4.TestWebFase4.test_c187) ... ok

**C188** - WHEN a Parte B chega às chaves da BFS de S0 THEN a API SHALL pedir duas identificações, RR e depois LR, e a tentativa repetida de `(2,1,1,0,0)` volta com "estado já registrado — não será expandido" e o evento `repetida {chave}` (T-F4-12; design §8.4) (AC 188)
Proof: walk - a rota do critério conferido no navegador

**C189** - WHEN a Parte A fica toda certa e a Parte B tem um acerto de cada caso LL, RR, LR e RL, em qualquer ordem das partes, THEN a resposta que completa SHALL ter o evento `{"t":"selo","i":4}` e o 4 em `selos` (design §8.4; REQ-GER-12; AD-015) (AC 189)
Proof: run suite | test_c189 (tests.test_web_fase4.TestWebFase4.test_c189) ... ok

**C190** - IF `POST /api/fase/4/desfazer` chega com a Fase 4 iniciada e sem histórico THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "nada a desfazer" (T-WEB-05; T-SES-03) (AC 190)
Proof: run suite | test_c190 (tests.test_web_fase4.TestWebFase4.test_c190) ... ok

**C191** - IF `acao`, `desfazer` ou `reiniciar` chega para a Fase 4 antes de `iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "fase 4 não iniciada" (DEC-25; L9) (AC 191)
Proof: walk - a rota do critério conferido no navegador

**C192** - WHEN o jogador troca entre as abas "Parte A" e "Parte B" THEN o sistema SHALL mandar `ESCOLHER_PARTE {parte}` e mostrar a parte com o progresso que ela guardava (identidade §5; DEC-12; AD-015; D19) (AC 192)
Proof: run suite | test_c192 (tests.test_web_fase4.TestWebFase4.test_c192) ... ok

**C193** - WHEN a Parte A mostra um par THEN o sistema SHALL desenhar dois cartões de estado com posição, pistas e energia, sem a chave, e os botões "Mesma chave" (S) e "Chaves diferentes" (N); nos pares do enunciado, depois "Estado 1" (1) e "Estado 2" (2) para "qual permite entrar em F?" (identidade §9.6; T-F4-08; L24) (AC 193)
Proof: walk - a rota do critério conferido no navegador

**C194** - WHEN a resposta da Parte A chega THEN as chaves SHALL aparecer com os componentes de `difere` acesos e os movimentos válidos de cada estado desenhados num mapa pequeno (identidade §9.6; T-F4-01; DEC-27) (AC 194)
Proof: run suite | test_c194 (tests.test_web_fase4.TestWebFase4.test_c194) ... ok

**C195** - IF a resposta da Parte A está errada THEN o sistema SHALL mostrar o `motivo` com as duas chaves e os movimentos, como "diferentes: (4,2,0,0,2) × (4,3,3,0,2); saídas [C] × [C, F]", e deixar o jogador tentar de novo (T-F4-08; REQ-GER-04) (AC 195)
Proof: run suite | test_c195 (tests.test_web_fase4.TestWebFase4.test_c195) ... ok

**C196** - WHEN a Parte B insere uma chave THEN a chave SHALL descer pelo `caminho`, com contorno azul em cada nó comparado; h e fb mudam pelo `arvore`; e o nó de `desbalanceado` pulsa com contorno `--recusa` e o fb escrito, à espera de LL, RR, LR ou RL (identidade §6 e §9.6; T-F4-09; DEC-27) (AC 196)
Proof: walk - a rota do critério conferido no navegador

**C197** - WHEN o jogador escolhe o caso certo (teclas 1 a 4 para LL, RR, LR e RL) THEN a rotação SHALL acontecer com FLIP dos nós em azul e as arestas se redesenham por `stroke-dashoffset`, terminando no `arvore` da resposta (identidade §6 e §9.6; DEC-27; L24) (AC 197)
Proof: run suite | test_c197 (tests.test_web_fase4.TestWebFase4.test_c197) ... ok

**C198** - WHEN alguém abre `#/fase/4?movimento=0` num servidor novo THEN the system SHALL show a aba "Parte A" ativa, o par 1 de 6 com `(E,{SEQ},e2)` pela rota A-B-A-C-E e `(E,{AUT,SEQ},e2)` pela rota A-B-D-C-E, a pergunta "mesma chave?" e as chaves ocultas, in `.specs/features/interface-web/captures/fase4-a-inicial.png` (T-WEB-11; T-F4-01) (AC 198)
Proof: browser - #/fase/4?movimento=0 com movimento=0, salvar `captures/fase4-a-inicial.running.png`
Proof: run suite | test_c198 (tests.test_web_fase4.TestWebFase4.test_c198) ... ok

**C199** - WHEN alguém abre `#/fase/4?jogadas=diferente,qual:2&movimento=0` num servidor novo THEN the system SHALL show as chaves (4,2,0,0,2) e (4,3,3,0,2) com os componentes P e L acesos, os mapas pequenos com os movimentos [C] e [C, F] e ACEITO, in `.specs/features/interface-web/captures/fase4-a-resposta.png` (T-WEB-11; T-F4-01) (AC 199)
Proof: browser - #/fase/4?jogadas=diferente,qual:2&movimento=0 com movimento=0, salvar `captures/fase4-a-resposta.running.png`
Proof: run suite | test_c199 (tests.test_web_fase4.TestWebFase4.test_c199) ... ok

**C200** - WHEN alguém abre `#/fase/4?jogadas=parte:b,inserir,inserir,inserir,ll,inserir,inserir,inserir,rr,inserir,inserir,inserir,lr,inserir,inserir,inserir,ll&movimento=0` num servidor novo THEN the system SHALL show a sequência 4, [10,30,20], antes da rotação, com o nó 10 em contorno `--recusa` e "fb −2", o nó 30 com "fb +1", h e fb em todos os nós, o callout com "fb(10) = −2 e fb(30) = +1 → caso RL" e BLOQUEADO, in `.specs/features/interface-web/captures/fase4-b-rl.png` (T-WEB-11; T-F4-09) (AC 200)
Proof: browser - #/fase/4?jogadas=parte:b,inserir,inserir,inserir,ll,inserir,inserir,inserir,rr,inserir,inserir,inserir,lr,inserir,inserir,inserir,ll&movimento=0 com movimento=0, salvar `captures/fase4-b-rl.running.png`
Proof: run suite | test_c200 (tests.test_web_fase4.TestWebFase4.test_c200) ... ok

**C201** - WHILE uma resposta da Parte B com eventos da AVL é reproduzida, o rodapé SHALL mostrar os controles de passo e o selo de execução do critério 143: a rota `#/fase/4?jogadas=parte:b,inserir,inserir,inserir,ll,inserir,inserir,inserir,rr,inserir,inserir,inserir,lr,inserir,inserir,inserir&passo=1` SHALL parar a reprodução da última ficha em "passo 1 de 2", depois do `inserir` da chave 20 pelo `caminho` [10, 30] e antes do `desbalanceado` do nó 10 (critério 187), com "Reproduzir" e "eventos da API · pausado". No último quadro, o rodapé SHALL voltar às ações da fase, e uma resposta sem eventos, como a recusa de LL, SHALL tirar o selo da tela, como na captura `fase4-b-rl` (identidade §4, §5 e §8.4; DEC-27; T-F4-09) (AC 201)
Proof: run suite | test_c201 (tests.test_web_fase4.TestWebFase4.test_c201) ... ok

### W8 - T15 e T17 - progresso, Fase 5 e Cofre (P1)

**C202** - WHEN `selos` é [1, 2, 3], carregado de um progresso feito jogando, e chega `POST /api/fase/5/iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO`, "falta: selo 4", `estado null` e `saidas []` (T-WEB-07; T-F5-14; DEC-15) (AC 202)
Proof: run suite | test_c202 (tests.test_web_fase5.TestWebFase5.test_c202) ... ok

**C203** - WHEN `selos` é [1, 2, 3, 4] e chega `POST /api/fase/5/iniciar` THEN a API SHALL responder `ok: true`, com `aviso` começando por "Os quatro selos das fases anteriores foram recuperados." e `estado.etapa "LOTE"` com os lotes "Verídia-Centro" e "Verídia-Norte", nessa ordem (T-WEB-07; T-F5-14; L8) (AC 203)
Proof: run suite | test_c203 (tests.test_web_fase5.TestWebFase5.test_c203) ... ok

**C204** - WHEN `selos` é [1, 2, 3, 4] e chega `POST /api/progresso/salvar` com `{"nome":"demo"}` THEN a API SHALL gravar `progresso/demo.json` na pasta de trabalho e responder `{"ok":true,"motivo":"","aviso":"progresso salvo em progresso/demo.json","selos":[1,2,3,4]}` (T-WEB-07; T-MEN-02; L8) (AC 204)
Proof: run suite | test_c204 (tests.test_web_fase5.TestWebFase5.test_c204) ... ok

**C205** - WHEN um servidor novo recebe `POST /api/progresso/carregar` com `{"nome":"demo"}` THEN `selos` SHALL ser [1, 2, 3, 4] e `GET /api/estado` dá `fase5_liberada true` (T-WEB-07; T-MEN-02) (AC 205)
Proof: run suite | test_c205 (tests.test_web_fase5.TestWebFase5.test_c205) ... ok

**C206** - IF `progresso/demo.json` está corrompido (JSON inválido, `selos` fora de 1 a 5 ou com repetição) THEN `carregar` SHALL responder 200 com `ok: false` e "progresso não carregado: progresso/demo.json está corrompido (<motivo>)", e `selos` continua o de antes (T-WEB-07; T-MEN-02; RNF-03) (AC 206)
Proof: run suite | test_c206 (tests.test_web_fase5.TestWebFase5.test_c206) ... ok

**C207** - IF `progresso/demo.json` não existe THEN `carregar` SHALL responder 200 com `ok: false` e "progresso não carregado: progresso/demo.json não existe" (T-MEN-02; RNF-03) (AC 207)
Proof: run suite | test_c207 (tests.test_web_fase5.TestWebFase5.test_c207) ... ok

**C208** - IF o nome não casa com `^[a-z0-9-]{1,32}$` THEN `salvar` e `carregar` SHALL responder 200 com `ok: false` e "nome inválido: use de 1 a 32 letras minúsculas, algarismos ou hífen", sem criar arquivo; aceitos: `demo`, `partida-1`, `a` e um nome de 32 caracteres; recusados: `Demo`, `a/b`, `..`, `../x`, nome vazio, 33 caracteres, `ação` e `demo.json` (T-WEB-07; design §11.4) (AC 208)
Proof: walk - a rota do critério conferido no navegador

**C209** - WHEN o servidor sobe sem selos THEN `GET /api/estado` SHALL trazer também `fase5_liberada false`, `fase5_motivo "faltam: selos 1, 2, 3, 4"`, `cofre_aberto false` e `cofre_motivo "faltam: selos 1, 2, 3, 4, 5"` (design §9 e §11.4; REQ-GER-11; L8) (AC 209)
Proof: run suite | test_c209 (tests.test_web_fase5.TestWebFase5.test_c209) ... ok

**C210** - WHEN `selos` é [1, 2, 3, 4] THEN `GET /api/estado` SHALL dar `cofre_aberto false` e `cofre_motivo "falta: selo 5"` (T-WEB-08; T-F5-09) (AC 210)
Proof: run suite | test_c210 (tests.test_web_fase5.TestWebFase5.test_c210) ... ok

**C211** - WHEN a Fase 5 é jogada inteira pela API com o roteiro de T-INT-03 (lote "Verídia-Centro"; `ORDENAR` merge com a regra de auditoria; `GUARDAR`, `ACEITAR`, `ARQUIVAR`, `ACEITAR`, `ARQUIVAR`, `RETIRAR`, `ACEITAR`; `MOVER` C, E, C, J, I, J, K, L, G, D, F) THEN a última resposta SHALL ter `OBJETIVO`, `estado.relatorio.consistente true` com os 7 itens ✓, os eventos `{"t":"selo","i":5}` e `{"t":"cofre","aberto":true}` e `selos [1,2,3,4,5]`, e `GET /api/estado` dá `cofre_aberto true` (T-WEB-08; T-INT-03; T-F5-08) (AC 211)
Proof: run suite | test_c211 (tests.test_web_fase5.TestWebFase5.test_c211) ... ok

**C212** - WHEN a etapa de rota da Fase 5 recebe A-C-J-I-A-H-A-B-D-F THEN a resposta que chega a F SHALL ter `ACEITO`, `aviso "cadeia incompleta: faltam E1, E6"` e `concluida` falso (T-F5-07; design §10.4) (AC 212)
Proof: run suite | test_c212 (tests.test_web_fase5.TestWebFase5.test_c212) ... ok

**C213** - WHERE o cenário tem cadeia (S3 na etapa de rota da Fase 5), WHEN a ficha chega ao local da próxima evidência THEN a API SHALL mandar `{"t":"cadeia","evidencia":"E2","k":1}` depois do `andar`: na rota C, E, C, J, o quarto movimento traz esse evento (design §10.3; T-F5-03; L12) (AC 213)
Proof: walk - a rota do critério conferido no navegador

**C214** - WHEN o Resolver roda S3 com BFS exata e nenhum selo ganho THEN a API SHALL responder `ok: true`, a rota A-C-E-C-J-I-J-K-L-G-D-F, `descobertos 1444`, `visitados 1146`, `expandidos 1145`, `duplicados 2020` e `max_fronteira 320`, e, com `"eventos": true`, 5756 eventos (T-WEB-07; T-F5-14; T-F5-04) (AC 214)
Proof: walk - a rota do critério conferido no navegador

**C215** - WHEN uma resposta tem mais de 120 eventos THEN o reprodutor SHALL agrupar ⌈eventos ÷ 120⌉ eventos seguidos por passo: S3 com BFS (5756 eventos) mostra "passo 1 de 120", e End leva ao último quadro em menos de 1 s (identidade §8.7; design §11.5; DEC-27; L14) (AC 215)
Proof: run suite | test_c215 (tests.test_web_fase5.TestWebFase5.test_c215) ... ok

**C216** - WHILE a árvore de busca tem mais de 40 nós, o Resolver SHALL desenhá-la como pontos por profundidade, com rótulo só nos nós da rota e a contagem por nível (identidade §8.7; REQ-F5-09; L14) (AC 216)
Proof: walk - a rota do critério conferido no navegador

**C217** - WHEN o jogador escolhe a aba S3 no Resolver e aperta "Resolver" THEN o sistema SHALL mandar `POST /api/resolver` com `"cenario": "s3"`, sem exigir selo (T-F5-14; design §11.1) (AC 217)
Proof: run suite | test_c217 (tests.test_web_fase5.TestWebFase5.test_c217) ... ok

**C218** - WHEN `#/fase/5` abre com selos faltando THEN o sistema SHALL mostrar só a faixa, o `cadeado` e o `motivo`, como "falta: selo 4" (identidade §5; T-F5-14; DEC-15) (AC 218)
Proof: walk - #/fase/5 conferido no navegador

**C219** - WHEN a Fase 5 abre THEN o sistema SHALL mostrar o pipeline lote, ordenação, custódia, rota e relatório em linha, com a etapa de `estado.etapa` em destaque e a peça da fase dela em tamanho compacto (identidade §9.7; DEC-27) (AC 219)
Proof: walk - a rota do critério conferido no navegador

**C220** - WHEN o jogador age na etapa ativa da Fase 5 THEN cada controle SHALL mandar a ação dela (`SELECIONAR {lote}`, `ORDENAR {algoritmo, criterio}`, as quatro da Fase 2 ou `MOVER {destino}`), e a tela passa à etapa de `estado.etapa` da resposta (identidade §9.7; REQ-TST-10) (AC 220)
Proof: run suite | test_c220 (tests.test_web_fase5.TestWebFase5.test_c220) ... ok

**C221** - WHEN o relatório de encerramento chega THEN os itens SHALL aparecer um a um, com `check` (✓) ou ✗ e o motivo, e "consistente" enche o quinto ponto (identidade §9.7; T-F5-08; DEC-27) (AC 221)
Proof: walk - a rota do critério conferido no navegador

**C222** - WHEN `#/cofre` abre com os cinco selos THEN os pontos SHALL viajar até o cadeado, a alça sobe e a manchete final aparece, nessa ordem (identidade §9.8; REQ-GER-11; DEC-27) (AC 222)
Proof: walk - #/cofre conferido no navegador

**C223** - WHEN `#/cofre` abre sem os cinco selos THEN a tela SHALL mostrar o cadeado fechado e o `cofre_motivo`, como "falta: selo 5" (identidade §9.8; T-F5-09) (AC 223)
Proof: walk - #/cofre conferido no navegador

**C224** - WHEN `#/jogar` abre THEN a Fase 5 SHALL mostrar `fase5_motivo` enquanto travada, e a lista traz também "Cofre de Verificação", "Salvar progresso" e "Carregar progresso" (RF01; design §14 item 6; D20) (AC 224)
Proof: run suite | test_c224 (tests.test_web_fase5.TestWebFase5.test_c224) ... ok

**C225** - WHEN o jogador digita um nome em "Salvar progresso" e confirma THEN o sistema SHALL chamar `POST /api/progresso/salvar` e mostrar o `aviso`, como "progresso salvo em progresso/demo.json", ou o `motivo` da recusa (RF01; T-MEN-02; D20) (AC 225)
Proof: run suite | test_c225 (tests.test_web_fase5.TestWebFase5.test_c225) ... ok

**C226** - WHEN o jogador digita um nome em "Carregar progresso" e confirma THEN o sistema SHALL chamar `POST /api/progresso/carregar` e encher na faixa os pontos de `selos`, ou mostrar o `motivo` da recusa (RF01; T-MEN-02; D20) (AC 226)
Proof: run suite | test_c226 (tests.test_web_fase5.TestWebFase5.test_c226) ... ok

**C227** - WHEN a abertura abre com progresso carregado THEN os pontos ganhos SHALL encher um a um, em 0,6 s cada, e com `movimento=0` aparecem já cheios (identidade §5 e §9.1; DEC-27) (AC 227)
Proof: run suite | test_c227 (tests.test_web_fase5.TestWebFase5.test_c227) ... ok

**C228** - WHEN uma rota leva `progresso=<nome>` THEN o sistema SHALL chamar `POST /api/progresso/carregar` com esse nome antes de qualquer outra chamada (identidade §4; T-WEB-11; L6; L7) (AC 228)
Proof: run suite | test_c228 (tests.test_web_fase5.TestWebFase5.test_c228) ... ok

**C229** - WHEN `python3 tests/web/preparar_capturas.py <pasta>` roda THEN ele SHALL jogar as fases pela API e gravar na pasta `progresso/selos-123.json`, `progresso/selos-1234.json` e `progresso/cinco-selos.json`, com os selos [1, 2, 3], [1, 2, 3, 4] e [1, 2, 3, 4, 5] (T-WEB-11; design §14 item 6; L7) (AC 229)
Proof: run suite | test_c229 (tests.test_web_fase5.TestWebFase5.test_c229) ... ok

**C230** - IF `POST /api/fase/5/desfazer` chega com a Fase 5 iniciada e sem histórico THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "nada a desfazer" (T-WEB-05; T-SES-03) (AC 230)
Proof: run suite | test_c230 (tests.test_web_fase5.TestWebFase5.test_c230) ... ok

**C231** - IF `acao`, `desfazer` ou `reiniciar` chega para a Fase 5 antes de `iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "fase 5 não iniciada" (DEC-25; L9) (AC 231)
Proof: walk - a rota do critério conferido no navegador

**C232** - WHEN alguém abre `#/fase/5?progresso=selos-123&movimento=0` num servidor novo THEN the system SHALL show os pontos 1, 2 e 3 cheios, o `cadeado` e "falta: selo 4", sem pipeline, in `.specs/features/interface-web/captures/fase5-travada.png` (T-WEB-11; T-F5-14) (AC 232)
Proof: browser - #/fase/5?progresso=selos-123&movimento=0 com movimento=0, salvar `captures/fase5-travada.running.png`
Proof: run suite | test_c232 (tests.test_web_fase5.TestWebFase5.test_c232) ... ok

**C233** - WHEN alguém abre `#/fase/5?progresso=selos-1234&movimento=0` num servidor novo THEN the system SHALL show a manchete com "Os quatro selos das fases anteriores foram recuperados." e a segunda frase da abertura do §9 do EP, o pipeline lote → ordenação → custódia → rota → relatório com "lote" ativo e os lotes "Verídia-Centro" e "Verídia-Norte", in `.specs/features/interface-web/captures/fase5-inicial.png` (T-WEB-11; T-F5-14) (AC 233)
Proof: browser - #/fase/5?progresso=selos-1234&movimento=0 com movimento=0, salvar `captures/fase5-inicial.running.png`
Proof: run suite | test_c233 (tests.test_web_fase5.TestWebFase5.test_c233) ... ok

**C234** - WHEN alguém abre `#/fase/5?progresso=selos-1234&jogadas=lote:Ver%C3%ADdia-Norte&movimento=0` num servidor novo THEN the system SHALL show a etapa "lote" ainda ativa e BLOQUEADO com "id VR-0107 repetido", in `.specs/features/interface-web/captures/fase5-lote-recusado.png` (T-WEB-11; T-F5-01) (AC 234)
Proof: browser - #/fase/5?progresso=selos-1234&jogadas=lote:Ver%C3%ADdia-Norte&movimento=0 com movimento=0, salvar `captures/fase5-lote-recusado.running.png`
Proof: run suite | test_c234 (tests.test_web_fase5.TestWebFase5.test_c234) ... ok

**C235** - WHEN alguém abre `#/fase/5?progresso=selos-1234&jogadas=lote:Ver%C3%ADdia-Centro,ordenar:merge:zona.secao.timestamp,guardar,aceitar,arquivar,aceitar,arquivar,retirar,aceitar,C,E,C,J,I,J,K,L,G,D,F&movimento=0` num servidor novo THEN the system SHALL show as evidências E1…E6 = VR-0107, VR-0112, VR-0103, VR-0110, VR-0101, VR-0105, a cadeia E2, E4, E1, E6 nos locais J, I, K, L, a rota A-C-E-C-J-I-J-K-L-G-D-F com 11 movimentos, o relatório com os 7 itens ✓ e "consistente" e o ponto 5 cheio, in `.specs/features/interface-web/captures/fase5-consistente.png` (T-WEB-11; T-INT-03) (AC 235)
Proof: browser - #/fase/5?progresso=selos-1234&jogadas=lote:Ver%C3%ADdia-Centro,ordenar:merge:zona.secao.timestamp,guardar,aceitar,arquivar,aceitar,arquivar,retirar,aceitar,C,E,C,J,I,J,K,L,G,D,F&movimento=0 com movimento=0, salvar `captures/fase5-consistente.running.png`
Proof: run suite | test_c235 (tests.test_web_fase5.TestWebFase5.test_c235) ... ok

**C236** - WHEN alguém abre `#/cofre?progresso=selos-1234&movimento=0` num servidor novo THEN the system SHALL show o cadeado fechado, os pontos 1 a 4 cheios e "falta: selo 5", in `.specs/features/interface-web/captures/cofre-fechado.png` (T-WEB-11; T-F5-09) (AC 236)
Proof: browser - #/cofre?progresso=selos-1234&movimento=0 com movimento=0, salvar `captures/cofre-fechado.running.png`
Proof: run suite | test_c236 (tests.test_web_fase5.TestWebFase5.test_c236) ... ok

**C237** - WHEN alguém abre `#/cofre?progresso=cinco-selos&movimento=0` num servidor novo THEN the system SHALL show o último quadro com os cinco pontos cheios junto do cadeado aberto, a manchete de até 2 linhas a 68 px e o lede com "os cinco selos estão reunidos e a trilha é consistente", no texto das telas de referência, in `.specs/features/interface-web/captures/cofre-aberto.png` (T-WEB-11; REQ-GER-11) (AC 237)
Proof: browser - #/cofre?progresso=cinco-selos&movimento=0 com movimento=0, salvar `captures/cofre-aberto.running.png`
Proof: run suite | test_c237 (tests.test_web_fase5.TestWebFase5.test_c237) ... ok

### W9 - T15 e T17 - Instruções, Resultados e Sair (P1)

**C238** - WHEN chega `GET /api/instrucoes/3` no meio de uma partida de S1 THEN `titulo`, `objetivo`, `comandos`, `selo` e `regras` SHALL ser iguais aos de `instrucoes(3)` do domínio, inclusive os textos de recusa, e `GET /api/estado` fica igual antes e depois (design §11.1; REQ-GER-04; D18; Armadilha A20) (AC 238)
Proof: run suite | test_c238 (tests.test_web_resultados.TestWebResultados.test_c238) ... ok

**C239** - WHEN chega `GET /api/instrucoes/3` THEN `exemplo` SHALL trazer `cenario "s0"`, as ações B, F, D, B e F e as 5 respostas de uma `SessaoManual` temporária, a segunda com `BLOQUEADO` e "porta AUT@BF fechada (requer AUT)" e a última com `OBJETIVO` (identidade §9.10; REQ-GER-09; L23) (AC 239)
Proof: run suite | test_c239 (tests.test_web_resultados.TestWebResultados.test_c239) ... ok

**C240** - IF chega `GET /api/instrucoes/6` THEN a API SHALL responder 404 com "não encontrado" (design §11.1; T-WEB-09; L9) (AC 240)
Proof: run suite | test_c240 (tests.test_web_resultados.TestWebResultados.test_c240) ... ok

**C241** - WHEN chega `GET /api/resultados` THEN a API SHALL responder com `execucoes`, `benchmarks`, `bfs_dfs`, `relatorio_final` e `uso_iag`, e `bfs_dfs` vem na ordem do Merge Sort do domínio por `expandidos`: 16, 16, 35, 36, 241, 330, 984 e 1145 (S2 BFS dominância, S2 DFS dominância, S2 BFS exata, S2 DFS exata, S3 BFS dominância, S3 DFS dominância, S3 DFS exata, S3 BFS exata) (T-F5-10; RF12; design §11.3) (AC 241)
Proof: run suite | test_c241 (tests.test_web_resultados.TestWebResultados.test_c241) ... ok

**C242** - WHEN chega `GET /api/resultados` THEN `benchmarks` SHALL ser o conteúdo de `docs/relatorio/benchmark.json`, ou `null` com o aviso "benchmark ainda não rodado: use python3 -m urna_logica benchmark" quando o arquivo falta (REQ-MET-01; AD-016) (AC 242)
Proof: run suite | test_c242 (tests.test_web_resultados.TestWebResultados.test_c242) ... ok

**C243** - WHILE a Fase 5 não foi concluída, `relatorio_final` SHALL trazer o aviso "relatório de encerramento ainda não emitido: conclua a Fase 5" (RF12; design §10.5) (AC 243)
Proof: walk - a rota do critério conferido no navegador

**C244** - WHEN chega `GET /api/resultados` THEN `uso_iag.linhas` SHALL trazer as linhas de `docs/uso_iag.md`, cada uma com as 6 colunas do §14.4 do EP (RF12; design §11.3) (AC 244)
Proof: run suite | test_c244 (tests.test_web_resultados.TestWebResultados.test_c244) ... ok

**C245** - IF `docs/uso_iag.md` não existe THEN `uso_iag` SHALL trazer `linhas []` e `aviso "docs/uso_iag.md não encontrado"`, sem erro 500 (RF12; RNF-03) (AC 245)
Proof: walk - a rota do critério conferido no navegador

**C246** - WHEN chega `POST /api/sair` com `{}` THEN a API SHALL responder `{"ok": true, "motivo": ""}` e o processo termina com código 0 em até 2 s (design §11.4; RF01; Armadilha A14) (AC 246)
Proof: run suite | test_c246 (tests.test_web_resultados.TestWebResultados.test_c246) ... ok

**C247** - WHEN o jogador aperta 0 na abertura THEN o sistema SHALL pedir confirmação e, confirmada, chamar `POST /api/sair` e mostrar "Servidor encerrado. Pode fechar esta aba." (RF01; L20) (AC 247)
Proof: run suite | test_c247 (tests.test_web_resultados.TestWebResultados.test_c247) ... ok

**C248** - IF uma chamada à API falha por rede THEN o sistema SHALL mostrar "Sem resposta do servidor local. Rode python3 -m urna_logica." e manter a última tela (RNF-03; L20) (AC 248)
Proof: run suite | test_c248 (tests.test_web_resultados.TestWebResultados.test_c248) ... ok

**C249** - WHEN `#/resultados` abre THEN as barras SHALL seguir a ordem de `bfs_dfs`, crescendo com FLIP, com rótulo direto à esquerda e valor na ponta, e as contagens C e M por tamanho e a tabela de uso de IA vêm da resposta; com um dublê que devolve as linhas fora de ordem, a tela mantém a ordem recebida (identidade §5 e §9.9; RF12; Armadilha A22) (AC 249)
Proof: run suite | test_c249 (tests.test_web_resultados.TestWebResultados.test_c249) ... ok

**C250** - WHEN `#/instrucoes/<n>` abre THEN o sistema SHALL mostrar os textos de `GET /api/instrucoes/<n>` com abas de 1 a 5 e reproduzir o exemplo de `exemplo.respostas` (identidade §9.10; design §11.1; REQ-GER-09) (AC 250)
Proof: run suite | test_c250 (tests.test_web_resultados.TestWebResultados.test_c250) ... ok

**C251** - WHEN o jogador aperta ? THEN o endereço SHALL passar a `#/instrucoes/<n>` da fase aberta, a `#/instrucoes/3` no Resolver e a `#/instrucoes/1` nas outras telas (identidade §10; REQ-GER-09; L24) (AC 251)
Proof: walk - #/instrucoes/<n> conferido no navegador

**C252** - WHEN a fatia W9 fecha THEN `docs/notas/T15.md` SHALL existir com a seção "Para explicar na apresentação" (a ideia, a complexidade e onde o código está) (tasks §0 regra 4; REQ-IAG-02; CLAUDE.md) (AC 252)
Proof: walk - a rota do critério conferido no navegador

**C253** - WHEN alguém abre `#/resultados?movimento=0` num servidor novo THEN the system SHALL show as barras de `expandidos` na ordem da API (S2 BFS dominância 16, S2 DFS dominância 16, S2 BFS exata 35, S2 DFS exata 36, S3 BFS dominância 241, S3 DFS dominância 330, S3 DFS exata 984, S3 BFS exata 1 145), as contagens C e M por tamanho e a tabela de `docs/uso_iag.md`, in `.specs/features/interface-web/captures/resultados.png` (T-WEB-11; T-F5-10; RF12) (AC 253)
Proof: browser - #/resultados?movimento=0 com movimento=0, salvar `captures/resultados.running.png`
Proof: run suite | test_c253 (tests.test_web_resultados.TestWebResultados.test_c253) ... ok

**C254** - WHEN alguém abre `#/instrucoes/3?movimento=0` num servidor novo THEN the system SHALL show a aba 3 ativa com título, objetivo, comandos e o selo 3 "Rota", as regras com os textos de recusa do domínio ("sem conexão", "porta AUT@BF fechada (requer AUT)", "energia insuficiente", "nada a desfazer", "fase concluída") e o aviso "JÁ EXPLORADO", e o exemplo de S0 no último quadro, in `.specs/features/interface-web/captures/instrucoes-3.png` (T-WEB-11; REQ-GER-04) (AC 254)
Proof: browser - #/instrucoes/3?movimento=0 com movimento=0, salvar `captures/instrucoes-3.running.png`
Proof: run suite | test_c254 (tests.test_web_resultados.TestWebResultados.test_c254) ... ok

### W10 - T17 e T18 - uso só com teclado, projetor e jogabilidade (P1)

**C255** - WHEN a reprodução de cada estrutura do bônus é pausada no meio (fila, pilha e lista num `transferir` da Fase 2; AVL numa `rotacao` da Parte B; árvore de busca num `descobrir` do Resolver) THEN `document.getAnimations()` SHALL listar ao menos uma animação da peça daquela estrutura (DEC-27; SUG-08; REQ-GER-02) (AC 255)
Proof: walk - a rota do critério conferido no navegador

**C256** - WHEN `python3 tests/web/capturas.py` refaz as 28 rotas de captura como <nome>.running.png, cada uma num servidor novo e pela rota do critério da captura, THEN cada imagem SHALL ter exatamente 1920 × 1080 px, o tamanho das capturas aprovadas em `.specs/features/interface-web/captures/`, gerada pelo comando do Chrome da identidade §11 (`--headless=new --hide-scrollbars --window-size=1920,1080 --virtual-time-budget=8000`), e SHALL ser julgada igual à captura aprovada pelo sub-agente de telas, menos o que `## Differences from the source` lista, e passar nas 9 perguntas de conferência da identidade §11 (T-WEB-11; DEC-26; identidade §4 e §11) (AC 256)
Proof: run suite | test_c256 (tests.test_web_telas.TestWebTelas.test_c256) ... ok

**C257** - WHEN as 28 rotas de captura abrem no Chrome sem janela THEN o registro de rede SHALL ter só pedidos a 127.0.0.1, e o console não tem erro nem violação de CSP (T-WEB-10; AD-013; DEC-24) (AC 257)
Proof: run suite | test_c257 (tests.test_web_telas.TestWebTelas.test_c257) ... ok

**C258** - WHEN o roteiro de teclado roda (`#/` → 1 → 3 → aba S1 → B → A → U → D → F) THEN o sistema SHALL chegar ao OBJETIVO de S1 sem mouse, com o foco visível em todo controle tocado e cada resultado anunciado na região `aria-live` (T-WEB-12; L24) (AC 258)
Proof: walk - #/ conferido no navegador

**C259** - WHILE o modo projetor está ligado, a 1920 × 1080 e a 1280 × 720, nenhuma tela das 28 rotas SHALL ter texto abaixo de 20 px, elemento fora da área segura de 96 px nas laterais e 72 px em cima e embaixo, ou barra de rolagem (T-WEB-12; identidade §4 e §10) (AC 259)
Proof: walk - a rota do critério conferido no navegador

**C260** - WHILE o tema escuro do sistema está emulado, as 28 rotas SHALL dar capturas iguais, pixel a pixel, às do tema claro (identidade §10 e §12; DEC-26) (AC 260)
Proof: walk - a rota do critério conferido no navegador

**C261** - WHEN cada tela animada (Fases 1 a 5, Resolver, Cofre, Resultados e Instruções) é capturada com `movimento=0`, depois de End e no fim da animação completa THEN as três capturas SHALL ser iguais pixel a pixel (T-WEB-12; identidade §8.3 e §8.5; design §11.6) (AC 261)
Proof: walk - a rota do critério conferido no navegador

**C262** - IF `python3 -m unittest` está vermelho THEN nenhuma captura SHALL ser aprovada e nenhuma tarefa de tela fecha (tasks §0 regra 8; identidade §11; DEC-27) (AC 262)
Proof: walk - a rota do critério conferido no navegador

**C263** - WHEN T18 roda THEN um agente que não leu o código SHALL jogar cada fase pela web só com a tela de Instruções e registrar em `docs/jogabilidade/T18.md`, numa tabela por fase, o tempo, onde travou e os textos ajustados, com os ajustes feitos no catálogo `MENSAGENS` do domínio ou em `static/js/textos.js` e T-WEB-11 refeito sem regressão (tasks §2 T18; REQ-GER-04; REQ-GER-09; L28) (AC 263)
Proof: run suite | test_c263 (tests.test_web_teclado.TestWebTeclado.test_c263) ... ok

**C264** - WHEN a fatia W10 fecha THEN `docs/notas/T17.md` e `docs/notas/T18.md` SHALL existir com a seção "Para explicar na apresentação" (a ideia, a complexidade e onde o código está) (tasks §0 regra 4; REQ-IAG-02; CLAUDE.md) (AC 264)
Proof: walk - a rota do critério conferido no navegador

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| rotas da API de Surface (16) | `/` C1 · `/static/<arquivo>` C14 · `/api/estado` C17 · `/api/cenario/<id>` C68 · `/api/fase/<n>/iniciar` C16 · `/api/fase/<n>/acao` C16 · `/api/fase/<n>/desfazer` C16 · `/api/fase/<n>/reiniciar` C16 · `/api/fase/2/dica` C151 · `/api/resolver` C89 · `/api/ordenar` C121 · `/api/instrucoes/<n>` C238 · `/api/resultados` C241 · `/api/progresso/salvar` C204 · `/api/progresso/carregar` C205 · `/api/sair` C246 | - |
| capturas de referência (28) | abertura C29 · cofre-aberto C237 · cofre-fechado C236 · fase1-comparar C141 · fase1-erro-zona C140 · fase1-inicial C139 · fase1-sucesso C142 · fase2-armadilha C166 · fase2-inicial C165 · fase2-vitoria C167 · fase3-s0-recusa C88 · fase3-s1-bd C87 · fase3-s1-inicial C86 · fase3-s2-inicial C178 · fase3-s2-ja-explorado C179 · fase3-s2-objetivo C180 · fase4-a-inicial C198 · fase4-a-resposta C199 · fase4-b-rl C200 · fase5-consistente C235 · fase5-inicial C233 · fase5-lote-recusado C234 · fase5-travada C232 · instrucoes-3 C254 · resolver-s1-bfs C117 · resolver-s1-bfs-passo19 C118 · resolver-s1-lado-a-lado C119 · resultados C253 | - |

## Swept

- validation: C9
- failure modes: C7
- idempotency: C26
- authorization: C1
- concurrency: n/a - um jogador num servidor local; o plano não promete sessões paralelas
- data lifecycle: C49
- dependency failure: C20
- state transitions: C17
- observability: C53

## Handoff

**Settled mid-build:** C120 sem a ordem de commits (AD-030); C27 ignora comentários de SVG (AD-031); C107 e C118 seguem a captura aprovada (AD-032); C136 com a frase do domínio (AD-033); layout de passos da Fase 1 (AD-034); Resultados e Instruções com o conteúdo real (AD-036); ajustes do T18 nas telas (AD-037); provas da web apontadas aos testes reais e C107 percorrido (AD-038)
**Dispatched:** 07/12 23h05: um agente Opus é o Verifier das duas features, com a comparação de telas (AD-021); relatório em `verification.md` e `screens.md` das duas features
**Boundary:** C1-C264 closed at 0914b83
**Abandoned:** none
**Walked:** W1 no Chrome sem janela: C3, C7, C10, C30 a C40, C45 e C46; W2 e W3: C50, C56, C58, C61, C65, C67, C72, C73, C76-C78, C80, C81, C83-C85, C98, C99, C102-C106, C108-C113, C115, C116 e C120 (C91-C93, C95 e C96 só por teste de API); W4 e W5: C123-C128, C130-C132, C135, C136, C138, C145-C148, C150, C157, C159 e C161; W6 e W7: C169, C172, C173, C175-C177, C182-C185, C188, C191, C193 e C196; W8 a W10: C208, C213, C214, C216, C218, C219, C221-C223, C231, C243, C245, C251, C252, C255, C258-C262 e C264; C43 e C44 pelas notas T15 e T16 e pelas linhas do registro de IAG; C107 pelo Verifier em 07/12, no Chrome sem janela: manchete e lede de 186 quadros de S0, S1, S2 e S3, BFS e DFS, iguais à regra (AD-032, AD-038)
