from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):

    dependencies = [
        ("solicitudes", "0010_vincular_solicitud_atencion"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.RenameField(
                    model_name="revisionsolicitud",
                    old_name="fecha_revision",
                    new_name="fecha_evaluacion",
                ),
                migrations.AlterField(
                    model_name="revisionsolicitud",
                    name="fecha_evaluacion",
                    field=models.DateTimeField(
                        auto_now_add=True,
                        db_column="fecha_revision",
                    ),
                ),
            ],
        ),
        migrations.AlterField(
            model_name="revisionsolicitud",
            name="resultado",
            field=models.CharField(
                max_length=20,
                choices=[
                    ("aprobada", "Aprobada"),
                    ("rechazada", "Rechazada"),
                ],
            ),
        ),
        migrations.AlterField(
            model_name="revisionsolicitud",
            name="revisado_por",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="solicitudes_revision_evaluador",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]