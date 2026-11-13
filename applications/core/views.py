from django.shortcuts import render, redirect

from .models import InformacionInstitucional
from .forms import InformacionInstitucionalForm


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


def haz_tu_aporte(request):
    return render(request, "core/haz_tu_aporte.html")