from django.db import migrations, models
from django.utils import timezone


def marcar_atenciones_pasadas(apps, schema_editor):
    """Las atenciones registradas antes de este cambio, con fecha anterior a hoy, quedan como realizadas."""
    Atencion = apps.get_model("solicitudes", "Atencion")
    Atencion.objects.filter(activa=True, fecha_atencion__lt=timezone.localdate()).update(realizada=True)


class Migration(migrations.Migration):

    dependencies = [
        ("solicitudes", "0012_disponibilidadprofesional"),
    ]

    operations = [
        migrations.AddField(
            model_name="atencion",
            name="realizada",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="atencion",
            name="fecha_confirmacion",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.RunPython(marcar_atenciones_pasadas, migrations.RunPython.noop),
    ]
