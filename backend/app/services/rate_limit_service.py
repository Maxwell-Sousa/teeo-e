"""
Service para gerenciar rate limiting de tentativas de login.
"""
from datetime import datetime, timedelta
from typing import Dict, Tuple

# Estrutura simples em memória: {email: (attempts, lock_until)}
_login_attempts: Dict[str, Tuple[int, datetime | None]] = {}

MAX_ATTEMPTS = 5
LOCK_DURATION_MINUTES = 3


def check_rate_limit(email: str) -> Tuple[bool, str]:
    """
    Verifica se o email excedeu o limite de tentativas.
    
    Args:
        email: Email do usuário
        
    Returns:
        Tuple (is_allowed, message)
        - is_allowed: True se pode tentar, False se bloqueado
        - message: Mensagem de erro se bloqueado
    """
    current_time = datetime.now()
    
    if email not in _login_attempts:
        # Primeira tentativa
        _login_attempts[email] = (1, None)
        return True, ""
    
    attempts, lock_until = _login_attempts[email]
    
    # Verificar se ainda está bloqueado
    if lock_until and current_time < lock_until:
        remaining_minutes = int((lock_until - current_time).total_seconds() / 60) + 1
        return False, f"Você excedeu o limite de tentativas. Tente novamente em {remaining_minutes} minutos."
    
    # Bloqueio expirou, resetar
    if lock_until and current_time >= lock_until:
        _login_attempts[email] = (attempts + 1, None)
    
    # Incrementar tentativas
    attempts = _login_attempts[email][0]
    
    if attempts >= MAX_ATTEMPTS:
        # Bloquear por 3 minutos
        lock_until = current_time + timedelta(minutes=LOCK_DURATION_MINUTES)
        _login_attempts[email] = (attempts, lock_until)
        return False, "Você excedeu o limite de tentativas. Tente novamente em 3 minutos."
    
    # Incrementar tentativa
    _login_attempts[email] = (attempts + 1, None)
    
    return True, ""


def reset_rate_limit(email: str) -> None:
    """
    Reseta o contador de tentativas para um email (login bem-sucedido).
    
    Args:
        email: Email do usuário
    """
    if email in _login_attempts:
        del _login_attempts[email]


def get_remaining_attempts(email: str) -> int:
    """
    Retorna quantas tentativas restam para um email.
    
    Args:
        email: Email do usuário
        
    Returns:
        Número de tentativas restantes
    """
    if email not in _login_attempts:
        return MAX_ATTEMPTS
    
    attempts, lock_until = _login_attempts[email]
    
    # Se está bloqueado, retorna 0
    if lock_until and datetime.now() < lock_until:
        return 0
    
    return max(0, MAX_ATTEMPTS - attempts)

