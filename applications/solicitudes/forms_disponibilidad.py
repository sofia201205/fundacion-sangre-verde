from django import forms

from .models import DisponibilidadProfesional


class DisponibilidadForm(forms.ModelForm):
    """Formulario para que el profesional agregue un bloque de disponibilidad semanal."""

    class Meta:
        model = DisponibilidadProfesional
        fields = ["dia_semana", "hora_inicio", "hora_fin", "duracion_minutos"]
        labels = {
            "dia_semana": "Día de la semana",
            "hora_inicio": "Desde",
            "hora_fin": "Hasta",
            "duracion_minutos": "Duración de cada atención",
        }
        widgets = {
            "hora_inicio": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "hora_fin": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        }
        error_messages = {
            "dia_semana": {"required": "Selecciona un día."},
            "hora_inicio": {"required": "Indica la hora de inicio.", "invalid": "Ingresa una hora válida."},
            "hora_fin": {"required": "Indica la hora de término.", "invalid": "Ingresa una hora válida."},
        }

    def __init__(self, *args, profesional=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.profesional = profesional
        self.fields["dia_semana"].choices = [("", "Selecciona un día")] + list(
            DisponibilidadProfesional.DiaSemana.choices
        )

    def clean(self):
        datos = super().clean()
        dia = datos.get("dia_semana")
        inicio = datos.get("hora_inicio")
        fin = datos.get("hora_fin")
        duracion = datos.get("duracion_minutos")

        if inicio is None or fin is None or dia is None:
            return datos

        if fin <= inicio:
            raise forms.ValidationError("La hora de término debe ser posterior a la hora de inicio.")

        minutos = (fin.hour * 60 + fin.minute) - (inicio.hour * 60 + inicio.minute)
        if duracion and minutos < duracion:
            raise forms.ValidationError(
                "El horario es más corto que la duración de una atención. Amplía el horario o elige una duración menor."
            )

        if self.profesional is not None:
            choques = DisponibilidadProfesional.objects.filter(
                profesional=self.profesional,
                dia_semana=dia,
                activa=True,
                hora_inicio__lt=fin,
                hora_fin__gt=inicio,
            )
            if self.instance.pk:
                choques = choques.exclude(pk=self.instance.pk)
            if choques.exists():
                raise forms.ValidationError(
                    "Este horario se cruza con otro que ya registraste para ese día."
                )

        return datos
