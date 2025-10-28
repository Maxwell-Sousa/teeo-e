from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.client import Client, ClientStatus
from app.schemas.client import ClientCreate
from app.schemas.client import ClientUpdate
from app.schemas.client import ClientSetPassword

from app.core import security


def get_client_by_email(db: Session, email: str) -> Client | None:
    """Busca um cliente no banco de dados pelo seu e-mail.

    Args:
        db: A sessão do banco de dados SQLAlchemy.
        email: O e-mail a ser pesquisado.

    Returns:
        O objeto do modelo Client se encontrado, caso contrário None.
    """
    return db.query(Client).filter(Client.email == email).first()


def create_client(db: Session, client: ClientCreate) -> Client:
    """Cria um novo cliente no banco de dados e dispara o processo de verificação de e-mail.

    Verifica a unicidade do e-mail antes de criar um novo cliente com o
    status padrão 'Pendente'.

    Args:
        db: A sessão do banco de dados para a transação.
        client: Um objeto schema ClientCreate com os dados do novo cliente.

    Raises:
        HTTPException: Erro 400 se o e-mail fornecido já estiver em uso.

    Returns:
        O objeto do modelo Client recém-criado.
    """
    db_client = get_client_by_email(db, email=client.email)
    if db_client:
        raise HTTPException(status_code=400, detail="E-mail já cadastrado.")

    new_client = Client(
        email=client.email,
        full_name=client.full_name,
        phone=client.phone,
        address=client.address,
        status=ClientStatus.PENDING,
    )

    db.add(new_client)
    db.commit()
    db.refresh(new_client)

    # Gera o token e "envia" o e-mail de verificação
    token = security.generate_verification_token(client.email)

    # Imprimir o link no terminal
    verification_url = f"http://localhost:8080/verify-email?token={token}"
    print("--- SIMULAÇÃO DE ENVIO DE E-MAIL ---")
    print(f"Para: {client.email}")
    print(f"Assunto: Confirme o seu registro na Plataforma TEEO")
    print(f"Clique no link para ativar a sua conta: {verification_url}")
    print("------------------------------------")

    return new_client


def authenticate_client(db: Session, *, email: str, password: str) -> Client | None:
    """Autentica um cliente pelo e-mail e senha.

    Args:
        db: A sessão do banco de dados.
        email: O e-mail do cliente.
        password: A senha em texto puro.

    Returns:
        O objeto do modelo Client se a autenticação for bem-sucedida,
        caso contrário None.
    """
    client = get_client_by_email(db, email=email)
    if not client:
        return None
    if not client.hashed_password:  # Cliente existe mas nunca definiu a senha
        return None
    if not security.verify_password(password, client.hashed_password):
        return None
    return client


def get_client_by_id(db: Session, client_id: int) -> Client | None:
    """Busca um cliente no banco de dados pelo seu ID."""
    return db.query(Client).filter(Client.id == client_id).first()


def get_clients(db: Session, skip: int = 0, limit: int = 100) -> list[Client]:
    """Retorna uma lista de clientes com paginação."""
    return db.query(Client).offset(skip).limit(limit).all()


def update_client(db: Session, db_client: Client, client_in: ClientUpdate) -> Client:
    """Atualiza os dados de um cliente."""
    update_data = client_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_client, field, value)

    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client


def delete_client(db: Session, client_id: int) -> Client:
    """Deleta um cliente do banco de dados."""
    db_client = db.query(Client).filter(Client.id == client_id).first()
    if not db_client:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")

    db.delete(db_client)
    db.commit()
    return db_client


def activate_client(db: Session, token: str) -> Client:
    """Ativa a conta de um cliente a partir de um token de verificação.

    Args:
        db: A sessão do banco de dados.
        token: O token de verificação de e-mail enviado ao cliente.

    Raises:
        HTTPException: Erro 400 se o token for inválido, expirado ou o
                         usuário já estiver ativo.
        HTTPException: Erro 404 se o usuário do token não for encontrado.

    Returns:
        O objeto do modelo Client com o status atualizado para 'Ativo'.
    """
    email = security.verify_token_and_get_email(
        token, expected_scope="email_verification"
    )
    if not email:
        raise HTTPException(
            status_code=400,
            detail="Token de verificação inválido ou expirando.",
        )

    client = get_client_by_email(db, email=email)
    if not client:
        raise HTTPException(
            status_code=404,
            detail="Cliente não encontrado para este token.",
        )
    if client.status != ClientStatus.PENDING:
        raise HTTPException(status_code=400, detail="Conta já está ativa.")

    client.status = ClientStatus.ACTIVE
    db.add(client)
    db.commit()
    db.refresh(client)
    return client


