from django.db import models

class InformacionInstitucional(models.Model):
    historia = models.TextField()
    mision = models.TextField()
    vision = models.TextField()
    valores = models.TextField()
    organigrama = models.TextField()
    areas_trabajo = models.TextField()

    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "Información institucional"