from .views import _es_administrador_general


def usuario_admin(request):
    """Contexto global que añade 'es_admin' al contexto de todas las plantillas."""
    return {
        "es_admin": _es_administrador_general(request.user) if request else False,
    }