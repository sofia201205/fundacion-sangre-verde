from django.contrib import admin

from .models import AreaAtencion, Rol, Usuario


@admin.register(AreaAtencion)
class AreaAtencionAdmin(admin.ModelAdmin):
    list_display = (
        "nombre_area",
        "estado_area",
    )

    list_editable = (
        "estado_area",
    )

    list_filter = (
        "estado_area",
    )

    search_fields = (
        "nombre_area",
    )

    ordering = (
        "nombre_area",
    )


admin.site.register(Rol)
admin.site.register(Usuario)