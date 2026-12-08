# Notas da noite de 8 para 9 de dezembro de 2026

Ramo `noite/perfil-cinematografico`, pull request #1 para o `main`, **por juntar**. Nada foi enviado para o `main`, não criei repositórios, não liguei o GitHub Pages e não toquei no pulso, no cofre nem na bancada (só os li e corri os testes em cópias temporárias).

Legenda: **verificado** quer dizer que vi acontecer; **inferido** quer dizer que concluí sem ver.

## 1. Feito e verificado

**Gerador corrigido primeiro.** O `gerar.py` escreve em `assets/` e os tipos de letra são procurados pelo nome (variável `AZULEJO_FONTES`, pasta `azulejo/fontes/`, pastas do sistema, `fc-match`). Antes de mudar o desenho, confirmei que o gerador corrigido reproduzia os 16 SVG antigos byte a byte. Dependências em `requirements.txt`, ambiente em `.venv/` (ignorado pelo git). Nada instalado globalmente.

**Os 38 SVG de `assets/` saem todos do gerador.** Apaguei a pasta e voltei a gerar duas vezes: `git status` limpo. O workflow repete esta prova no Ubuntu do GitHub (passo «The committed SVG files come out of the generator») e passou, o que também mostra que os tipos de letra do runner dão os mesmos traçados que os do teu Debian. O maior ficheiro tem 49 kB (o limite que deste era 150 kB); cada azulejo é definido uma vez e repetido com `<use>`.

**Banner (ponto 1).** Grelha vazia, os azulejos cobrem a parede toda em cascata até 1,6 s, uma faixa de luz atravessa o vidrado e os azulejos sobre o nome são levantados; aos 3,3 s está parado no desenho de hoje. Corre uma vez.

![Banner em nove instantes, claro e escuro](docs/noite/filme-banner.png)

- O desenho sem CSS é o desenho final: comparei o SVG sem a folha de estilos com o último fotograma e só diferem linhas de suavização de contornos, nenhum elemento.
- Em ecrã estreito (375 px) nada fica cortado e não há deslocamento horizontal.

**Cartões de projeto (ponto 2).** Li os três README antes de desenhar.

- **pulso** desenha a série real da mediana do GitHub publicada na página de estado (7 medições) e mostra o último valor.
- **cofre** mostra instantâneos de três ficheiros: quadrado cheio é dado copiado, quadrado vazio é *hard link*; chega um novo (`guardar`), sai o mais antigo (`limpar`).
- **bancada** mostra a unidade a tentar saltar de `entrada` para `a_venda`, a ser recusada, e depois a avançar estado a estado. É o exemplo do README da bancada.

![pulso](docs/noite/filme-cartao-pulso.png)
![cofre](docs/noite/filme-cartao-cofre.png)
![bancada](docs/noite/filme-cartao-bancada.png)

**Movimento subtil (ponto 3).** Títulos: um reflexo no azulejo e um traço dourado na linha, de 16 em 16 s, desfasados entre si. Faixa: uma onda lenta de azulejos a formar-se, de 18 em 18 s. Ferramentas: a tabela passou a azulejos com a extensão de cada linguagem (vidrado para «Domino» e «Uso», contorno tracejado para «A aprender»), com um reflexo de 18 em 18 s só nos vidrados. As estatísticas não mexem.

![Ferramentas](docs/noite/filme-ferramentas.png)

