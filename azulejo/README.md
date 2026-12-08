# azulejo

O gerador dos SVG do perfil. Tudo o que está em `assets/` sai daqui; nenhum ficheiro é editado à mão.

| Ficheiro | O que faz |
|---|---|
| `azulejo.py` | As peças: azulejos, texto convertido em traçados, temas claro e escuro. |
| `gerar.py` | Desenha todos os ficheiros de `assets/`, em português e inglês, com o movimento em CSS. |
| `estatisticas.py` | Mede os números (testes, CI, pulso) e escreve `dados/dados.json`. |
| `dados/dados.json` | Os números da última medição. O `gerar.py` lê-os daqui. |

## Correr

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python azulejo/gerar.py            # volta a desenhar assets/
.venv/bin/python azulejo/estatisticas.py     # mede de novo (precisa de rede, git, bash e rsync)
```

## Tipos de letra

O texto é convertido em traçados, por isso quem vê o perfil não precisa dos tipos de letra; só o gerador precisa. São o C059 (URW) e o DejaVu Sans Mono, procurados pelo nome do ficheiro: primeiro na pasta indicada por `AZULEJO_FONTES`, depois em `azulejo/fontes/`, nas pastas do sistema e, por fim, pelo `fc-match`.

Em Debian e Ubuntu: `sudo apt install fonts-urw-base35 fonts-dejavu-core`.

## Ver antes de publicar

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python ferramentas/filme.py banner 0 1 1.6 2.4 3.2 4.5    # um ficheiro, parado em instantes exatos
.venv/bin/python ferramentas/previsualizar.py                       # a página inteira, como no GitHub
```

As capturas ficam em `capturas/`, que não vai para o repositório.

## Regras do movimento

O GitHub mostra estes SVG como imagens: sem JavaScript, sem recursos externos, sem hover. Por isso:

1. O desenho sem animação é o desenho acabado. O que só existe durante a animação tem `opacity="0"` como atributo.
2. `prefers-reduced-motion` desliga todas as animações.
3. Só o banner corre uma vez. O resto são ciclos lentos, porque uma imagem começa a animar quando carrega e não quando se chega a ela.
