
from django import forms

from applications.voluntarios.models import (
    PostulacionVoluntario,
    EvaluacionPostulacion,
)

from applications.usuarios.models import AreaAtencion


class PostulacionVoluntarioForm(forms.ModelForm):

    # Prefijo telef├│nico: un d├¡gito despu├®s de +56
    prefijo_telefono = forms.CharField(
        label="Prefijo telef├│nico",
        max_length=1,
        required=True,
        widget=forms.TextInput(attrs={
            "class": "campo-prefijo",
            "placeholder": "X",
            "maxlength": "1",
            "pattern": "[0-9]",
            "inputmode": "numeric",
            "autocomplete": "tel-national",
            "oninput": "this.value = this.value.replace(/[^0-9]/g, '').slice(0,1)",
        })
    )

    # N├║mero telef├│nico: ocho d├¡gitos
    numero_telefono = forms.CharField(
        label="N├║mero de tel├®fono",
        max_length=8,
        required=True,
        widget=forms.TextInput(attrs={
            "class": "campo-numero",
            "placeholder": "XXXXXXXX",
            "maxlength": "8",
            "pattern": "[0-9]{8}",
            "inputmode": "numeric",
            "autocomplete": "tel-national",
            "oninput": "this.value = this.value.replace(/[^0-9]/g, '').slice(0,8)",
        })
    )

    # Documentos requeridos
    certificado_antecedentes = forms.FileField(
        label="Certificado de antecedentes",
        required=True,
        widget=forms.FileInput(attrs={
            "class": "campo-archivo",
            "accept": ".pdf,.jpg,.jpeg,.png,.doc,.docx",
        })
    )

    certificado_titulo = forms.FileField(
        label="Certificado de t├¡tulo profesional",
        required=True,
        widget=forms.FileInput(attrs={
            "class": "campo-archivo",
            "accept": ".pdf,.jpg,.jpeg,.png,.doc,.docx",
        })
    )

    curriculum_vitae = forms.FileField(
        label="Curr├¡culum vitae",
        required=True,
        widget=forms.FileInput(attrs={
            "class": "campo-archivo",
            "accept": ".pdf,.jpg,.jpeg,.png,.doc,.docx",
        })
    )

    class Meta:
        model = PostulacionVoluntario

        fields = [
            "nombres",
            "apellidos",
            "rut",
            "correo",
            "area_interes",
            "antecedentes_generales",
            "motivacion",
        ]

        widgets = {
            "nombres": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ingrese sus nombres",
                "autocomplete": "given-name",
            }),

            "apellidos": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ingrese sus apellidos",
                "autocomplete": "family-name",
            }),

            "rut": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ejemplo: 12345678-9",
            }),

            "correo": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "ejemplo@correo.cl",
                "autocomplete": "email",
            }),

            "area_interes": forms.Select(attrs={
                "class": "form-control",
            }),

            "antecedentes_generales": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": (
                    "Describa su experiencia, estudios, habilidades "
                    "u otros antecedentes relevantes para el voluntariado..."
                ),
            }),

            "motivacion": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": (
                    "Cu├®ntenos por qu├® desea formar parte "
                    "de Fundaci├│n Sangre Verde..."
                ),
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["area_interes"].queryset = (
            AreaAtencion.objects.filter(estado_area=True)
        )

        self.fields["area_interes"].empty_label = "Seleccionar Opci├│n"

    # Validar el d├¡gito del prefijo telef├│nico
    def clean_prefijo_telefono(self):
        prefijo = self.cleaned_data["prefijo_telefono"]

        if not prefijo.isdigit() or len(prefijo) != 1:
            raise forms.ValidationError(
                "Ingrese un solo d├¡gito para el prefijo telef├│nico."
            )

        return prefijo

    # Validar los ocho d├¡gitos del tel├®fono
    def clean_numero_telefono(self):
        numero = self.cleaned_data["numero_telefono"]

        if not numero.isdigit() or len(numero) != 8:
            raise forms.ValidationError(
                "El n├║mero telef├│nico debe contener exactamente 8 d├¡gitos."
            )

        return numero

    # Validar formato y tama├▒o de cada documento
    def validar_documento(self, archivo):
        extensiones_permitidas = [
            ".pdf",
            ".jpg",
            ".jpeg",
            ".png",
            ".doc",
            ".docx",
        ]

        extension = "." + archivo.name.rsplit(".", 1)[-1].lower()

        if extension not in extensiones_permitidas:
            raise forms.ValidationError(
                "Formato no permitido. Utilice PDF, JPG, JPEG, PNG, DOC o DOCX."
            )

        if archivo.size > 10 * 1024 * 1024:
            raise forms.ValidationError(
                "El archivo no puede superar los 10 MB."
            )

        return archivo

    def clean_certificado_antecedentes(self):
        archivo = self.cleaned_data["certificado_antecedentes"]
        return self.validar_documento(archivo)

    def clean_certificado_titulo(self):
        archivo = self.cleaned_data["certificado_titulo"]
        return self.validar_documento(archivo)

    def clean_curriculum_vitae(self):
        archivo = self.cleaned_data["curriculum_vitae"]
        return self.validar_documento(archivo)

    # Guardar el tel├®fono completo en el modelo
    def save(self, commit=True):
        postulacion = super().save(commit=False)

        prefijo = self.cleaned_data["prefijo_telefono"]
        numero = self.cleaned_data["numero_telefono"]

        postulacion.telefono = f"+56{prefijo} {numero}"

        if commit:
            postulacion.save()
            self.save_m2m()

        return postulacion


# Formulario de evaluaci├│n de postulaciones
class EvaluacionPostulacionForm(forms.ModelForm):

    class Meta:
        model = EvaluacionPostulacion

        fields = [
            "resultado",
            "observaciones",
        ]

        widgets = {
            "resultado": forms.Select(attrs={
                "class": "form-control",
            }),

            "observaciones": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Ingrese sus observaciones...",
            }),
        }
