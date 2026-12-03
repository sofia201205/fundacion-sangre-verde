from django import forms
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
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
            validate_password(contrasena)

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
                "Ingrese un RUT válido."
            )

        cuerpo = rut_limpio[:-1]
        dv_ingresado = rut_limpio[-1]

        if not cuerpo.isdigit():
            raise forms.ValidationError(
                "Ingrese un RUT válido."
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
                "El RUT ingresado no es válido."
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
                    "Ya existe un usuario registrado con este RUT."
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
                "El teléfono solo puede contener números."
            )

        if len(telefono_limpio) != 9:
            raise forms.ValidationError(
                "Ingrese un teléfono válido de 9 dígitos."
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
        ]
