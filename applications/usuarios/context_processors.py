from .views import _es_administrador_general
from .models import Usuario


def usuario_admin(request):
    contexto = {
        "es_admin": False,
        "es_solicitante": False,
        "es_coordinador": False,
        "es_profesional": False,
        "es_voluntario": False,
        "nombre_usuario": "",
        "rol_navegacion": "visitante",
    }

    user = getattr(request, "user", None)

    if not user or not user.is_authenticated:
        return contexto

    contexto["rol_navegacion"] = "sin_rol"

    if not user.is_active:
        return contexto

    contexto["nombre_usuario"] = user.first_name

    if _es_administrador_general(user):
        contexto["es_admin"] = True
        contexto["rol_navegacion"] = "administrador"
        return contexto

    if not user.email:
        return contexto

    perfil = Usuario.objects.filter(
        correo__iexact=user.email,
        estado_cuenta=True,
    ).select_related("rol").first()

    if not perfil or not perfil.rol:
        return contexto

    contexto["nombre_usuario"] = perfil.nombres

    rol = str(perfil.rol).strip().casefold()

    if rol == "solicitante":
        contexto["es_solicitante"] = True
        contexto["rol_navegacion"] = "solicitante"

    elif rol in (
        "coordinador",
        "coordinador de área",
        "coordinador de area",
    ):
        contexto["es_coordinador"] = True
        contexto["rol_navegacion"] = "coordinador"

    elif rol == "profesional":
        contexto["es_profesional"] = True
        contexto["rol_navegacion"] = "profesional"

    elif rol == "voluntario":
        contexto["es_voluntario"] = True
        contexto["rol_navegacion"] = "voluntario"

    return contexto