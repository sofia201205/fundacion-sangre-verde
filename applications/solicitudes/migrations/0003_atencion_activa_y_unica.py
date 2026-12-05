import django.db.models
import django.db.models.deletion
from django.db import migrations, models


def conservar_activa_mas_reciente(apps, schema_editor):
    Atencion = apps.get_model("solicitudes", "Atencion")
    db_alias = schema_editor.connection.alias
    atenciones = (
        Atencion.objects.using(db_alias)
        .order_by("solicitud_id", "-fecha_atencion", "-hora_atencion", "-id_atencion")
        .iterator()
    )
    solicitudes_vistas = set()
    for atencion in atenciones:
        if atencion.solicitud_id in solicitudes_vistas:
            if atencion.activa:
                atencion.activa = False
                atencion.save(update_fields=["activa"])
        else:
            solicitudes_vistas.add(atencion.solicitud_id)
            if not atencion.activa:
                atencion.activa = True
                atencion.save(update_fields=["activa"])


class Migration(migrations.Migration):

    dependencies = [
        ("solicitudes", "0002_vinculoprofesional"),
        ("usuarios", "0004_cargar_roles_iniciales"),
    ]

    operations = [
        migrations.AddField(
            model_name="atencion",
            name="activa",
            field=models.BooleanField(default=True),
        ),
        migrations.RunPython(conservar_activa_mas_reciente, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="atencion",
            name="solicitud",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="atenciones",
                to="solicitudes.solicitudatencion",
            ),
        ),
        migrations.AddConstraint(
            model_name="atencion",
            constraint=models.UniqueConstraint(
                condition=models.Q(activa=True),
                fields=("solicitud",),
                name="uniq_atencion_activa_por_solicitud",
            ),
        ),
    ]