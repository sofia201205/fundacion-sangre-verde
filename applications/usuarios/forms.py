from django import forms
from django.contrib.auth.hashers import make_password
from .models import Usuario


class UsuarioForm(forms.ModelForm):
    contrasena_hash = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput,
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