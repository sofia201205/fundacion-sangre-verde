
from django import forms

from applications.usuarios.models import AreaAtencion

from .models import (
    PostulacionVoluntario,
    EvaluacionPostulacion,
)

class PostulacionVoluntarioForm(forms.ModelForm):

    certificado_antecedentes = forms.FileField(
        label="Certificado de antecedentes",
        required=True
    )

    certificado_titulo = forms.FileField(
        label="Certificado de título profesional",
        required=True
    )

    curriculum_vitae = forms.FileField(
        label="Currículum vitae",
        required=True
    )

    class Meta:
        model = PostulacionVoluntario

        fields = [
            "nombres",
            "apellidos",
            "rut",
            "correo",
            "telefono",
            "area_interes",
            "antecedentes_generales",
            "motivacion",
        ]

        labels = {
            "nombres": "Nombres",
            "apellidos": "Apellidos",
            "rut": "RUT",
            "correo": "Correo electrónico",
            "telefono": "Teléfono",
            "area_interes": "Área de interés",
            "antecedentes_generales": "Antecedentes generales",
            "motivacion": "Motivación para postular",
        }

        widgets = {
            "antecedentes_generales": forms.Textarea(
                attrs={"rows": 4}
            ),
            "motivacion": forms.Textarea(
                attrs={"rows": 4}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["area_interes"].queryset = (
            AreaAtencion.objects.filter(estado_area=True)
        )

        self.fields["area_interes"].empty_label = (
            "Selecciona un área"
        )

    def clean(self):
        cleaned_data = super().clean()

        archivos = [
            "certificado_antecedentes",
            "certificado_titulo",
            "curriculum_vitae",
        ]

        extensiones_permitidas = [
            ".pdf",
            ".jpg",
            ".jpeg",
            ".png",
            ".doc",
            ".docx",
        ]

        for campo in archivos:
            archivo = cleaned_data.get(campo)

            if archivo:
                extension = "." + archivo.name.rsplit(".", 1)[-1].lower()

                if extension not in extensiones_permitidas:
                    self.add_error(
                        campo,
                        "Formato no permitido. Adjunte PDF, JPG, PNG o DOC."
                    )

                if archivo.size > 10 * 1024 * 1024:
                    self.add_error(
                        campo,
                        "El archivo no puede superar los 10 MB."
                    )

        return cleaned_data

class EvaluacionPostulacionForm(forms.ModelForm):

    class Meta:
        model = EvaluacionPostulacion

        fields = [
            "resultado",
            "observaciones",
        ]

        labels = {
            "resultado": "Resultado de la evaluación",
            "observaciones": "Observaciones",
        }

        widgets = {
            "observaciones": forms.Textarea(
                attrs={"rows": 4}
            ),
        }

