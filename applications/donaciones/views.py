from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from .models import AportanteMensual, RecordatorioAporte, ConfiguracionAportes

# MAR01: Registrar aportante mensual (RF25)
def registrar_aportante_mensual(request):
    if request.method == 'POST':
        nombres = request.POST.get('nombres', '').strip()
        apellidos = request.POST.get('apellidos', '').strip()
        correo = request.POST.get('correo', '').strip().lower()
        acepta_datos = request.POST.get('acepta_datos') == 'on'

        if not (nombres and apellidos and correo and acepta_datos):
            messages.error(request, 'Debes completar todos los campos y aceptar el tratamiento de datos.')
            return redirect('registrar_aportante_mensual')

        try:
            validate_email(correo)
        except ValidationError:
            messages.error(request, 'Ingresa un correo electrónico con formato válido.')
            return redirect('registrar_aportante_mensual')

        existente = AportanteMensual.objects.filter(correo=correo).first()
        if existente and existente.estado:
            messages.error(request, 'Este correo electrónico ya está registrado para recibir recordatorios.')
            return redirect('registrar_aportante_mensual')

        if existente and not existente.estado:
            existente.nombres = nombres
            existente.apellidos = apellidos
            existente.acepta_datos = True
            existente.estado = True
            existente.save()
        else:
            AportanteMensual.objects.create(
                nombres=nombres,
                apellidos=apellidos,
                correo=correo,
                acepta_datos=True,
                estado=True
            )

        messages.success(request, '¡Registro exitoso! Recibirás un recordatorio mensual con los datos bancarios.')
        return redirect('registrar_aportante_mensual')

    return render(request, 'donaciones/registro_mensual.html')

# MAR03: Dejar de recibir recordatorios mediante enlace (RF27)
def cancelar_recordatorio(request, token):
    aportante = get_object_or_404(AportanteMensual, token_cancelacion=token)
    if aportante.estado:
        aportante.estado = False
        aportante.save()
    return render(request, 'donaciones/cancelacion_confirmada.html', {'aportante': aportante})

# MAR02: Enviar recordatorios mensuales leyendo ConfiguracionAportes (RF26)
def ejecutar_envio_recordatorios_mensuales(dominio_base=None):
    config = ConfiguracionAportes.objects.order_by('-fecha_actualizacion', '-id').first()
    if not config:
        # No enviar recordatorios con datos provisionales si aún no hay configuración oficial
        return 0

    if not dominio_base:
        dominio_base = getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000')
    dominio_base = dominio_base.rstrip('/')

    bloque_banco = (
        f"Titular: {config.titular}\n"
        f"RUT: {config.rut}\n"
        f"Banco: {config.banco}\n"
        f"Tipo de Cuenta: {config.tipo_cuenta}\n"
        f"Número de Cuenta: {config.numero_cuenta}\n"
        f"Correo: {config.correo_contacto}"
    )

    ahora = timezone.now()
    aportantes_activos = AportanteMensual.objects.filter(estado=True)
    enviados = 0

    for aportante in aportantes_activos:
        # Evitar enviar más de un recordatorio exitoso en el mismo mes y año
        ya_enviado_este_mes = RecordatorioAporte.objects.filter(
            aportante=aportante,
            estado='Enviado',
            fecha_envio__year=ahora.year,
            fecha_envio__month=ahora.month,
        ).exists()
        if ya_enviado_este_mes:
            continue

        enlace_baja = f"{dominio_base}{reverse('cancelar_recordatorio', args=[aportante.token_cancelacion])}"
        cuerpo = (
            f"Hola {aportante.nombres},\n\n"
            "Muchas gracias por apoyar la labor de la Fundación Sangre Verde.\n"
            "Te compartimos nuestros datos bancarios oficiales para realizar tu aporte mensual:\n\n"
            f"{bloque_banco}\n\n"
            f"Si deseas dejar de recibir estos recordatorios, haz clic aquí: {enlace_baja}"
        )

        try:
            cantidad = send_mail(
                subject="Recordatorio de aporte mensual - Fundación Sangre Verde",
                message=cuerpo,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[aportante.correo],
                fail_silently=False,
            )
            if cantidad > 0:
                RecordatorioAporte.objects.create(aportante=aportante, mensaje=cuerpo, estado='Enviado')
                enviados += 1
            else:
                RecordatorioAporte.objects.create(aportante=aportante, mensaje=cuerpo, estado='Fallido')
        except Exception:
            RecordatorioAporte.objects.create(aportante=aportante, mensaje=cuerpo, estado='Fallido')

    return enviados


