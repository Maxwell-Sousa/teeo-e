# 🔧 TEEO Backend API

Sistema de Monitoramento Inteligente (SMI) desenvolvido em **FastAPI** para gestão de clientes, parques eólicos, turbinas e alertas.

---

## 📋 Índice

- [Pré-requisitos](#-pré-requisitos)
- [Instalação](#-instalação)
- [Configuração](#-configuração)
- [Executar o Projeto](#-executar-o-projeto)
- [Criar Usuários](#-criar-usuários)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Endpoints da API](#-endpoints-da-api)
- [Documentação](#-documentação)

---

## 🎯 Pré-requisitos

Antes de começar, certifique-se de ter instalado:

- **Python 3.11+**
- **Poetry** ([Como instalar](https://python-poetry.org/docs/#installation))
- **PostgreSQL** (recomendado) 

### Instalar Poetry

```bash
# Linux/Mac
curl -sSL https://install.python-poetry.org | python3 -

# Windows (PowerShell)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
```

---

## 📦 Instalação

### 1. Clonar o Repositório

```bash
git clone https://github.com/nuven-teeo/teeo-sw.git
cd teeo-sw/backend
```

### 2. Instalar Dependências

```bash
poetry install
```

Isso criará um ambiente virtual e instalará todas as dependências necessárias.

---

## ⚙️ Configuração

### 1. Criar Arquivo de Variáveis de Ambiente

Copie o arquivo de exemplo e personalize:

```bash
cp .env.example .env
```

### 2. Gerar Chave Secreta JWT

Para assinar os tokens JWT, você precisa de uma chave secreta. Gere uma usando:

```bash
openssl rand -hex 32
```

Cole o resultado no arquivo `.env` na variável `SECRET_KEY`.

### 3. Configurar Banco de Dados

#### Opção A: SQLite (Padrão - Simples)

Já está configurado por padrão. Nenhuma configuração adicional necessária.

#### Opção B: PostgreSQL (Recomendado para Produção)

Edite o arquivo `.env` e ajuste as variáveis:

```env
DATABASE_URL=postgresql://usuario:senha@localhost:5432/teeo_db
```

Instale o PostgreSQL e crie o banco:

```bash
createdb teeo_db
```

---

## 🚀 Executar o Projeto

### 1. Criar o Banco de Dados

```bash
poetry run alembic upgrade head
```

Isso criará o arquivo `teeo.db` (SQLite) ou conectará ao PostgreSQL e criará todas as tabelas.

### 2. Executar o Servidor

```bash
poetry run uvicorn app.main:app --reload
```

A API estará disponível em:
- **URL Local:** http://127.0.0.1:8000
- **Documentação Swagger:** http://127.0.0.1:8000/docs
- **Documentação ReDoc:** http://127.0.0.1:8000/redoc

---

## 👥 Criar Usuários

### Criar o Primeiro Administrador

O primeiro admin é criado automaticamente através de variáveis de ambiente.

1. **Configure no `.env`:**

```env
FIRST_ADMIN_EMAIL=admin@teeo.com
FIRST_ADMIN_PASSWORD=Admin@TEEO123
```

2. **Execute o script:**

```bash
poetry run python scripts/create_first_admin.py
```

O administrador será criado com:
- Email: `admin@teeo.com`
- Senha: `Admin@TEEO123`
- Nome: "Administrador TEEO"

### Criar um Cliente de Teste

Use o script de setup para criar um cliente de teste:

```bash
poetry run python scripts/setup_test_client.py
```

Isso criará um cliente com:
- Email: `cliente@gmail.com`
- Senha: `cliente@TEEO123`
- Nome: "Cliente de Teste"
- Status: Ativo

### Criar Cliente via API (como Admin)

Após fazer login como admin, você pode criar clientes via API:

```bash
POST http://localhost:8000/api/v1/clients
Authorization: Bearer <seu_token_jwt>
Content-Type: application/json

{
  "email": "cliente@example.com",
  "full_name": "Nome do Cliente",
  "phone": "(11) 98765-4321",
  "address": "Endereço Completo"
}
```

---

## 📁 Estrutura do Projeto

```
backend/
├── alembic/              # Migrações do banco de dados
│   ├── versions/         # Versões das migrações
│   └── env.py           # Configuração do Alembic
├── app/
│   ├── api/              # Endpoints da API
│   │   └── endpoints/    # Arquivos de rotas
│   │       ├── auth.py              # Autenticação
│   │       ├── administrators.py    # Gestão de admins
│   │       ├── clients.py            # Gestão de clientes
│   │       ├── parks.py              # Gestão de parques
│   │       ├── turbines.py           # Gestão de turbinas
│   │       └── alerts.py              # Alertas
│   ├── core/             # Configurações centrais
│   │   ├── config.py     # Variáveis de ambiente
│   │   └── security.py   # JWT, hash de senhas
│   ├── db/               # Banco de dados
│   │   ├── base.py       # Base do SQLAlchemy
│   │   └── session.py    # Sessão do banco
│   ├── models/           # Modelos SQLAlchemy
│   │   ├── administrator.py
│   │   ├── client.py
│   │   ├── park.py
│   │   ├── turbine.py
│   │   └── alert.py
│   ├── schemas/          # Schemas Pydantic
│   │   ├── administrator.py
│   │   ├── client.py
│   │   ├── park.py
│   │   ├── turbine.py
│   │   └── alert.py
│   ├── services/         # Lógica de negócio
│   │   ├── administrator_service.py
│   │   ├── client_service.py
│   │   ├── park_service.py
│   │   ├── turbine_service.py
│   │   └── alert_service.py
│   └── main.py           # Aplicação FastAPI
├── scripts/              # Scripts auxiliares
│   ├── create_first_admin.py
│   └── setup_test_client.py
├── alembic.ini           # Config do Alembic
├── pyproject.toml        # Dependências Poetry
└── README.md             # Este arquivo
```

---

## 🔌 Endpoints da API

### Autenticação (`/api/v1/auth`)

- **`POST /token`** - Login unificado (admin ou cliente)
  - Body: `username`, `password`, `grant_type=password`
  - Retorna: `access_token`, `token_type`, `user_type`, `first_access`

- **`POST /token/admin`** - Login específico para admin
- **`POST /token/client`** - Login específico para cliente

### Administradores (`/api/v1/admins`)

- **`POST /`** - Criar admin (protegido)
- **`GET /`** - Listar admins (protegido)
- **`GET /{id}`** - Buscar admin por ID (protegido)
- **`PUT /{id}`** - Atualizar admin (protegido)
- **`DELETE /{id}`** - Deletar admin (protegido)
- **`PUT /change-password`** - Alterar senha (protegido)

### Clientes (`/api/v1/clients`)

#### Públicos (sem autenticação)
- **`POST /forgot-password/`** - Solicitar reset de senha
- **`POST /verify-reset-code/`** - Verificar código de reset
- **`POST /reset-password-with-code/`** - Redefinir senha com código
- **`GET /verify-email`** - Verificar email
- **`POST /set-password/`** - Definir senha inicial

#### Protegidos (requer autenticação)
- **`POST /`** - Criar cliente (admin)
- **`GET /`** - Listar clientes (admin)
- **`GET /{id}`** - Buscar cliente por ID (admin)
- **`PUT /{id}`** - Atualizar cliente (admin)
- **`DELETE /{id}`** - Deletar cliente (admin)
- **`GET /me`** - Buscar dados do cliente logado
- **`PUT /change-password`** - Alterar senha do cliente

### Parques Eólicos (`/api/v1/parks`)

- **`GET /`** - Listar parques do cliente
- **`GET /{park_id}`** - Buscar parque por ID
- **`POST /`** - Criar parque (admin)
- **`PUT /{park_id}`** - Atualizar parque (admin)
- **`DELETE /{park_id}`** - Deletar parque (admin)

### Turbinas (`/api/v1/turbines`)

- **`GET /`** - Listar turbinas
- **`GET /{turbine_id}`** - Buscar turbina por ID
- **`POST /`** - Criar turbina (admin)
- **`PUT /{turbine_id}`** - Atualizar turbina (admin)
- **`DELETE /{turbine_id}`** - Deletar turbina (admin)
- **`GET /{turbine_id}/forecast`** - Previsão de geração

### Alertas (`/api/v1/alerts`)

- **`GET /`** - Listar alertas do cliente
- **`POST /{turbine_id}`** - Criar alerta para turbina
- **`GET /count`** - Contar alertas não lidos

---

## 🔐 Requisitos de Senha

### Para Administradores e Clientes

- Mínimo de **8 caracteres**
- Pelo menos **1 letra** (maiúscula ou minúscula)
- Pelo menos **1 número** (0-9)
- Pelo menos **1 caractere especial** (!@#$%^&*()_+-=[]{};':"\\|,.<>/?)

**Exemplo de senha válida:** `Senha@123`

---

## 🔒 Autenticação

A API usa **JWT (JSON Web Tokens)** para autenticação.

### Como autenticar:

1. Faça login para obter o token:
```bash
POST http://localhost:8000/api/v1/auth/token
Content-Type: application/x-www-form-urlencoded

username=admin@example.com&password=Admin@123456&grant_type=password
```

2. Use o token nas requisições protegidas:
```bash
GET http://localhost:8000/api/v1/admins
Authorization: Bearer <seu_token_jwt>
```

---

## 🧪 Testar a API

### Swagger UI

Acesse http://localhost:8000/docs para uma interface interativa onde você pode:

- Ver todos os endpoints
- Testar requisições diretamente
- Ver exemplos de requests/responses
- Autenticar e usar token nas requisições protegidas

### Exemplo com cURL

```bash
# Login
curl -X POST http://localhost:8000/api/v1/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=Admin@123456&grant_type=password"

# Usar token para listar admins
curl -X GET http://localhost:8000/api/v1/admins \
  -H "Authorization: Bearer <seu_token>"
```

---

## 🔧 Desenvolvimento

### Criar Nova Migração

```bash
poetry run alembic revision --autogenerate -m "descrição da mudança"
```

### Aplicar Migrações

```bash
poetry run alembic upgrade head
```

### Reverter Migrações

```bash
poetry run alembic downgrade -1
```

### Adicionar Nova Dependência

```bash
poetry add nome-do-pacote
```

### Executar Testes

```bash
poetry run pytest
```

---

## 📊 Banco de Dados

### Modelos Principais

1. **Administrator** - Administradores do sistema
2. **Client** - Clientes que usam o sistema
3. **Park** - Parques eólicos
4. **Turbine** - Turbinas individuais
5. **Alert** - Alertas de manutenção/erro
6. **ClientPasswordReset** - Códigos de reset de senha

### Resetar Banco de Dados (Desenvolvimento)

```bash
# Delete o banco
rm teeo.db

# Recrie o banco
poetry run alembic upgrade head

# Recrie os usuários
poetry run python scripts/create_first_admin.py
poetry run python scripts/setup_test_client.py
```

---

## 🐛 Troubleshooting

### Erro: "ModuleNotFoundError: No module named 'app'"

Execute a partir da pasta `backend/`:
```bash
cd backend
poetry run uvicorn app.main:app --reload
```

### Erro: "Port 8000 already in use"

Use outra porta:
```bash
poetry run uvicorn app.main:app --reload --port 8001
```

### Erro: "Database connection failed"

Verifique:
1. PostgreSQL está rodando
2. Variáveis `.env` estão corretas
3. Banco de dados existe

### Erro: "Invalid token"

1. Faça login novamente para obter novo token
2. Verifique se o token não expirou
3. Use o token correto (Bearer)

---

## 📝 Notas Importantes

- **CORS:** Configurado para aceitar requisições de `http://localhost:5173` (Vite)
- **Timezone:** Todos os timestamps usam UTC
- **Senhas:** São hasheadas usando SHA-256 + bcrypt
- **Primeiro Acesso:** Clientes e admins novos precisam definir senha no primeiro login

---

## 🤝 Contribuindo

1. Faça fork do repositório
2. Crie uma branch para sua feature (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

---

## 📄 Licença

Este projeto é proprietário da TEEO.

---

## 👨‍💻 Desenvolvedor

Desenvolvido por **Lab NUVEN ☁️**
