from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("usuarios", "0004_cargar_roles_iniciales"),
    ]

    operations = [
        migrations.AddField(
            model_name="usuario",
            name="area_coordinacion",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="coordinadores",
                to="usuarios.areaatencion",
            ),
        ),
    ]