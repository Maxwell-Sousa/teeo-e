from fastapi import APIRouter
from pydantic import BaseModel # Usaremos o Pydantic básico

router = APIRouter()

class StatusResponse(BaseModel):
    """Schema de resposta simples para o status da API."""
    status: str
    project: str


@router.get(
    "/",
    response_model=StatusResponse,
    tags=["Root"],
    summary="Verifica a saúde da API"
)
def read_root():
    """
Endpoint raiz para verificar a saúde e operacionalidade da API.

Retorna uma mensagem simples se a API estiver online.
    """
    return {"status": "operational", "project": "TEEO Backend API"}