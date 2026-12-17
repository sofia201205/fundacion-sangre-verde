from django import forms


from applications.voluntarios.models import Profesional

from .models import AsignacionSolicitud, Atencion, Beneficiario, RevisionSolicitud, Solicitud
from .validadores import normalizar_rut_beneficiario
from datetime import datetime
from django.utils import timezone

class AtencionForm(forms.ModelForm):
    class Meta:
        model = Atencion
        fields = ["fecha_atencion", "hora_atencion", "beneficiario", "tipo_atencion"]
        labels = {
            "fecha_atencion": "Fecha",
            "hora_atencion": "Hora",
            "beneficiario": "Persona atendida",
            "tipo_atencion": "Tipo de atencion",
        }
        widgets = {
            "fecha_atencion": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "hora_atencion": forms.TimeInput(attrs={"type": "time"}),
        }

    def __init__(self, *args, **kwargs):
        solicitud = kwargs.pop("solicitud", None)
        super().__init__(*args, **kwargs)
        if solicitud is not None:
            self.fields["beneficiario"].queryset = Beneficiario.objects.filter(
                pk=solicitud.beneficiario_id
            )
            self.fields["beneficiario"].empty_label = None
            self.fields["beneficiario"].initial = solicitud.beneficiario
        self.solicitud = solicitud

    def clean_beneficiario(self):
        beneficiario = self.cleaned_data.get("beneficiario")
        if self.solicitud is not None and beneficiario != self.solicitud.beneficiario:
            raise forms.ValidationError(
                "La persona atendida debe corresponder al beneficiario de la solicitud."
            )
        return beneficiario

    def clean(self):
        datos = super().clean()

        fecha = datos.get("fecha_atencion")
        hora = datos.get("hora_atencion")

        if fecha and hora:
            fecha_hora = datetime.combine(fecha, hora)
            ahora = timezone.localtime().replace(tzinfo=None)

            if fecha_hora <= ahora:
                self.add_error(
                    "hora_atencion",
                    "La fecha y hora de atención deben ser futuras.",
                )

        return datos


class EstadoSolicitudForm(forms.ModelForm):
    class Meta:
        model = Solicitud
        fields = ("estado",)
        labels = {
            "estado": "Estado de la solicitud",
        }
        widgets = {
            "estado": forms.Select(),
            "resultado": forms.Select(),
            "observaciones": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Escribe las observaciones de la revisión",
                }
            ),
        }


class AsignacionSolicitudForm(forms.ModelForm):
    class Meta:
        model = AsignacionSolicitud
        fields = ("profesional",)
        labels = {
            "profesional": "Profesional del area",
        }
        widgets = {
            "profesional": forms.Select(),
        }

    def __init__(self, *args, solicitud, **kwargs):
        super().__init__(*args, **kwargs)
        self.solicitud = solicitud

        self.fields["profesional"].queryset = (
            Profesional.objects.filter(
                area_id=solicitud.area_id,
                activo=True,
                usuario__estado_cuenta=True,
            )
            .select_related("usuario", "area")
            .order_by("usuario__nombres", "usuario__apellidos")
        )
        self.fields["profesional"].empty_label = (
            "Selecciona un profesional"
        )

    def clean(self):
        datos = super().clean()

        if self.solicitud.estado != Solicitud.Estado.APROBADA:
            raise forms.ValidationError(
                "Solo se pueden asignar solicitudes aprobadas."
            )

        return datos


class RevisionSolicitudForm(forms.ModelForm):
    class Meta:
        model = RevisionSolicitud
        fields = ("resultado", "observaciones")
        labels = {
            "resultado": "Resultado",
            "observaciones": "Observaciones",
        }
        widgets = {
            "resultado": forms.Select(
                choices=[("aprobada", "Aprobada"), ("rechazada", "Rechazada")]
            ),
            "observaciones": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        opciones = [
            (valor, etiqueta)
            for valor, etiqueta in self.fields["resultado"].choices
            if valor != ""
        ]
        self.fields["resultado"].choices = [
            ("", "Seleccione una opción"),
            *opciones,
        ]


class ArchivosSolicitudInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class ArchivosSolicitudField(forms.FileField):
    def clean(self, data, initial=None):
        if not data:
            return []

        archivos = data if isinstance(data, (list, tuple)) else [data]

        if len(archivos) > 5:
            raise forms.ValidationError(
                "Puedes adjuntar un máximo de 5 archivos."
            )

        resultado = []

        for archivo in archivos:
            archivo = super().clean(archivo, initial)

            if archivo.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Cada archivo debe pesar como máximo 5 MB."
                )

            extension = archivo.name.rsplit(".", 1)[-1].lower()

            if extension not in ("jpg", "jpeg", "png", "pdf"):
                raise forms.ValidationError(
                    "Solo se permiten archivos JPG, PNG y PDF."
                )

            if extension in ("jpg", "jpeg", "png"):
                archivo = forms.ImageField().clean(archivo)

                formato_esperado = (
                    "PNG" if extension == "png" else "JPEG"
                )

                if archivo.image.format != formato_esperado:
                    raise forms.ValidationError(
                        "El contenido de la imagen no coincide con su extensión."
                    )

            elif extension == "pdf":
                if archivo.read(5) != b"%PDF-":
                    raise forms.ValidationError(
                        "El archivo no tiene un formato PDF válido."
                    )

            archivo.seek(0)
            resultado.append(archivo)

        return resultado


