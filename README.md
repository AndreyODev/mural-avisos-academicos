# Mural de Avisos Acadêmicos

Aplicação de mural de avisos do "Laboratório de Programação Full Stack": uma API em FastAPI e um front-end estático em HTML/CSS/JavaScript. Permite publicar avisos (com prioridade normal ou importante) e listá-los.

## Estrutura

```text
.
├── backend/
│   ├── main.py            # Aplicação FastAPI e rotas
│   ├── models.py          # Modelos Pydantic (AvisoEntrada, AvisoSaida)
│   ├── requirements.txt
│   └── test_api.py        # Testes (unittest, via ASGI)
└── frontend/
    ├── index.html
    ├── app.js             # Consome a API (URL_API)
    ├── styles.css
    └── README.md          # Nota sobre o front-end fornecido
```

## API

Base: `http://127.0.0.1:8000`

| Método | Rota | Descrição | Resposta |
|---|---|---|---|
| `GET` | `/api/avisos` | Lista os avisos publicados | `200` |
| `POST` | `/api/avisos` | Publica um aviso | `201` |

Corpo do `POST`:

| Campo | Regra |
|---|---|
| `titulo` | texto, 4 a 60 caracteres |
| `mensagem` | texto, 10 a 300 caracteres |
| `autor` | texto, 3 a 50 caracteres |
| `prioridade` | `"normal"` ou `"importante"` |

A resposta inclui, além desses campos, `id` (sequencial) e `publicado_em` (data e hora).

Os avisos ficam em uma lista em memória: são perdidos quando o servidor é reiniciado. O CORS aceita as origens `http://127.0.0.1:5500` e `http://localhost:5500`. A documentação interativa gerada pelo FastAPI fica em `/docs`.

## Como executar

Requer Python. Na raiz do repositório:

```bash
python -m venv .venv
source .venv/bin/activate      # no Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

Em outro terminal, sirva o front-end na porta 5500 (a mesma liberada no CORS):

```bash
cd frontend
python -m http.server 5500
```

Acesse `http://localhost:5500`. A página indica se a API está online.

## Testes

`backend/test_api.py` usa `unittest` e importa `backend.main`, portanto deve ser executado a partir da raiz:

```bash
python -m unittest backend.test_api
```

## Tecnologias

- Python, [FastAPI](https://fastapi.tiangolo.com/), Pydantic 2 e Uvicorn
- HTML, CSS e JavaScript puros no front-end (sem build)
