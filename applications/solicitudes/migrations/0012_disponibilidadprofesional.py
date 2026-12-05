
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("solicitudes", "0011_ajustar_revision"),
        ("usuarios", "0006_cargar_rol_solicitante"),
    ]

    operations = [
        migrations.CreateModel(
            name="DisponibilidadProfesional",
            fields=[
                (
                    "id_disponibilidad",
                    models.AutoField(primary_key=True, serialize=False),
                ),
                (
                    "dia_semana",
                    models.PositiveSmallIntegerField(
                        choices=[
                            (0, "Lunes"),
                            (1, "Martes"),
                            (2, "Miércoles"),
                            (3, "Jueves"),
                            (4, "Viernes"),
                            (5, "Sábado"),
                            (6, "Domingo"),
                        ]
                    ),
                ),
                ("hora_inicio", models.TimeField()),
                ("hora_fin", models.TimeField()),
                (
                    "duracion_minutos",
                    models.PositiveSmallIntegerField(
                        choices=[
                            (30, "30 minutos"),
                            (45, "45 minutos"),
                            (60, "1 hora"),
                        ],
                        default=60,
                    ),
                ),
                ("activa", models.BooleanField(default=True)),
                (
                    "profesional",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="disponibilidades",
                        to="usuarios.usuario",
                    ),
                ),
            ],
            options={
                "ordering": ["dia_semana", "hora_inicio"],
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(("hora_fin__gt", models.F("hora_inicio"))),
                        name="disponibilidad_fin_mayor_inicio",
                    )
                ],
            },
        ),
    ]
