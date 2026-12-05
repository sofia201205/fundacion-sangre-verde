from django import forms

from .models import DisponibilidadProfesional


class DisponibilidadForm(forms.Form):
    """Formulario para que el profesional agregue el mismo horario en uno o varios días."""

    dias = forms.TypedMultipleChoiceField(
        label="Días de atención",
        choices=DisponibilidadProfesional.DiaSemana.choices,
        coerce=int,
        widget=forms.CheckboxSelectMultiple,
        error_messages={"required": "Selecciona al menos un día."},
    )
    hora_inicio = forms.TimeField(
        label="Desde",
        widget=forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        error_messages={"required": "Indica la hora de inicio.", "invalid": "Ingresa una hora válida."},
    )
    hora_fin = forms.TimeField(
        label="Hasta",
        widget=forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        error_messages={"required": "Indica la hora de término.", "invalid": "Ingresa una hora válida."},
    )
    duracion_minutos = forms.TypedChoiceField(
        label="Duración de cada atención",
        choices=DisponibilidadProfesional.DuracionAtencion.choices,
        coerce=int,
        initial=DisponibilidadProfesional.DuracionAtencion.SESENTA,
    )

    def __init__(self, *args, profesional=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.profesional = profesional

    def clean(self):
        datos = super().clean()
        dias = datos.get("dias")
        inicio = datos.get("hora_inicio")
        fin = datos.get("hora_fin")
        duracion = datos.get("duracion_minutos")

        if not dias or inicio is None or fin is None:
            return datos

        if fin <= inicio:
            raise forms.ValidationError("La hora de término debe ser posterior a la hora de inicio.")

        minutos = (fin.hour * 60 + fin.minute) - (inicio.hour * 60 + inicio.minute)
        if duracion and minutos < duracion:
            raise forms.ValidationError(
                "El horario es más corto que la duración de una atención. Amplía el horario o elige una duración menor."
            )

        if self.profesional is not None:
            dias_con_cruce = sorted(
                set(
                    DisponibilidadProfesional.objects.filter(
                        profesional=self.profesional,
                        dia_semana__in=dias,
                        activa=True,
                        hora_inicio__lt=fin,
                        hora_fin__gt=inicio,
                    ).values_list("dia_semana", flat=True)
                )
            )
            if dias_con_cruce:
                nombres = ", ".join(
                    DisponibilidadProfesional.DiaSemana(d).label for d in dias_con_cruce
                )
                raise forms.ValidationError(
                    f"Este horario se cruza con otro que ya registraste para: {nombres}."
                )

        return datos

    def guardar(self, profesional):
        """Crea un horario por cada día seleccionado."""
        datos = self.cleaned_data
        return [
            DisponibilidadProfesional.objects.create(
                profesional=profesional,
                dia_semana=dia,
                hora_inicio=datos["hora_inicio"],
                hora_fin=datos["hora_fin"],
                duracion_minutos=datos["duracion_minutos"],
            )
            for dia in sorted(datos["dias"])
        ]