class DocumentoObligatorioField(ArchivosSolicitudField):
    def clean(self, data, initial=None):
        if not data:
            raise forms.ValidationError(self.error_messages["required"], code="required")
        return super().clean(data, initial)[0]


class NuevaSolicitudForm(forms.ModelForm):
    tipo_beneficiario = forms.ChoiceField(
        label="¿Para quién es la solicitud?",
        choices=[
            ("titular", "Para mí"),
            ("familiar", "Para un familiar"),
        ],
    )

    nombres_familiar = forms.CharField(
        label="Nombres del familiar",
        max_length=100,
        required=False,
    )

    apellidos_familiar = forms.CharField(
        label="Apellidos del familiar",
        max_length=100,
        required=False,
    )

    rut_familiar = forms.CharField(
        label="RUT del familiar",
        max_length=12,
        required=False,
    )

    vinculo_familiar = forms.CharField(
        label="Parentesco con el titular",
        max_length=100,
        required=False,
    )
    ticar = DocumentoObligatorioField(
        label="TICAR (obligatoria)",
        max_length=200,
        widget=forms.FileInput(attrs={"accept": ".jpg,.jpeg,.png,.pdf"}),
        error_messages={"required": "Adjunta la TICAR para continuar."},
        help_text="Para solicitar atención debes adjuntar la TICAR y la cédula de identidad. "
                  "Aquí sube una foto clara o un PDF de la TICAR. JPG, JPEG, PNG o PDF, hasta 5 MB.",
    )
    cedula = DocumentoObligatorioField(
        label="Cédula de identidad (obligatoria)",
        max_length=200,
        widget=forms.FileInput(attrs={"accept": ".jpg,.jpeg,.png,.pdf"}),
        error_messages={"required": "Adjunta la cédula de identidad para continuar."},
        help_text="Sube una foto clara o un PDF de la cédula de identidad (carnet). "
                  "JPG, JPEG, PNG o PDF, hasta 5 MB.",
    )
    archivos = ArchivosSolicitudField(
        required=False,
        max_length=200,
        label="Otros archivos (opcional)",
        widget=ArchivosSolicitudInput(
            attrs={"accept": ".jpg,.jpeg,.png,.pdf", "multiple": True}
        ),
        help_text="Puedes adjuntar hasta 3 archivos adicionales (5 en total). "
                  "JPG, JPEG, PNG o PDF de hasta 5 MB cada uno.",
    )

    class Meta:
        model = Solicitud
        fields = [
            "area",
            "motivo",
            "antecedentes",
        ]

        labels = {
            "area": "Área de atención",
            "motivo": "Motivo de la solicitud",
            "antecedentes": "Antecedentes adicionales",
        }

        widgets = {
            "motivo": forms.Textarea(attrs={"rows": 4}),
            "antecedentes": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["area"].queryset = (
            self.fields["area"].queryset.filter(
                estado_area=True
            )
        )

        self.fields["area"].empty_label = (
            "Seleccione un área de atención"
        )

    def clean(self):
        cleaned_data = super().clean()

        if cleaned_data.get("tipo_beneficiario") == "familiar":
            campos = [
                "nombres_familiar",
                "apellidos_familiar",
                "rut_familiar",
                "vinculo_familiar",
            ]

            for campo in campos:
                if not cleaned_data.get(campo) and campo not in self.errors:
                    self.add_error(
                        campo,
                        "Este campo es obligatorio.",
                    )

        adicionales = cleaned_data.get("archivos", [])
        if len(adicionales) > 3:
            self.add_error("archivos", "Puedes adjuntar hasta 3 archivos adicionales.")
        elif "ticar" in cleaned_data and "cedula" in cleaned_data:
            # La vista guarda los documentos en el orden de los campos.
            cleaned_data["archivos"] = [
                cleaned_data["ticar"], cleaned_data["cedula"], *adicionales,
            ]
        return cleaned_data

    def clean_rut_familiar(self):
        rut = self.cleaned_data.get("rut_familiar", "")

        if not rut:
            return rut

        try:
            return normalizar_rut_beneficiario(rut)
        except forms.ValidationError as error:
            if error.code == "dv_invalido":
                raise forms.ValidationError(
                    "El RUT del familiar no es válido."
                ) from error
            raise