<div align="center">

<img src="https://raw.githubusercontent.com/davi-furtado/pyletree/main/docs/assets/logo.svg" width="128" height="128" alt="" />

# PyleTree

_Ferramenta de linha de comando simples e rápida para gerar árvores de diretórios._

<img src="https://raw.githubusercontent.com/davi-furtado/pyletree/main/.github/icons/python.svg" width="48" height="48" alt="Python" title="Python" />

[![PyPI](https://img.shields.io/pypi/v/pyletree?style=for-the-badge&logo=pypi&logoColor=white&color=orange)](https://pypi.org/project/pyletree/)
[![Licença MIT](https://raw.githubusercontent.com/davi-furtado/pyletree/main/.github/icons/licenca-mit.svg)](https://github.com/davi-furtado/pyletree/blob/main/LICENSE)

[🇺🇸 English](https://github.com/davi-furtado/pyletree/blob/main/README.md) | 🇧🇷 Português

[Ver a documentação](https://davi-furtado.github.io/pyletree/) (em inglês)

</div>

## Sobre

O PyleTree mostra a estrutura de uma pasta em forma de árvore, no terminal ou no seu próprio código Python. É um fork do RP Tree, de Leodanis Pozo Ramos. O programa e a documentação são em inglês.

![PyleTree no terminal, mostrando um projeto com o tamanho dos arquivos e das pastas](https://raw.githubusercontent.com/davi-furtado/pyletree/main/docs/assets/capa.svg)

## Funcionalidades

- Saída limpa e fácil de ler
- Suporte a `.gitignore` (ele não ignora a pasta `.git` nem o próprio arquivo `.gitignore`; para isso, inclua-os nos padrões a ignorar)
- Padrões personalizados para ignorar
- Filtros para incluir só o que interessa
- Limite de profundidade
- Ordenação alfabética, por pastas ou arquivos primeiro e por tamanho, com ordem inversa
- Tamanho de arquivos e pastas
- Árvore com caminhos completos
- Modo só texto, com recuo configurável
- Saída em dicionário (JSON)
- Modo compacto opcional (`--no-pipes`)
- API Python completa, com a classe `FileTree`

## Instalação

Precisa do Python 3.10 ou mais novo.

### Pelo PyPI

```bash
pip install pyletree
```

### Local

```bash
git clone https://github.com/davi-furtado/pyletree.git
cd pyletree
pip install -e .
```

### Com Docker

Em vez dos passos acima, com o [Docker](https://docs.docker.com/get-started/get-docker/) instalado, rode na pasta do projeto:

```bash
docker build -t pyletree .
docker run --rm -v "${PWD}:/data:ro" pyletree
```

O segundo comando mostra a pasta atual, que aparece com o nome `data/`. As opções vão no fim, por exemplo `pyletree -dl 2`.

## Como usar

```bash
pyletree [PASTA]
```

Sem uma pasta, ele usa a atual. Para ver a ajuda:

```bash
pyletree -h
```

## Opções

| Opção | O que faz |
| --- | --- |
| `-h`, `--help` | Mostra a ajuda |
| `-v`, `--version` | Mostra a versão |
| `-do`, `--dir-only` | Só pastas |
| `-fo`, `--files-only` | Só arquivos |
| `-d`, `--dirs-first` | Pastas antes dos arquivos |
| `-f`, `--files-first` | Arquivos antes das pastas |
| `-r`, `--reverse` | Ordem alfabética inversa |
| `-fs`, `--file-size` | Tamanho dos arquivos |
| `-ds`, `--dir-size` | Tamanho total das pastas |
| `-b`, `--big-first` | Maiores primeiro |
| `-s`, `--small-first` | Menores primeiro |
| `-n`, `--no-pipes` | Sem barras verticais entre os ramos |
| `-p`, `--path-tree` | Caminhos completos |
| `-bs`, `--backslash` | Caminhos com barra invertida, como no Windows |
| `-t [N]`, `--text-only [N]` | Só texto, com recuo de `N` espaços (padrão: 2) |
| `-git [PASTA ...]`, `--git [PASTA ...]` | Ignora a pasta `.git` e segue as regras do repositório |
| `-g [CAMINHO ...]`, `--gitignore [CAMINHO ...]` | Segue as regras do `.gitignore` |
| `-i PADRAO ...`, `--ignore PADRAO ...` | Ignora o que combina com os padrões |
| `-fi PADRAO ...`, `--filter PADRAO ...` | Inclui só o que combina com os padrões |
| `-dl N`, `--depth-level N` | Limita a profundidade |
| `-dt [N]`, `--dict-tree [N]` | Saída em JSON, com recuo de `N` espaços (padrão: 2) |

`-b` e `-s` não podem ser usadas com `-d` ou `-f`, nem `-t` com `-n`.

## Exemplos

Pastas primeiro, com tamanhos, até o terceiro nível e sem `__pycache__`:

```bash
pyletree src/ -d -fs -dl 3 -i __pycache__
```

Seguindo o `.gitignore`:

```bash
pyletree . -g
```

Resultado de `pyletree` sem opções:

```text
project/
│
├── src/
│   ├── main.py
│   └── utils.py
│
├── tests/
│   └── test_main.py
│
└── README.md
```

## API Python

```python
from pyletree import FileTree

tree = FileTree(root_dir='src/', dir_only=True, ignore=['__pycache__'])
print(tree)
```

Os parâmetros e métodos estão no [README em inglês](https://github.com/davi-furtado/pyletree/blob/main/README.md#python-api).

## Desenvolvimento

```bash
git clone https://github.com/davi-furtado/pyletree.git
cd pyletree
uv sync --all-groups
uv run pytest
uv run ruff check .
```

A documentação do site é publicada pelo GitHub Actions a cada push na `main`.

### Estrutura

Gerada com o [PyleTree](https://github.com/davi-furtado/pyletree) (`pyletree -git -d -n -i ".github/icons/*"`); os comentários foram acrescentados à mão:

```text
pyletree/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.yml
│   │   └── feature_request.yml
│   ├── icons/           # imagens deste README e os links delas
│   ├── workflows/
│   │   ├── catch_version.py
│   │   ├── ci.yml       # confere o código a cada push e pull request
│   │   ├── docs.yml     # publicação da documentação
│   │   └── release.yml
│   └── PULL_REQUEST_TEMPLATE.md
├── docs/                # site da documentação
│   ├── assets/
│   │   ├── capa.svg
│   │   ├── capa.webp
│   │   └── logo.svg     # logo do PyleTree
│   ├── stylesheets/     # cores da documentação
│   ├── api.md
│   ├── index.md
│   └── usage.md
├── src/
│   └── pyletree/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py       # opções da linha de comando
│       ├── py.typed
│       └── pyletree.py  # geração da árvore e API Python
├── tests/               # testes automáticos
│   └── test_pyletree.py
├── .dockerignore
├── .editorconfig
├── .gitignore
├── .python-version
├── AGENTS.md
├── CHANGELOG.md
├── Dockerfile           # imagem Docker
├── LICENSE
├── pt.md
├── pyproject.toml
├── README.md            # este README em inglês
├── uv.lock
└── zensical.toml        # configuração do site da documentação
```

## Histórico de versões

- **2.8.1** (08/12/2026): o programa não falha mais no Windows quando a saída é redirecionada.
- **2.8.0** (08/12/2026): Python 3.10 como versão mínima, negações (`!padrao`) ao ignorar, `.gitignore` em subpastas e correções.
- **2.7.0** (15/12/2025): caminhos no estilo do Windows, com `-bs`.

Todas as versões estão no [CHANGELOG](https://github.com/davi-furtado/pyletree/blob/main/CHANGELOG.md) (em inglês).

## Como contribuir

Encontrou um erro ou tem uma ideia? Abra uma [issue](https://github.com/davi-furtado/pyletree/issues). Para enviar uma mudança:

1. Faça um [fork](https://github.com/davi-furtado/pyletree/fork) do repositório.
2. Crie um branch: `git checkout -b minha-mudanca`.
3. Faça o commit: `git commit -m "Descreva a mudança"`.
4. Envie o branch: `git push origin minha-mudanca`.
5. Abra um pull request.

Antes de enviar, rode os testes e atualize o README, a documentação e o CHANGELOG. As convenções do código estão no [README em inglês](https://github.com/davi-furtado/pyletree/blob/main/README.md#contributing).

## Autores

- [Davi Reis Furtado](https://github.com/davi-furtado)
- Leodanis Pozo Ramos: autor do RP Tree original

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](https://github.com/davi-furtado/pyletree/blob/main/LICENSE).
