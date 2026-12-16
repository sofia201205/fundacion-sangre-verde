from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.test import TestCase
from django.templatetags.static import static
from django.urls import reverse


class EP03RevisionTests(TestCase):

    def test_pagina_inicial(self):
        respuesta = self.client.get("/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "core/inicio.html")
        self.assertTemplateUsed(respuesta, "base_sangre_verde.html")
        self.assertContains(
            respuesta,
            static("img/logo_sangre_verde.webp"),
        )

    def test_archivos_estaticos(self):
        self.assertIsNotNone(
            finders.find("img/logo_sangre_verde.webp")
        )
        self.assertIsNotNone(
            finders.find("css/admin_custom.css")
        )

    def test_admin_sin_autenticacion(self):
        respuesta = self.client.get(reverse("admin:index"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(
            respuesta.url.startswith(reverse("admin:login"))
        )
        respuesta = self.client.get(reverse("admin:login"))
        self.assertEqual(respuesta.status_code, 200)

    def test_admin_autorizado(self):
        usuario = get_user_model().objects.create_superuser(
            username="revision_ep03",
            email="revision@example.com",
            password="Clave-Ficticia-2026!",
        )
        self.client.force_login(usuario)
        respuesta = self.client.get(reverse("admin:index"))
        self.assertEqual(respuesta.status_code, 200)
