import re

from django.core.exceptions import ValidationError


def normalizar_rut_beneficiario(rut):
    """Valida y normaliza el RUT de un beneficiario."""

    rut_limpio = re.sub(r"[.\s-]", "", rut or "").upper()

    if not re.fullmatch(r"[0-9]{7,8}[0-9K]", rut_limpio):
        raise ValidationError("Ingresa un RUT válido.")

    cuerpo = rut_limpio[:-1]
    dv_ingresado = rut_limpio[-1]

    suma = 0
    multiplicador = 2

    for numero in reversed(cuerpo):
        suma += int(numero) * multiplicador
        multiplicador += 1

        if multiplicador == 8:
            multiplicador = 2

    resto = 11 - (suma % 11)

    if resto == 11:
        dv_calculado = "0"
    elif resto == 10:
        dv_calculado = "K"
    else:
        dv_calculado = str(resto)

    if dv_ingresado != dv_calculado:
        raise ValidationError(
            "El dígito verificador del RUT no es válido.",
            code="dv_invalido",
        )

    return f"{cuerpo}-{dv_ingresado}"