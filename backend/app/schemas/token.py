from pydantic import BaseModel

class Token(BaseModel):
    access_token: str
    token_type: str
    first_access: bool | None = None  # Indica se o usuário precisa trocar a senha
    user_type: str | None = None  # 'admin' ou 'client'