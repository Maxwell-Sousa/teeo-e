#!/usr/bin/env python3
"""
Script para configurar o cliente de teste.
Deleta todos os clientes existentes e cria um novo cliente de teste.
"""

import sys
from pathlib import Path

# Adicionar o diretório raiz do projeto ao path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.client import Client, ClientStatus
from app.models.client_password_reset import ClientPasswordReset
from app.core import security


def delete_all_clients(db: Session) -> None:
    """Deleta todos os clientes do banco de dados."""
    # Primeiro, deletar todos os registros de password_resets
    password_resets = db.query(ClientPasswordReset).all()
    if password_resets:
        for reset in password_resets:
            db.delete(reset)
        db.commit()
        print(f"🗑️  {len(password_resets)} registro(s) de password reset deletado(s).")
    
    # Agora deletar os clientes
    clients = db.query(Client).all()
    count = len(clients)
    
    if count == 0:
        print("✅ Nenhum cliente encontrado para deletar.")
        return
    
    for client in clients:
        db.delete(client)
    
    db.commit()
    print(f"🗑️  {count} cliente(s) deletado(s) com sucesso.")


def create_test_client(db: Session) -> Client:
    """Cria um cliente de teste."""
    
    # Verificar se já existe
    existing_client = db.query(Client).filter(Client.email == "cliente@gmail.com").first()
    if existing_client:
        print("⚠️  Cliente de teste já existe. Deletando...")
        db.delete(existing_client)
        db.commit()
    
    # Criar novo cliente
    new_client = Client(
        email="cliente@gmail.com",
        full_name="Cliente de Teste",
        phone="(11) 98765-4321",
        address="Rua de Teste, 123",
        status=ClientStatus.ACTIVE,  # Já ativo para facilitar o teste
    )
    
    # Definir a senha
    new_client.hashed_password = security.hash_password("cliente@TEEO123")
    
    db.add(new_client)
    db.commit()
    db.refresh(new_client)
    
    return new_client


def main():
    """Função principal."""
    db: Session = SessionLocal()
    
    try:
        print("\n" + "="*60)
        print("🔧 CONFIGURAÇÃO DO CLIENTE DE TESTE")
        print("="*60 + "\n")
        
        # Deletar clientes existentes
        print("1️⃣  Deletando clientes existentes...")
        delete_all_clients(db)
        
        # Criar cliente de teste
        print("\n2️⃣  Criando cliente de teste...")
        client = create_test_client(db)
        
        print(f"\n✅ Cliente de teste criado com sucesso!")
        print(f"\n📋 DADOS DO CLIENTE:")
        print(f"   Email: {client.email}")
        print(f"   Nome: {client.full_name}")
        print(f"   Senha: cliente@TEEO123")
        print(f"   Status: {client.status}")
        print(f"\n💡 Use estas credenciais para fazer login")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Erro ao configurar cliente de teste: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()

