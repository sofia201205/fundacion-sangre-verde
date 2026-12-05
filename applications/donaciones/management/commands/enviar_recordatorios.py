from django.core.management.base import BaseCommand
from applications.donaciones.views import ejecutar_envio_recordatorios_mensuales

class Command(BaseCommand):
    help = 'Envía recordatorios mensuales a los aportantes activos'

    def handle(self, *args, **kwargs):
        total = ejecutar_envio_recordatorios_mensuales()
        self.stdout.write(self.style.SUCCESS(f'Se enviaron {total} recordatorios correctamente.'))
