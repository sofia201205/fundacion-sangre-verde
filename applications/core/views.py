from django.shortcuts import render, redirect, get_object_or_404
from .models import InformacionInstitucional, Publicacion
from .forms import InformacionInstitucionalForm, PublicacionForm
from django.utils import timezone
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from applications.donaciones.models import ConfiguracionAportes



def informacion_institucional(request):
    informacion = InformacionInstitucional.objects.first()

    return render(
        request,
        "core/informacion_institucional.html",
        {"informacion": informacion},
    )


@staff_member_required
def editar_informacion_institucional(request):
    informacion = InformacionInstitucional.objects.first()

    if informacion is None:
        informacion = InformacionInstitucional.objects.create(
            historia="",
            mision="",
            vision="",
            valores="",
            organigrama="",
            areas_trabajo="",
        )

    if request.method == "POST":
        form = InformacionInstitucionalForm(
            request.POST,
            instance=informacion,
        )

        if form.is_valid():
            form.save()
            return redirect("core:informacion_institucional")
    else:
        form = InformacionInstitucionalForm(instance=informacion)

    return render(
        request,
        "core/editar_informacion_institucional.html",
        {"form": form},
    )


def inicio(request):
    publicaciones = Publicacion.objects.filter(
        estado="publicada",
        estado_revision="aprobada",
    ).order_by("-fecha_publicacion", "-creada_en")[:3]

    return render(request, "core/inicio.html", {"publicaciones": publicaciones})


def contenidos_publicos(request):
    publicaciones = Publicacion.objects.filter(
        estado="publicada",
        estado_revision="aprobada",
    ).order_by("-fecha_publicacion", "-creada_en")

    return render(
        request,
        "core/contenidos_publicos.html",
        {"publicaciones": publicaciones},
    )


@staff_member_required
def gestionar_publicaciones(request):
    publicaciones = Publicacion.objects.all().order_by("-creada_en")

    return render(
        request,
        "core/gestionar_publicaciones.html",
        {"publicaciones": publicaciones},
    )


@staff_member_required
def crear_publicacion(request):
    if request.method == "POST":
        form = PublicacionForm(request.POST)

        if form.is_valid():
            publicacion = form.save(commit=False)
            publicacion.estado_revision = "pendiente"

            if publicacion.estado in ["publicada", "programada"]:
                publicacion.estado = "borrador"

            publicacion.save()
            return redirect("core:gestionar_publicaciones")
    else:
        form = PublicacionForm()

    return render(
        request,
        "core/formulario_publicacion.html",
        {
            "form": form,
            "titulo": "Crear publicacion",
        },
    )


@staff_member_required
def editar_publicacion(request, publicacion_id):
    publicacion = get_object_or_404(
        Publicacion,
        id=publicacion_id,
    )

    if request.method == "POST":
        form = PublicacionForm(
            request.POST,
            instance=publicacion,
        )

        if form.is_valid():
            publicacion = form.save(commit=False)
            publicacion.estado_revision = "pendiente"
            publicacion.fecha_revision = None

            if publicacion.estado in ["publicada", "programada"]:
                publicacion.estado = "borrador"

            publicacion.save()
            return redirect("core:gestionar_publicaciones")
    else:
        form = PublicacionForm(instance=publicacion)

    return render(
        request,
        "core/formulario_publicacion.html",
        {
            "form": form,
            "titulo": "Editar publicacion",
        },
    )


@staff_member_required
@require_POST
def aprobar_publicacion(request, publicacion_id):
    publicacion = get_object_or_404(
        Publicacion,
        id=publicacion_id,
    )

    publicacion.estado_revision = "aprobada"
    publicacion.fecha_revision = timezone.now()

    if publicacion.fecha_publicacion and publicacion.fecha_publicacion > timezone.now():
        publicacion.estado = "programada"
    else:
        publicacion.estado = "publicada"

    publicacion.save()

    return redirect("core:gestionar_publicaciones")


@staff_member_required
@require_POST
def rechazar_publicacion(request, publicacion_id):
    publicacion = get_object_or_404(
        Publicacion,
        id=publicacion_id,
    )

    publicacion.estado_revision = "rechazada"
    publicacion.fecha_revision = timezone.now()
    publicacion.estado = "borrador"
    publicacion.save()

    return redirect("core:gestionar_publicaciones")


@staff_member_required
def archivar_publicacion(request, publicacion_id):
    publicacion = get_object_or_404(
        Publicacion,
        id=publicacion_id,
    )

    if request.method == "POST":
        publicacion.estado = "archivada"
        publicacion.save()

    return redirect("core:gestionar_publicaciones")


@staff_member_required
def eliminar_publicacion(request, publicacion_id):
    publicacion = get_object_or_404(
        Publicacion,
        id=publicacion_id,
    )

    if request.method == "POST":
        publicacion.delete()

    return redirect("core:gestionar_publicaciones")

def haz_tu_aporte(request):
    config = ConfiguracionAportes.obtener_vigente_valida()
    return render(request, "core/haz_tu_aporte.html", {"config": config})
