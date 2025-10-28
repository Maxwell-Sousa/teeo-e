from pydantic import BaseModel, EmailStr

class AdminBase(BaseModel):
    email: EmailStr
    full_name: str | None = None

class AdminCreate(AdminBase):
    password: str

class AdminRead(AdminBase):
    id: int
    is_active: bool
    first_access: bool

    class Config:
        from_attributes = True