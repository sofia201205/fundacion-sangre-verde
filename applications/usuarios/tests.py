from django.test import TestCase, Client, RequestFactory
from django.urls import reverse
from django.contrib.auth import get_user_model
from applications.usuarios.models import Usuario, Rol


class AccesoUsuariosTests(TestCase):
    """Pruebas de acceso al módulo Usuarios y roles."""

    def setUp(self):
        self.client = Client()
        self.factory = RequestFactory()

        # Crear roles
        self.rol_admin, _ = Rol.objects.get_or_create(
            nombre_rol="Administrador general"
        )
        self.rol_profesional, _ = Rol.objects.get_or_create(
            nombre_rol="Profesional"
        )
        self.rol_coordinador, _ = Rol.objects.get_or_create(
            nombre_rol="Coordinador de área"
        )

        # Crear administrador
        self.user_admin_django = get_user_model().objects.create_user(
            username="admin@test.com",
            email="admin@test.com",
            password="testpass123",
            is_staff=True,
            is_superuser=True,
        )

        self.usuario_admin, creado = Usuario.objects.get_or_create(
            correo="admin@test.com",
            defaults={
                "nombres": "Admin",
                "apellidos": "Test",
                "rol": self.rol_admin,
                "rut": "12345678-9",
                "tipo_solicitante": "admin",
            }
        )

        # Crear profesional
        self.user_profesional_django = get_user_model().objects.create_user(
            username="profesional@test.com",
            email="profesional@test.com",
            password="testpass123",
            is_staff=False,
            is_superuser=False,
        )

        self.usuario_profesional, creado = Usuario.objects.get_or_create(
            correo="profesional@test.com",
            defaults={
                "nombres": "Profesional",
                "apellidos": "Test",
                "rol": self.rol_profesional,
                "rut": "98765432-1",
                "tipo_solicitante": "profesional",
            }
        )

        # Crear coordinador
        self.user_coordinador_django = get_user_model().objects.create_user(
            username="coordinador@test.com",
            email="coordinador@test.com",
            password="testpass123",
            is_staff=False,
            is_superuser=False,
        )

        self.usuario_coordinador, creado = Usuario.objects.get_or_create(
            correo="coordinador@test.com",
            defaults={
                "nombres": "Coordinador",
                "apellidos": "Test",
                "rol": self.rol_coordinador,
                "rut": "55555555-5",
                "tipo_solicitante": "coordinador",
            }
        )

    def _login(self, user):
        """Forzar inicio de sesión de un usuario Django."""
        self.client.login(
            username=user.username,
            password="testpass123"
        )

    def _url_lista(self):
        return reverse("usuarios:lista_usuarios")

    def _url_crear(self):
        return reverse("usuarios:crear_usuario")

    def _url_editar(self):
        return reverse(
            "usuarios:editar_usuario",
            args=[self.usuario_admin.id_usuario]
        )

    def _url_deshabilitar(self):
        return reverse(
            "usuarios:deshabilitar_usuario",
            args=[self.usuario_profesional.id_usuario],
        )

    def test_sin_login_redirige_a_login(self):
        """1. Usuario sin sesión debe ser redirigido al login."""
        for url_name in ["lista", "crear", "editar"]:
            if url_name == "lista":
                url = self._url_lista()
            elif url_name == "crear":
                url = self._url_crear()
            else:
                url = self._url_editar()

            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)

    def test_usuario_sin_permiso_403(self):
        """2. Usuario que no sea administrador debe recibir 403."""
        self._login(self.user_profesional_django)

        for url in [
            self._url_lista(),
            self._url_crear(),
            self._url_editar()
        ]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 403)

    def test_admin_lista_usuarios(self):
        """3. Administrador general puede listar usuarios."""
        self._login(self.user_admin_django)
        response = self.client.get(self._url_lista())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Listado de usuarios")

    def test_admin_crear_usuario(self):
        """4. Administrador general puede acceder a crear usuarios."""
        self._login(self.user_admin_django)
        response = self.client.get(self._url_crear())

        self.assertEqual(response.status_code, 200)

    def test_admin_editar_usuario(self):
        """5. Administrador general puede acceder a editar usuarios."""
        self._login(self.user_admin_django)
        response = self.client.get(self._url_editar())

        self.assertEqual(response.status_code, 200)

    def test_link_usuarios_no_ve_en_base_sin_login(self):
        """6. Sin login, el enlace Usuarios no debe aparecer."""
        response = self.client.get('/')

        self.assertNotIn(
            "Usuarios",
            response.content.decode("utf-8")
        )

    def test_link_usuarios_no_ve_en_base_como_usuario_normal(self):
        """7. El profesional no debe ver el enlace Usuarios."""
        self._login(self.user_profesional_django)
        response = self.client.get('/')

        self.assertNotContains(response, 'href="/usuarios/"')

    def test_link_usuarios_ve_en_base_como_admin(self):
        """8. El administrador debe ver el enlace Usuarios."""
        self._login(self.user_admin_django)
        response = self.client.get('/')

        self.assertContains(response, 'href="/usuarios/"')
        self.assertContains(response, 'Administrar usuarios')

    def test_admin_puede_deshabilitar_usuario(self):
        """9. Administrador puede deshabilitar usuarios."""
        self._login(self.user_admin_django)

        response = self.client.post(self._url_deshabilitar())

        self.assertEqual(response.status_code, 302)

        self.usuario_profesional.refresh_from_db()
        self.user_profesional_django.refresh_from_db()

        self.assertFalse(self.usuario_profesional.estado_cuenta)
        self.assertFalse(self.user_profesional_django.is_active)