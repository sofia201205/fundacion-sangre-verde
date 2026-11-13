from django.shortcuts import render, redirect, get_object_or_404

from .models import InformacionInstitucional, Publicacion
from .forms import InformacionInstitucionalForm, PublicacionForm


def informacion_institucional(request):
    informacion = InformacionInstitucional.objects.first()

    return render(
        request,
        "core/informacion_institucional.html",
        {"informacion": informacion},
    )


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


def contenidos_publicos(request):
    return render(request, "core/contenidos_publicos.html")
def gestionar_publicaciones(request):
    publicaciones = Publicacion.objects.all().order_by("-creada_en")

    return render(
        request,
        "core/gestionar_publicaciones.html",
        {"publicaciones": publicaciones},
    )


def crear_publicacion(request):
    if request.method == "POST":
        form = PublicacionForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("core:gestionar_publicaciones")
    else:
        form = PublicacionForm()

    return render(
        request,
        "core/formulario_publicacion.html",
        {
            "form": form,
            "titulo": "Crear publicación",
        },
    )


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
            form.save()
            return redirect("core:gestionar_publicaciones")
    else:
        form = PublicacionForm(instance=publicacion)

    return render(
        request,
        "core/formulario_publicacion.html",
        {
            "form": form,
            "titulo": "Editar publicación",
        },
    )


def archivar_publicacion(request, publicacion_id):
    publicacion = get_object_or_404(
        Publicacion,
        id=publicacion_id,
    )

    if request.method == "POST":
        publicacion.estado = "archivada"
        publicacion.save()

    return redirect("core:gestionar_publicaciones")


def eliminar_publicacion(request, publicacion_id):
    publicacion = get_object_or_404(
        Publicacion,
        id=publicacion_id,
    )

    if request.method == "POST":
        publicacion.delete()

    return redirect("core:gestionar_publicaciones")