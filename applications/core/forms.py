from django import forms

from .models import InformacionInstitucional


class InformacionInstitucionalForm(forms.ModelForm):
    class Meta:
        model = InformacionInstitucional
        fields = [
            "historia",
            "mision",
            "vision",
            "valores",
            "organigrama",
            "areas_trabajo",
        ]

        labels = {
            "historia": "Historia",
            "mision": "Misión",
            "vision": "Visión",
            "valores": "Valores",
            "organigrama": "Organigrama",
            "areas_trabajo": "Áreas de trabajo",
        }

        widgets = {
            "historia": forms.Textarea(attrs={"rows": 4}),
            "mision": forms.Textarea(attrs={"rows": 4}),
            "vision": forms.Textarea(attrs={"rows": 4}),
            "valores": forms.Textarea(attrs={"rows": 4}),
            "organigrama": forms.Textarea(attrs={"rows": 4}),
            "areas_trabajo": forms.Textarea(attrs={"rows": 4}),
        }