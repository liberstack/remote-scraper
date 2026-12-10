# JobScraper

Scraper simples em Python que busca vagas remotas na [RemoteOK](https://remoteok.com), filtra por palavra-chave e salva em JSON, Excel e Markdown.

## Como funciona

```
config.json ──> buscar_vagas() ──> limpar_vagas() ──> salvar_tudo() ──> data/
                 API RemoteOK       filtra e padroniza
```

1. **Busca:** consulta o feed geral da API e depois uma vez para cada palavra-chave (como tag), remove repetidas e ordena da mais recente para a mais antiga.
2. **Filtro:** mantém vagas com pelo menos uma palavra-chave no título ou nas tags e descarta títulos com palavras da lista `excluir`.
3. **Saída:** grava os resultados em `data/`. Se nenhuma vaga vier da API, os arquivos anteriores são mantidos.

## Estrutura

```
.
├── .github/workflows/scrape.yml   # execução diária no GitHub Actions
├── .gitignore
├── config.json                    # filtros e limite
├── main.py                        # o scraper
├── requirements.txt
├── test_jobs.py                   # testes (sem internet)
└── data/                          # gerada ao rodar
    ├── vagas.json
    ├── vagas.xlsx
    └── vagas.md
```

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

## Configuração

Edite o `config.json`:

| Campo | O que faz |
|---|---|
| `palavras_chave` | Termos buscados e usados no filtro |
| `excluir` | Termos que descartam a vaga se aparecerem no título, ex.: `["senior"]` |
| `quantas_vagas` | Máximo de vagas salvas |

A comparação ignora maiúsculas e minúsculas e aceita trechos de palavras (`web` também casa com `webflow`).

## Testes

```bash
pytest test_jobs.py -v
```

Os testes usam o `config.json` real, então mudar `palavras_chave` ou `excluir` pode fazê-los falhar.

## Automação

O workflow `scrape.yml` roda todo dia às 12:00 UTC (09:00 em Brasília) ou manualmente pela aba **Actions**. Ele instala as dependências, roda os testes, executa o scraper e faz commit da pasta `data/`.

Para o commit funcionar:

- a linha `data/` precisa sair do `.gitignore`;
- o workflow precisa de permissão de escrita (`permissions: contents: write`).

## Fonte dos dados

Vagas fornecidas pela [RemoteOK](https://remoteok.com). Ao republicar os dados, cite a fonte e mantenha o link para a vaga original.