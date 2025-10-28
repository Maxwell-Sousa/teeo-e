from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


from app.api.endpoints import (
    auth,
    clients,
    parks,
    turbines,
    alerts,
    debug,
    administrators,
    root,
)

description = """
A API do **Sistema de Monitoramento Inteligente (SMI)** para a TEEO.

Gerencia:
* **Autenticação**: Tokens para Administradores e Clientes.
* **Gestão de Entidades**: Clientes, Parques Eólicos e Turbinas.
* **Monitoramento**: Alertas e dados de telemetria.
"""

app = FastAPI(
    title="TEEO Backend API",
    description=description,
    version="0.1.0",
    contact={
        "name": "Lab NUVEN ☁️",
        "url": "https://labnuven.com.br/",  # URL Fictícia
    },
)

# Configuração do CORS (Middleware)
origins = [
    "http://localhost:5173",  # Frontend React (Vite)
    "http://localhost:8080",  # Frontend Vue.js
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Rota de Health Check na Raiz ---
@app.get("/", tags=["Health"])
def read_root():
    return {"status": "operational", "project": "TEEO Backend API"}

# --- Inclusão dos Roteadores ---

# Rota raiz (Verificação de saúde)
app.include_router(root.router, prefix="/api/v1", tags=["Root"])

# Autenticação
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])

# Administradores (Novo)
app.include_router(administrators.router, prefix="/api/v1/admins", tags=["Administrators"])

# Clientes (Público e Privado)
app.include_router(clients.public_router, prefix="/api/v1/clients", tags=["Clients (Public)"])
app.include_router(clients.router, prefix="/api/v1/clients", tags=["Clients (Private)"])

# Entidades Principais
app.include_router(parks.router, prefix="/api/v1/parks", tags=["Parks"])
app.include_router(turbines.router, prefix="/api/v1/turbines", tags=["Turbines"])
app.include_router(alerts.router, prefix="/api/v1/alerts", tags=["Alerts"])

# Debug
app.include_router(debug.router, prefix="/api/v1/debug", tags=["Debug"])
