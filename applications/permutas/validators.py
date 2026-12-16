# validators.py
import os
from django.core.exceptions import ValidationError

FIRMAS_PERMITIDAS = {
    ".pdf": [b"%PDF-"],
    ".png": [b"\x89PNG\r\n\x1a\n"],
    ".jpg": [b"\xff\xd8\xff"],
    ".jpeg": [b"\xff\xd8\xff"],
}

def validar_credencial_ticar(archivo):
    ext = os.path.splitext(archivo.name)[1].lower()
    if ext not in FIRMAS_PERMITIDAS:
        raise ValidationError(f"Extensión no permitida ({ext}). Usa PDF, PNG o JPG.")

    pos_actual = archivo.tell()
    archivo.seek(0)
    cabecera = archivo.read(16)
    archivo.seek(pos_actual)

    if not cabecera:
        raise ValidationError("El archivo está vacío.")

    firmas_validas = FIRMAS_PERMITIDAS[ext]
    if not any(cabecera.startswith(firma) for firma in firmas_validas):
        raise ValidationError(
            "El contenido del archivo no corresponde con su extensión."
        )
