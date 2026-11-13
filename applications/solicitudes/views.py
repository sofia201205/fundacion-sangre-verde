from django.shortcuts import render

def solicitud_atencion(request):
    return render(request, 'solicitudes/solicitud_atencion.html')
