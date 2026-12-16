
import re

from django import forms

from applications.voluntarios.models import (
    PostulacionVoluntario,
    EvaluacionPostulacion,
)

from applications.usuarios.models import AreaAtencion


class PostulacionVoluntarioForm(forms.ModelForm):

    # Prefijo telefónico
    prefijo_telefono = forms.CharField(
        label="Prefijo telefónico",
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

    # Número telefónico
    numero_telefono = forms.CharField(
        label="Número de teléfono",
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
        label="Certificado de título profesional",
        required=True,
        widget=forms.FileInput(attrs={
            "class": "campo-archivo",
            "accept": ".pdf,.jpg,.jpeg,.png,.doc,.docx",
        })
    )

    curriculum_vitae = forms.FileField(
        label="Currículum vitae",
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
                "placeholder": "Ejemplo: 12.345.678-5",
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
                    "Cuéntenos por qué desea formar parte "
                    "de Fundación Sangre Verde..."
                ),
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["area_interes"].queryset = (
            AreaAtencion.objects.filter(estado_area=True)
        )

        self.fields["area_interes"].label = "Área de interés"
        self.fields["area_interes"].empty_label = "Seleccionar opción"

    # Normalizar y validar RUT chileno mediante módulo 11
    def clean_rut(self):
        rut = self.cleaned_data["rut"]

        rut = re.sub(r"[\s.]", "", rut).upper()

        patron = r"^(\d{7,8})-([\dK])$"

        coincidencia = re.fullmatch(patron, rut)

        if not coincidencia:
            raise forms.ValidationError(
                "Ingrese un RUT válido. Ejemplo: 12.345.678-5"
            )

        numero = coincidencia.group(1)
        digito_ingresado = coincidencia.group(2)

        suma = 0
        multiplicador = 2

        for digito in reversed(numero):
            suma += int(digito) * multiplicador

            multiplicador = (
                2 if multiplicador == 7 else multiplicador + 1
            )

        resto = suma % 11
        resultado = 11 - resto

        if resultado == 11:
            digito_calculado = "0"
        elif resultado == 10:
            digito_calculado = "K"
        else:
            digito_calculado = str(resultado)

        if digito_ingresado != digito_calculado:
            raise forms.ValidationError(
                "El dígito verificador del RUT es incorrecto."
            )

        # Guardar siempre sin puntos y con K mayúscula
        return f"{numero}-{digito_calculado}"

    # Normalizar correo electrónico
    def clean_correo(self):
        correo = self.cleaned_data["correo"]

        return correo.strip().lower()

    # Comprobar que no existan postulaciones activas duplicadas
    def clean(self):
        cleaned_data = super().clean()

        rut = cleaned_data.get("rut")
        correo = cleaned_data.get("correo")

        estados_activos = [
            PostulacionVoluntario.Estado.PENDIENTE,
            PostulacionVoluntario.Estado.APROBADA,
        ]

        postulaciones_activas = PostulacionVoluntario.objects.filter(
            estado__in=estados_activos
        )

        # Excluir la propia postulación si se está editando
        if self.instance and self.instance.pk:
            postulaciones_activas = postulaciones_activas.exclude(
                pk=self.instance.pk
            )

        if rut and postulaciones_activas.filter(rut=rut).exists():
            self.add_error(
                "rut",
                "Ya existe una postulación pendiente o aprobada "
                "registrada con este RUT."
            )

        if correo and postulaciones_activas.filter(correo=correo).exists():
            self.add_error(
                "correo",
                "Ya existe una postulación pendiente o aprobada "
                "registrada con este correo electrónico."
            )

        return cleaned_data

    # Validar prefijo telefónico
    def clean_prefijo_telefono(self):
        prefijo = self.cleaned_data["prefijo_telefono"]

        if not prefijo.isdigit() or len(prefijo) != 1:
            raise forms.ValidationError(
                "Ingrese un solo dígito para el prefijo telefónico."
            )

        return prefijo

    # Validar número telefónico
    def clean_numero_telefono(self):
        numero = self.cleaned_data["numero_telefono"]

        if not numero.isdigit() or len(numero) != 8:
            raise forms.ValidationError(
                "El número telefónico debe contener exactamente 8 dígitos."
            )

        return numero

    # Validar formato y tamaño de documentos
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

    # Guardar teléfono completo
    def save(self, commit=True):
        postulacion = super().save(commit=False)

        prefijo = self.cleaned_data["prefijo_telefono"]
        numero = self.cleaned_data["numero_telefono"]

        postulacion.telefono = f"+56{prefijo} {numero}"

        if commit:
            postulacion.save()
            self.save_m2m()

        return postulacion


# Formulario de evaluación de postulaciones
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
