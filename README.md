# API - Loja Virtual de Roupas

Backend completo para uma loja virtual de roupas, desenvolvido em **Python** com **FastAPI**, seguindo boas práticas de organização em camadas, autenticação via **JWT** e persistência em banco de dados relacional **SQLite**.

## ✨ Funcionalidades

- Cadastro de clientes
- Login de clientes com autenticação via **Token JWT**
- Cadastro e gerenciamento de **Produtos**
- Cadastro e gerenciamento de **Roupas** (variações de tamanho/cor/estoque)
- Relacionamento **1:N entre Produto e Roupa** (um produto possui várias roupas/variações)
- CRUD completo (Create, Read, Update, Delete) para todas as entidades
- Validação de dados com **Pydantic**
- Rotas protegidas: apenas clientes autenticados podem criar, editar ou excluir registros

## 🗂️ Estrutura do projeto

```
loja-virtual-api/
├── app/
│   ├── main.py          # ponto de entrada da aplicação (FastAPI app)
│   ├── database.py       # configuração da conexão com o SQLite
│   ├── models.py         # modelos das tabelas (SQLAlchemy ORM)
│   ├── schemas.py         # schemas Pydantic (validação de entrada/saída)
│   ├── auth.py            # autenticação JWT e hash de senha
│   └── routers/
│       ├── clientes.py    # rotas de cliente (cadastro, login, CRUD)
│       ├── produtos.py    # rotas de produtos (CRUD)
│       └── roupas.py      # rotas de roupas (CRUD)
├── requirements.txt
└── README.md
```

## 🧱 Modelo de dados

- **Cliente**: id, nome, email, senha (hash), criado_em
- **Produto**: id, nome, descricao, categoria, preco_base, criado_em
- **Roupa**: id, tamanho, cor, material, estoque, preco_final, produto_id (FK)

Um **Produto** representa o item geral da loja (ex.: "Camiseta Estampada"), e cada **Roupa** é uma variação específica desse produto (tamanho, cor, estoque e preço final), relacionada por `produto_id`.

## ▶️ Como executar localmente

1. Clone o repositório e entre na pasta:
   ```bash
   git clone <url-do-repositorio>
   cd loja-virtual-api
   ```

2. Crie um ambiente virtual (recomendado):
   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux/Mac
   venv\Scripts\activate      # Windows
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Execute a aplicação:
   ```bash
   uvicorn app.main:app --reload
   ```

5. Acesse a documentação interativa (Swagger UI):
   ```
   http://127.0.0.1:8000/docs
   ```

O banco de dados SQLite (`loja.db`) é criado automaticamente na primeira execução.

## 🔑 Autenticação

1. Cadastre um cliente em `POST /clientes/`.
2. Faça login em `POST /clientes/login` enviando `email` e `senha`. A resposta retorna um `access_token` (JWT).
3. Para acessar rotas protegidas, envie o token no header:
   ```
   Authorization: Bearer <seu_token_aqui>
   ```
   No Swagger UI, use o botão **Authorize** e cole o token.

## 📌 Principais endpoints

| Método | Rota | Descrição | Protegida |
|---|---|---|---|
| POST | `/clientes/` | Cadastrar cliente | Não |
| POST | `/clientes/login` | Login (retorna JWT) | Não |
| GET | `/clientes/me` | Dados do cliente logado | Sim |
| GET | `/clientes/` | Listar clientes | Sim |
| GET | `/clientes/{id}` | Obter cliente | Sim |
| PUT | `/clientes/{id}` | Atualizar cliente | Sim |
| DELETE | `/clientes/{id}` | Excluir cliente | Sim |
| POST | `/produtos/` | Criar produto | Sim |
| GET | `/produtos/` | Listar produtos (filtro `?categoria=`) | Não |
| GET | `/produtos/{id}` | Obter produto + roupas relacionadas | Não |
| PUT | `/produtos/{id}` | Atualizar produto | Sim |
| DELETE | `/produtos/{id}` | Excluir produto (e roupas relacionadas) | Sim |
| POST | `/roupas/` | Criar roupa (vinculada a um `produto_id`) | Sim |
| GET | `/roupas/` | Listar roupas (filtro `?produto_id=`) | Não |
| GET | `/roupas/{id}` | Obter roupa | Não |
| PUT | `/roupas/{id}` | Atualizar roupa | Sim |
| DELETE | `/roupas/{id}` | Excluir roupa | Sim |

## 🛠️ Tecnologias utilizadas

- [FastAPI](https://fastapi.tiangolo.com/) — framework web
- [SQLAlchemy](https://www.sqlalchemy.org/) — ORM
- [SQLite](https://www.sqlite.org/) — banco de dados relacional
- [Pydantic](https://docs.pydantic.dev/) — validação de dados
- [python-jose](https://github.com/mpdavis/python-jose) — geração/validação de JWT
- [bcrypt](https://github.com/pyca/bcrypt) — hash de senha
- [Uvicorn](https://www.uvicorn.org/) — servidor ASGI

## 👤 Autor

Atividade desenvolvida para a disciplina de Desenvolvimento de APIs com Python/FastAPI.
