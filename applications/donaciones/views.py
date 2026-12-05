from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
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
def ejecutar_envio_recordatorios_mensuales(dominio_base="http://127.0.0.1:8000"):
    aportantes_activos = AportanteMensual.objects.filter(estado=True)
    config = ConfiguracionAportes.objects.first()

    if config:
        bloque_banco = (
            f"Titular: {config.titular}\n"
            f"RUT: {config.rut}\n"
            f"Banco: {config.banco}\n"
            f"Tipo de Cuenta: {config.tipo_cuenta}\n"
            f"Número de Cuenta: {config.numero_cuenta}\n"
            f"Correo: {config.correo_contacto}"
        )
    else:
        bloque_banco = (
            "Titular: Fundación Sangre Verde\n"
            "[Datos bancarios oficiales pendientes de configuración]"
        )

    enviados = 0
    for aportante in aportantes_activos:
        enlace_baja = f"{dominio_base}{reverse('cancelar_recordatorio', args=[aportante.token_cancelacion])}"
        cuerpo = (
            f"Hola {aportante.nombres},\n\n"
            "Muchas gracias por apoyar la labor de la Fundación Sangre Verde.\n"
            "Te compartimos nuestros datos bancarios oficiales para realizar tu aporte mensual:\n\n"
            f"{bloque_banco}\n\n"
            f"Si deseas dejar de recibir estos recordatorios, haz clic aquí: {enlace_baja}"
        )
        send_mail(
            subject="Recordatorio de aporte mensual - Fundación Sangre Verde",
            message=cuerpo,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[aportante.correo],
            fail_silently=True,
        )
        RecordatorioAporte.objects.create(aportante=aportante, mensaje=cuerpo, estado='Enviado')
        enviados += 1
    return enviados

