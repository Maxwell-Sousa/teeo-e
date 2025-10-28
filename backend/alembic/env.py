import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool
from dotenv import load_dotenv

# --- Início da Configuração Personalizada ---

# 1. Adiciona a pasta 'backend' (onde este arquivo está) ao path do Python
# Isso permite que o Alembic encontre 'app.db.base', 'app.models', etc.
# Nosso diretório de trabalho é 'backend', então 'app' já deve ser visível.
# Mas para garantir, adicionamos o diretório 'backend' ('.')
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))


# 2. Carrega o arquivo .env (que está no diretório pai, 'backend/')
# O Alembic não faz isso por padrão
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=dotenv_path)

# 3. Importe sua Base e TODOS os seus modelos
# Isso é crucial para o Alembic "ver" suas tabelas
from app.db.base import Base
from app.models import administrator, client, park, turbine, alert
# Importe os novos modelos que criamos!
from app.models import historical_data, client_password_reset

# --- Fim da Configuração Personalizada ---

# Esta é a configuração padrão do Alembic
config = context.config

# --- Início da Configuração Personalizada (URL do Banco) ---

# 4. Pega a URL do banco de dados do .env que acabamos de carregar
db_url = os.getenv('DATABASE_URL')
if not db_url:
    raise ValueError("Variável de ambiente DATABASE_URL não encontrada. Verifique seu .env.")

# 5. Define a URL do banco para o Alembic
config.set_main_option('sqlalchemy.url', db_url)

# --- Fim da Configuração Personalizada (URL do Banco) ---


# Interpreta o arquivo de configuração para o logging do Python.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# --- Início da Configuração Personalizada (Metadata) ---

# 6. Aponta o Alembic para sua Base (SQLAlchemy)
target_metadata = Base.metadata

# --- Fim da Configuração Personalizada (Metadata) ---
# ... (o resto do arquivo pode continuar como estava)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.
...
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.
...
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.QueuePool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()