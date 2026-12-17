from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Publicacion


class InicioVisitanteTests(TestCase):
    def setUp(self):
        self.url = reverse("core:inicio")

    def test_muestra_las_secciones_del_inicio(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        for texto in [
            "En apoyo a quienes nos protegen",
            "Accesos directos",
            "Solicitud de apoyo",
            "Proceso de atención",
            "Asignación de profesional",
            "Apoyo psicológico",
            "Apoyo jurídico",
            "Apoyo económico",
            "Quiénes somos",
            "Súmate a nuestra causa",
        ]:
            self.assertContains(resp, texto)

    def test_enlaces_llevan_a_las_paginas_existentes(self):
        resp = self.client.get(self.url)
        for nombre in [
            "usuarios:registrar_cuenta",
            "solicitudes:ingresar",
            "core:informacion_institucional",
            "core:haz_tu_aporte",
            "presentar_postulacion",
            "lista_permutas",
        ]:
            self.assertContains(resp, reverse(nombre))

    def test_muestra_solo_noticias_publicadas_y_aprobadas(self):
        Publicacion.objects.create(titulo="Jornada publicada", contenido="Texto", estado="publicada",
                                   estado_revision="aprobada", fecha_publicacion=timezone.now())
        Publicacion.objects.create(titulo="Borrador interno", contenido="Texto", estado="borrador")
        Publicacion.objects.create(titulo="Pendiente de revisión", contenido="Texto", estado="publicada",
                                   estado_revision="pendiente")
        resp = self.client.get(self.url)
        self.assertContains(resp, "Jornada publicada")
        self.assertNotContains(resp, "Borrador interno")
        self.assertNotContains(resp, "Pendiente de revisión")

    def test_sin_noticias_no_muestra_la_seccion(self):
        self.assertNotContains(self.client.get(self.url), "Actividades y noticias")

    def test_como_maximo_tres_noticias(self):
        for n in range(5):
            Publicacion.objects.create(titulo=f"Noticia {n}", contenido="Texto", estado="publicada",
                                       estado_revision="aprobada", fecha_publicacion=timezone.now())
        self.assertEqual(len(self.client.get(self.url).context["publicaciones"]), 3)


    def test_portada_muestra_carrusel_con_pies_de_foto(self):
        resp = self.client.get(self.url)
        self.assertContains(resp, "pv-carrusel")
        self.assertContains(resp, '<figure class="pv-diapositiva', count=6)
        self.assertContains(resp, "<figcaption>", count=6)
        self.assertContains(resp, "Foto siguiente")

class InicioConSesionTests(TestCase):
    def test_con_sesion_mantiene_el_panel_y_no_muestra_la_portada(self):
        User.objects.create_user(username="persona", password="pass12345")
        self.client.login(username="persona", password="pass12345")
        resp = self.client.get(reverse("core:inicio"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Bienvenido")
        self.assertNotContains(resp, "En apoyo a quienes nos protegen")
