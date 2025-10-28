import sys
import os
import logging

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.db.session import SessionLocal
from app.core.config import settings
from app.services import administrator_service
from app.schemas.administrator import AdminCreate
from pydantic import ValidationError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_first_admin():
    """
    Executa o script para criar o primeiro admin com base nas variáveis de ambiente (FIRST_ADMIN_EMAIL, FIRST_ADMIN_PASSWORD).
    """
    logger.info("Iniciando o script de criação do primeiro admin...")
    db = SessionLocal()

    try:
        # 1. Verificar se o admin já existe
        admin = administrator_service.get_admin_by_email(db, email=settings.FIRST_ADMIN_EMAIL)

        if admin:
            logger.info(f"O administrador '{settings.FIRST_ADMIN_EMAIL}' já existe.")
            return

        # 2. Validar a senha (usando o nosso validador do Pydantic)
        try:
            admin_in = AdminCreate(
                email=settings.FIRST_ADMIN_EMAIL,
                password=settings.FIRST_ADMIN_PASSWORD,
                full_name="Administrador TEEO"
            )
        except ValidationError as e:
            logger.error("="*50)
            logger.error("ERRO: A senha em FIRST_ADMIN_PASSWORD não cumpre os requisitos de segurança.")
            logger.error("Por favor, verifique o seu .env e garanta que a senha tem:")
            logger.error("- Mínimo 12 caracteres")
            logger.error("- 1 Maiúscula, 1 Minúscula, 1 Número, 1 Especial")
            logger.error(f"Detalhe do erro Pydantic: {e}")
            logger.error("="*50)
            return

        # 3. Criar o admin
        administrator_service.create_administrator(db, admin=admin_in)
        logger.info(f"Administrador '{settings.FIRST_ADMIN_EMAIL}' criado com sucesso.")

    except Exception as e:
        logger.error(f"Ocorreu um erro inesperado ao criar o admin: {e}")
    finally:
        logger.info("Encerrando a sessão da base de dados.")
        db.close()

if __name__ == "__main__":
    create_first_admin()