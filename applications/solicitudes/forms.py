from django import forms

from .models import Atencion, Beneficiario


class AtencionForm(forms.ModelForm):
    class Meta:
        model = Atencion
        fields = ["fecha_atencion", "hora_atencion", "beneficiario", "tipo_atencion"]
        labels = {
            "fecha_atencion": "Fecha",
            "hora_atencion": "Hora",
            "beneficiario": "Persona atendida",
            "tipo_atencion": "Tipo de atención",
        }
        widgets = {
            "fecha_atencion": forms.DateInput(attrs={"type": "date"}),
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