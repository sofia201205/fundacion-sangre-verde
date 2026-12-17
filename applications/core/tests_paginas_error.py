from django.template.loader import render_to_string
from django.test import TestCase


class PaginasErrorEspanolTests(TestCase):
    def test_pagina_inexistente_muestra_404_en_espanol(self):
        respuesta = self.client.get("/pagina-que-no-existe/")
        self.assertEqual(respuesta.status_code, 404)
        self.assertContains(respuesta, "Página no encontrada", status_code=404)
        self.assertContains(respuesta, "Volver al inicio", status_code=404)
        self.assertNotContains(respuesta, "The requested resource", status_code=404)

    def test_plantilla_500_en_espanol_sin_contexto(self):
        html = render_to_string("500.html")
        self.assertIn("Ocurrió un problema", html)
        self.assertIn("Error 500", html)