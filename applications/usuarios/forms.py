from django import forms
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password, password_validators_help_text_html
from django.contrib.auth import get_user_model
from .models import Usuario


class UsuarioForm(forms.ModelForm):
    contrasena_hash = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(
            attrs={
                "autocomplete": "new-password",
            }
        ),
        required=False
    )

    class Meta:
        model = Usuario
        fields = [
            "rol",
            "nombres",
            "apellidos",
            "rut",
            "ciudad_residencia",
            "correo",
            "telefono",
            "contrasena_hash",
            "tipo_solicitante",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Al crear un usuario nuevo, la contraseña es obligatoria.
        # Al editar, puede quedar vacía para conservar la anterior.
        if not self.instance.pk:
            self.fields["contrasena_hash"].required = True
            self.fields["contrasena_hash"].error_messages["required"] = (
                "Debe ingresar una contraseña."
            )

    def clean_contrasena_hash(self):
        contrasena = self.cleaned_data.get("contrasena_hash")

        if contrasena:
            correo = self.cleaned_data.get("correo", "")

            usuario_validacion = get_user_model()(
                username=correo,
                email=correo,
                first_name=self.cleaned_data.get("nombres", ""),
                last_name=self.cleaned_data.get("apellidos", ""),
            )

            validate_password(contrasena, user=usuario_validacion)

        return contrasena


    def clean_rut(self):
        rut = self.cleaned_data.get("rut", "")

        rut_limpio = (
            rut.replace(".", "")
            .replace("-", "")
            .replace(" ", "")
            .upper()
        )

        if len(rut_limpio) < 8 or len(rut_limpio) > 9:
            raise forms.ValidationError(
                "Escribe tu RUT como en este ejemplo: 12.345.678-5."
            )

        cuerpo = rut_limpio[:-1]
        dv_ingresado = rut_limpio[-1]

        if not cuerpo.isdigit():
            raise forms.ValidationError(
                "Escribe tu RUT como en este ejemplo: 12.345.678-5."
            )

        suma = 0
        multiplicador = 2

        for numero in reversed(cuerpo):
            suma += int(numero) * multiplicador
            multiplicador += 1

            if multiplicador == 8:
                multiplicador = 2

        resto = 11 - (suma % 11)

        if resto == 11:
            dv_calculado = "0"
        elif resto == 10:
            dv_calculado = "K"
        else:
            dv_calculado = str(resto)

        if dv_ingresado != dv_calculado:
            raise forms.ValidationError(
                "Revisa los números y el último dígito de tu RUT. Ejemplo: 12.345.678-5."
            )

        rut_normalizado = f"{cuerpo}-{dv_ingresado}"

        usuarios = Usuario.objects.all()

        if self.instance.pk:
            usuarios = usuarios.exclude(pk=self.instance.pk)

        for usuario in usuarios:
            rut_existente = (
                usuario.rut.replace(".", "")
                .replace("-", "")
                .replace(" ", "")
                .upper()
            )

            if rut_existente == rut_limpio:
                raise forms.ValidationError(
                    "Este RUT ya está registrado. Intenta iniciar sesión o recuperar tu contraseña."
                )

        return rut_normalizado


    def clean_telefono(self):
        telefono = self.cleaned_data.get("telefono", "").strip()

        telefono_limpio = (
            telefono.replace(" ", "")
            .replace("-", "")
            .replace("(", "")
            .replace(")", "")
        )

        if telefono_limpio.startswith("+56"):
            telefono_limpio = telefono_limpio[3:]

        if not telefono_limpio.isdigit():
            raise forms.ValidationError(
                "Escribe tu número de teléfono sin letras. Ejemplo: 912345678."
            )

        if len(telefono_limpio) != 9:
            raise forms.ValidationError(
                "Tu teléfono debe tener 9 dígitos. Ejemplo: 912345678."
            )

        return telefono_limpio

    def save(self, commit=True):
        usuario = super().save(commit=False)

        nueva_contrasena = self.cleaned_data.get("contrasena_hash")

        if nueva_contrasena:
            usuario.contrasena_hash = make_password(nueva_contrasena)
        elif usuario.pk:
            usuario.contrasena_hash = Usuario.objects.get(
                pk=usuario.pk
            ).contrasena_hash

        if commit:
            usuario.save()

        return usuario
import os

from django.core.exceptions import ValidationError

FIRMAS_DOCUMENTO_REGISTRO = {
    ".pdf": (b"%PDF",),
    ".jpg": (b"\xff\xd8\xff",),
    ".jpeg": (b"\xff\xd8\xff",),
    ".png": (b"\x89PNG\r\n\x1a\n",),
}
TAMANO_MAXIMO_DOCUMENTO_REGISTRO = 5 * 1024 * 1024


def validar_documento_registro(archivo):
    if not archivo:
        return archivo

    extension = os.path.splitext(archivo.name)[1].lower()
    firmas = FIRMAS_DOCUMENTO_REGISTRO.get(extension)

    if firmas is None:
        raise ValidationError(
            "Formato no permitido. Adjunta un archivo PDF, JPG o PNG."
        )

    if archivo.size > TAMANO_MAXIMO_DOCUMENTO_REGISTRO:
        raise ValidationError(
            "El archivo supera el tamaño máximo de 5 MB."
        )

    inicio = archivo.read(8)
    archivo.seek(0)

    if not any(inicio.startswith(firma) for firma in firmas):
        raise ValidationError(
            "El contenido del archivo no corresponde a un PDF, JPG o PNG válido."
        )

    return archivo


class RegistroPublicoForm(UsuarioForm):

    tipo_solicitante = forms.ChoiceField(
        label="Tipo de solicitante",
        choices=[
            ("", "Seleccione una opción"),
            ("Funcionario", "Carabinero activo"),
            ("Carabinero en retiro", "Carabinero en retiro"),
            ("Familiar", "Familiar"),
        ],
        required=True
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for nombre, etiqueta, ayuda in (
            (
                "documento_ticar",
                "TICAR (credencial institucional)",
                "Adjunta una foto o un PDF de la TICAR. Si eres familiar, "
                "adjunta la TICAR del carabinero con quien tienes el vínculo. "
                "Formatos: PDF, JPG o PNG, hasta 5 MB.",
            ),
            (
                "documento_cedula",
                "Cédula de identidad",
                "Adjunta una foto o un PDF de tu cédula de identidad. "
                "Formatos: PDF, JPG o PNG, hasta 5 MB.",
            ),
        ):
            self.fields[nombre].required = True
            self.fields[nombre].label = etiqueta
            self.fields[nombre].help_text = ayuda
            self.fields[nombre].widget.attrs.update(
                {"accept": ".pdf,.jpg,.jpeg,.png"}
            )

        self.fields["nombres"].label = "Nombres"
        self.fields["nombres"].widget.attrs.update({
            "placeholder": "Ej.: María Elena",
            "autocomplete": "given-name",
        })

        self.fields["apellidos"].label = "Apellidos"
        self.fields["apellidos"].widget.attrs.update({
            "placeholder": "Ej.: González Pérez",
            "autocomplete": "family-name",
        })

        self.fields["rut"].label = "RUT"
        self.fields["rut"].help_text = (
            "Escribe tu RUT incluyendo el dígito verificador. "
            "Ejemplo: 12.345.678-5."
        )
        self.fields["rut"].widget.attrs.update({
            "placeholder": "12.345.678-5",
        })

        self.fields["ciudad_residencia"].label = "Ciudad donde vives"
        self.fields["ciudad_residencia"].widget.attrs.update({
            "placeholder": "Ej.: Coquimbo",
        })

        self.fields["correo"].label = "Correo electrónico"
        self.fields["correo"].help_text = (
            "Utilizarás este correo para iniciar sesión "
            "y recuperar tu contraseña."
        )
        self.fields["correo"].widget.attrs.update({
            "placeholder": "ejemplo@correo.cl",
            "autocomplete": "email",
        })

        self.fields["telefono"].label = "Número de teléfono"
        self.fields["telefono"].help_text = (
            "Escribe los 9 dígitos de tu teléfono. "
            "Ejemplo: 912345678."
        )
        self.fields["telefono"].widget.attrs.update({
            "placeholder": "912345678",
            "inputmode": "tel",
            "autocomplete": "tel-national",
        })

        self.fields["contrasena_hash"].label = "Crea tu contraseña"
        self.fields["contrasena_hash"].help_text = (
            password_validators_help_text_html()
        )

        self.fields["tipo_solicitante"].label = "¿Quién eres?"
        self.fields["tipo_solicitante"].help_text = (
            "Selecciona la opción que corresponda a tu situación."
        )

    class Meta(UsuarioForm.Meta):
        fields = [
            "nombres",
            "apellidos",
            "rut",
            "ciudad_residencia",
            "correo",
            "telefono",
            "contrasena_hash",
            "tipo_solicitante",
            "documento_ticar",
            "documento_cedula",
        ]

    def clean_documento_ticar(self):
        return validar_documento_registro(
            self.cleaned_data.get("documento_ticar")
        )

    def clean_documento_cedula(self):
        return validar_documento_registro(
            self.cleaned_data.get("documento_cedula")
        )


class GestionUsuarioForm(UsuarioForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        from .models import AreaAtencion

        self.fields["rol"].empty_label = "Seleccione un rol"
        self.fields["rut"].label = "RUT"
        self.fields["ciudad_residencia"].label = "Ciudad de residencia"
        self.fields["correo"].label = "Correo electrónico"
        self.fields["telefono"].label = "Número de teléfono"
        self.fields["tipo_solicitante"].label = "Tipo de solicitante"

        if self.instance.pk:
            self.fields["contrasena_hash"].help_text = (
                "Si no deseas cambiar la contraseña, deja este campo vacío."
            )
        else:
            self.fields["contrasena_hash"].help_text = (
                "Ingresa una contraseña segura para el nuevo usuario."
            )

        self.fields["area_atencion"] = forms.ModelChoiceField(
            queryset=AreaAtencion.objects.filter(
                estado_area=True
            ).order_by("nombre_area"),
            label="Área de atención",
            required=False,
            empty_label="Seleccione un área",
            help_text="Obligatoria para coordinadores y profesionales.",
        )

        self.fields["tipo_solicitante"].required = False
        self.fields["tipo_solicitante"].help_text = (
            "Completar solamente si el rol es Solicitante."
        )

        if self.instance.pk:
            if self.instance.area_coordinacion_id:
                self.fields["area_atencion"].initial = (
                    self.instance.area_coordinacion_id
                )
            else:
                profesional = getattr(
                    self.instance, "profesional", None
                )

                if profesional:
                    self.fields["area_atencion"].initial = (
                        profesional.area_id
                    )

    def clean(self):
        datos = super().clean()
        rol = datos.get("rol")
        area = datos.get("area_atencion")

        if rol:
            nombre = rol.nombre_rol.strip().lower()

            if nombre in ["coordinador de área", "profesional"]:
                if not area:
                    self.add_error(
                        "area_atencion",
                        "Debe seleccionar un área de atención."
                    )
            else:
                datos["area_atencion"] = None

            if nombre == "solicitante":
                if not datos.get("tipo_solicitante"):
                    self.add_error(
                        "tipo_solicitante",
                        "Debe indicar el tipo de solicitante."
                    )
            else:
                datos["tipo_solicitante"] = "No aplica"

        return datos

class PerfilUsuarioForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = [
            "nombres",
            "apellidos",
            "ciudad_residencia",
            "correo",
            "telefono",
        ]

        labels = {
            "nombres": "Nombres",
            "apellidos": "Apellidos",
            "ciudad_residencia": "Ciudad de residencia",
            "correo": "Correo electrónico",
            "telefono": "Número de teléfono",
        }
          
    def clean_telefono(self):
        return UsuarioForm.clean_telefono(self)  