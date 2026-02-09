from flask_login import current_user
from functools import wraps
from flask import abort, request, redirect, url_for, flash

def requer_permissao(permissao_nome):
    """
        Decorador para verificar se o usuário tem permissão necessária
    """
    def decorador(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Verifica se o usuário está autenticado
            if not current_user.is_authenticated:
                flash("Você precissa estar logado para acessar esta página.", "erro")
                return redirect(url_for("usuarios.login"))
            
            # Verifica se o usuário tem permissão necessária
            if not current_user.tem_permissao(permissao_nome):
                flash("Voce não tem permissão para acessar esta pagina")
                return redirect(url_for("usuarios.listar_usuarios"))
            return func(*args, **kwargs)
        return wrapper
    return decorador