def set_initial_password(db: Session, password_data: ClientSetPassword) -> Client:
    """
    Define a senha inicial para um cliente usando um token válido.

    Args:
        db: A sessão do banco de dados.
        password_data: Objeto contendo o token e a nova senha.

    Raises:
        HTTPException: Se o token for inválido, o cliente não for encontrado,
                     ou se o cliente já tiver uma senha definida.

    Returns:
        O objeto do modelo Client com a senha atualizada.
    """
    email = security.verify_token_and_get_email(
        password_data.token, expected_scope="set_password"
    )  # Reutilizamos a função de verificação
    if not email:
        raise HTTPException(
            status_code=400,
            detail="Token para definição de senha inválido ou expirado.",
        )

    client = get_client_by_email(db, email=email)
    if not client:
        raise HTTPException(
            status_code=404,
            detail="Cliente não encontrado para este token.",
        )
    if client.hashed_password:
        raise HTTPException(
            status_code=400, detail="Este cliente já possui uma senha definida."
        )

    hashed_password = security.hash_password(password_data.new_password)
    client.hashed_password = hashed_password
    db.add(client)
    db.commit()
    db.refresh(client)
    return client


def request_password_reset(db: Session, *, email: str) -> str:
    """
    Inicia o fluxo de reset de senha para um cliente.
    Gera um código de 6 caracteres e simula o envio de e-mail.
    Apenas funciona para clientes.
    """
    from app.services import password_reset_service
    from app.services import administrator_service
    
    print(f"\n{'='*60}")
    print(f"🔐 REQUEST PASSWORD RESET - Email: {email}")
    print(f"{'='*60}")
    
    client = get_client_by_email(db, email=email)
    admin = administrator_service.get_admin_by_email(db, email)

    # Se for admin, não gerar código (admins não usam forgot password)
    if admin:
        print(f"⚠️  Este email pertence a um administrador")
        print(f"⚠️  Admins não podem usar forgot password")
        print(f"{'='*60}\n")
        return None
    
    # Se não é cliente
    if not client:
        print(f"⚠️  Cliente não encontrado para o email: {email}")
        print(f"{'='*60}\n")
        return None
    
    # Gerar código de 6 caracteres
    code = password_reset_service.create_password_reset_code(db, email)
    
    print(f"✅ Cliente encontrado!")
    print(f"")
    print(f"📧 Para: {email}")
    print(f"🔑 Código gerado (copie este código de 6 dígitos):")
    print(f"")
    print(f"   ╔════════════╗")
    print(f"   ║   {code}   ║")
    print(f"   ╚════════════╝")
    print(f"")
    print(f"⏰ Validade: 3 minutos")
    print(f"")
    print(f"{'='*60}\n")
    
    return code


def reset_password(db: Session, *, token: str, new_password: str) -> Client:
    """Redefine a senha d eum cliente usando um token de password-reset.

    Args:
        db: A sessão do banco de dados.
        token: O token especial para redefinir a senha.
        new_password: A nova senha em texto puro.

    Returns:
        O objeto do modelo Client com a senha atualizada.
    """
    email = security.verify_token_and_get_email(
        token,
        expected_scope="password_reset",  # Usando o scope correto
    )
    if not email:
        raise HTTPException(
            status_code=400,
            detail="Token de redefinição de senha inválido ou expirado.",
        )

    client = get_client_by_email(db, email=email)
    if not client:
        # Isso não deveria acontecer se o token for válido, mas é uma boa checagem.
        raise HTTPException(
            status_code=404, detail="Cliente não encontrado para este token."
        )

    hashed_password = security.hash_password(new_password)
    client.hashed_password = hashed_password
    db.add(client)
    db.commit()
    db.refresh(client)
    return client
