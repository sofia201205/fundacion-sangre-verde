
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction, IntegrityError
from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.core.exceptions import PermissionDenied
from applications.usuarios.views import _es_administrador_general
from applications.usuarios.models import Usuario

from .forms import (
    PostulacionVoluntarioForm,
    EvaluacionPostulacionForm,
)

from .models import (
    PostulacionVoluntario,
    DocumentoPostulacion,
    EvaluacionPostulacion,
)


# ==========================================
# 1. PRESENTAR POSTULACIÓN DE VOLUNTARIADO
# ==========================================


def _exigir_admin_voluntariado(user):
    if not user.is_active or not _es_administrador_general(user):
        raise PermissionDenied

    if not user.is_superuser:
        if not Usuario.objects.filter(
            correo=user.email,
            estado_cuenta=True,
        ).exists():
            raise PermissionDenied

def presentar_postulacion(request):

    if request.method == "POST":
        form = PostulacionVoluntarioForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            try:
                with transaction.atomic():

                    postulacion = form.save()

                    documentos = [
                        (
                            "certificado_antecedentes",
                            DocumentoPostulacion.TipoDocumento.ANTECEDENTES
                        ),
                        (
                            "certificado_titulo",
                            DocumentoPostulacion.TipoDocumento.TITULO
                        ),
                        (
                            "curriculum_vitae",
                            DocumentoPostulacion.TipoDocumento.CV
                        ),
                    ]

                    for campo, tipo in documentos:
                        DocumentoPostulacion.objects.create(
                            postulacion=postulacion,
                            tipo_documento=tipo,
                            archivo=form.cleaned_data[campo]
                        )

            except IntegrityError:
                form.add_error(
                    None,
                    "Ya existe una postulación activa con este RUT o correo electrónico. "
                    "Verifica tus datos."
                )
            else:
                return redirect("postulacion_exitosa")

    else:
        form = PostulacionVoluntarioForm()

    return render(
        request,
        "voluntarios/formulario_postulacion.html",
        {"form": form}
    )


# ==========================================
# 2. CONFIRMACIÓN DE POSTULACIÓN
# ==========================================

def postulacion_exitosa(request):

    return render(
        request,
        "voluntarios/postulacion_exitosa.html"
    )


# ==========================================
# 3. CONSULTAR POSTULACIONES
# ==========================================

@login_required
def consultar_postulaciones(request):
    _exigir_admin_voluntariado(request.user)

    postulaciones = (
        PostulacionVoluntario.objects
        .all()
        .order_by("-fecha_postulacion")
    )

    return render(
        request,
        "voluntarios/consultar_postulaciones.html",
        {"postulaciones": postulaciones}
    )


# ==========================================
# 4. EVALUAR POSTULACIÓN
# ==========================================

@login_required


def evaluar_postulacion(request, id_postulacion):
    _exigir_admin_voluntariado(request.user)

    postulacion = get_object_or_404(
        PostulacionVoluntario,
        id_postulacion=id_postulacion
    )

    if request.method == "POST":
        form = EvaluacionPostulacionForm(request.POST)

        if form.is_valid():

            evaluacion = form.save(commit=False)
            evaluacion.postulacion = postulacion
            evaluacion.evaluador = request.user

            try:
                with transaction.atomic():
                    evaluacion.save()

                    postulacion.estado = evaluacion.resultado
                    postulacion.save(
                        update_fields=["estado"]
                    )

            except IntegrityError:
                form.add_error(
                    None,
                    "No se puede aprobar esta postulación porque ya existe "
                    "otra postulación activa con el mismo RUT o correo."
                )
            else:
                return redirect("consultar_postulaciones")

    else:
        form = EvaluacionPostulacionForm()

    return render(
        request,
        "voluntarios/evaluar_postulacion.html",
        {
            "form": form,
            "postulacion": postulacion,
        }
    )


# ==========================================
# 5. CONSULTAR DOCUMENTOS ADJUNTOS
# ==========================================

@login_required
def ver_documento_postulacion(request, id_documento):
    _exigir_admin_voluntariado(request.user)

    documento = get_object_or_404(
        DocumentoPostulacion,
        id_documento_postulacion=id_documento
    )

    # Verificar permiso para consultar documentos
    if not request.user.has_perm(
        "voluntarios.view_documentopostulacion"
    ):
        raise PermissionDenied

    archivo = documento.archivo.open("rb")

    return FileResponse(
        archivo,
        as_attachment=True,
        filename=documento.archivo.name.split("/")[-1]
    )