**Inglês (ponto 4).** `README.en.md` com alternância no topo dos dois ficheiros e variantes `-en` de todos os SVG com texto. Tradução direta, sem acrescentos; continua «English (B1)». Para o curso usei «Informatics Engineering», que é o título da página inglesa da UA (<https://www.ua.pt/en/curso/383>, consultada a 8 de dezembro de 2026).

![README em inglês, tema escuro](docs/noite/pagina-en-desktop-dark.png)

**Estatísticas (ponto 5).** `azulejo/estatisticas.py` clona os três projetos, corre as suites deles e conta os testes que passaram (27 + 35 + 65 = **127**), lê a conclusão do último CI no `main` de cada um (**3 de 3**) e o histórico publicado pelo pulso (**140 de 140** ligações com resposta). Corri-o aqui e o SVG inicial está gerado. O workflow `.github/workflows/estatisticas.yml` corre à segunda-feira, à mão, e quando o gerador muda no `main`. No pull request já correu de ponta a ponta no GitHub (medir e desenhar: sucesso), sem publicar. Sintaxe validada com um analisador de YAML e pela própria execução.

**As tuas hipóteses sobre o GitHub, confirmadas.**

- Documentação: a especificação SVG 2 diz que um SVG em `<img>` não corre scripts, não carrega recursos externos e não tem interação, mas corre animação declarativa; a MDN diz o mesmo dos scripts e dos recursos externos. A documentação do GitHub só diz que `<picture>` é suportado; não fala de animação.
- Teste na página real do ramo (`github.com/yurancarrelo/yurancarrelo/tree/noite/perfil-cinematografico`), com o Chrome sem cabeça: o `<picture>`, os `<source media>` e a alternância de língua sobrevivem ao sanitizador, as 10 imagens carregam e as animações correm.

![Página real do GitHub, 0,9 s depois de carregar](docs/noite/real-normal-light.png)

**Movimento reduzido.** Verificado no Chrome 158 (página real do GitHub, tema escuro, tudo parado no estado final) e no Firefox 153 (este com os ficheiros locais, não na página do GitHub).

![Página real do GitHub com movimento reduzido](docs/noite/real-reduzido-dark.png)

Um pormenor que me enganou durante uns minutos: a emulação de `prefers-reduced-motion` das ferramentas de programador **não chega** aos SVG carregados por `<img>`; só a preferência do sistema chega. O teste em `ferramentas/previsualizar.py` usa por isso a opção `--force-prefers-reduced-motion`.

**Ferramentas de verificação** (ficam no ramo): `ferramentas/filme.py` congela um SVG em instantes exatos nos dois temas; `ferramentas/previsualizar.py` monta a imitação local do perfil a partir do conversor de Markdown do próprio GitHub e fotografa-a em computador e telemóvel.

**Portefólio (ponto 6).** Em `~/montra/repos/portefolio`, repositório git próprio, sem remoto, um commit. Uma placa de azulejos com o teu nome no meio de uma parede que se vidra com o cursor, e os três projetos para experimentar: gráfico do pulso por sítio, `cofre guardar` e `cofre limpar`, e a tabela de transições da bancada com a mensagem real do *trigger*. Testado em claro, escuro, 375 px e sem JavaScript: sem erros na consola, sem pedidos externos, sem deslocamento horizontal. O verificador da skill hallmark dá 0 falhas.

![Portefólio](docs/noite/porto-desktop-claro-topo.png)

## 2. Feito, mas não verificado

- **Safari e a aplicação móvel do GitHub.** Não tenho como os correr aqui. Se o Safari não animar, vê-se o desenho final (inferido, pela regra de construção). Se o Safari não respeitar o movimento reduzido dentro de imagens, anima na mesma.
- **A página de perfil propriamente dita** (`github.com/yurancarrelo`) só mostra o `main`. Testei a página do ramo, que usa o mesmo conversor.
- **O passo que faz commit das estatísticas** nunca correu: só corre fora de pull requests. A primeira execução real é depois do merge.
- **A regra dos 60 dias.** O GitHub desliga workflows agendados em repositórios públicos sem atividade durante 60 dias. A documentação não diz se um commit do próprio workflow conta como atividade.
- **Telemóvel.** Nada fica cortado, mas o texto pequeno dentro dos cartões e das estatísticas fica ilegível a 375 px. Já era assim com os cartões atuais, que ocupam 46 % da largura. A informação está toda no texto ao lado e nos `alt`.
- **O meu inglês não foi revisto por um falante nativo.**
- **Skill hallmark:** a verificação com renderização precisa do `puppeteer-core`, que não está instalado e que não instalei. Fiz as capturas com o Playwright do ambiente virtual. Também não corri as duas revisões «em contexto novo» que a skill pede.

## 3. Falhou ou ficou por fazer

- **O portefólio só existe em português.**
- **Nada mais falhou**, mas encontrei uma coisa que não é minha para corrigir: o README do perfil e o do pulso dizem «atualizada de hora a hora», e a página publicada tem **7 medições em três dias e meio** (de 5 a 8 de dezembro). O agendamento do pulso não está a correr de hora a hora. Não mexi no texto nem no repositório.

## 4. Decisões que tomei por ti

| Decisão | Alternativa rejeitada | Porquê |
|---|---|---|
| Não pus os ficheiros dos tipos de letra no repositório; o workflow instala-os com `apt`. | Copiar o C059 para `azulejo/fontes/`. | O C059 tem licença AGPL; redistribuí-lo é uma decisão tua. |
| Estatísticas: testes a passar, CI e ligações do pulso com resposta. | Número de medições do pulso; seguidores; estrelas. | São só 7 medições hoje. |
| Legenda «Medido a 8 de dezembro de 2026». | «Verificado pelo GitHub Actions». | Esta primeira medição fui eu que a corri, não o Actions. |
| Workflow semanal, com commit no `main`. | Diário; ou só quando os números mudam. | Diário dá 365 commits por ano; só com mudanças, a data envelhece. |
| O workflow também corre em pull requests, sem publicar. | Só depois do merge. | Foi a única forma de o ver funcionar antes de o juntares. |
| Ferramentas como azulejos com a extensão (`.py`, `.sh`), sem logótipos. | Logótipos das linguagens. | Marcas de terceiros e fora do estilo. |
| A lista completa de ferramentas ficou no `alt` da imagem. | Manter também a tabela de texto. | Pediste para a tabela passar a ícones. O texto deixou de ser selecionável. |
| «Domino / Uso / A aprender» traduzidos por «Know well / Use / Learning». | «Proficient in», «Master». | Mais simples e sem inflacionar. |
| Sem partículas; a única luz é o reflexo no vidrado. | Brilhos e partículas. | Era o cliché que querias evitar. |
| Movimento reduzido tratado dentro de cada SVG. | Segundo conjunto de ficheiros estáticos escolhido no `<picture>`. | Duplicava os ficheiros; funciona no Chrome e no Firefox. É a saída se o Safari falhar. |
| A alternância de língua fica acima do banner. | Por baixo do banner. | Pediste-a visível no topo. |
| O pull request está aberto como normal, não como rascunho. | Rascunho. | Pediste um pull request; não o juntei. |
| Portefólio em `~/montra/repos/portefolio`, com tipos de letra do sistema. | Tipos de letra web. | Sem ficheiros de terceiros e sem a questão da licença do C059. Em máquinas sem o C059 o título usa outra serifada. |
| Capturas em `docs/noite/` (2,4 MB). | Não as guardar. | Pediste-as nas notas. Podes apagar a pasta antes de juntar. |

## 5. O que te cabe a ti

1. Abre <https://github.com/yurancarrelo/yurancarrelo/tree/noite/perfil-cinematografico> no teu browser e no telemóvel e vê o banner a correr. Se tiveres acesso a um Safari, é o teste que me faltou.
2. Lê o `README.en.md`.
3. Se quiseres, apaga `docs/noite/` e este ficheiro antes de juntar.
4. Junta o pull request #1.
5. Depois do merge: em *Actions > Estatísticas > Run workflow*, corre-o à mão uma vez e confirma que o passo «Commit if something changed» consegue fazer push. Se falhar por permissões: *Settings > Actions > General > Workflow permissions > Read and write*.
6. Vê porque é que o pulso não está a medir de hora a hora (`pagina.yml`), ou muda o texto.
7. Portefólio: `cd ~/montra/repos/portefolio && python3 -m http.server` e abre <http://localhost:8000>. Para publicar, cria tu o repositório e liga o Pages; não fiz nenhuma das duas coisas.
8. Para voltar a gerar tudo: `.venv/bin/python azulejo/gerar.py` (instruções em `azulejo/README.md`).
