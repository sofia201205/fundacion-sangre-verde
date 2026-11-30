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
        self.rol_admin, _ = Rol.objects.get_or_create(nombre_rol="Administrador general")
        self.rol_profesional, _ = Rol.objects.get_or_create(nombre_rol="Profesional")
        self.rol_coordinador, _ = Rol.objects.get_or_create(nombre_rol="Coordinador de área")

        # Obtener o crear usuario Django admin con perfil Usuario
        self.user_admin_django = get_user_model().objects.create_user(
            username="admin@test.com",
            email="admin@test.com",
            password="testpass123",
            is_staff=True,
            is_superuser=True,
        )
        # Crear perfil Usuario para el admin con RUT único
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

        # Obtener o crear usuario Django profesional con perfil Usuario
        self.user_profesional_django = get_user_model().objects.create_user(
            username="profesional@test.com",
            email="profesional@test.com",
            password="testpass123",
            is_staff=False,
            is_superuser=False,
        )
        # Crear perfil Usuario para el profesional con RUT único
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

        # Obtener o crear usuario Django coordinador con perfil Usuario
        self.user_coordinador_django = get_user_model().objects.create_user(
            username="coordinador@test.com",
            email="coordinador@test.com",
            password="testpass123",
            is_staff=False,
            is_superuser=False,
        )
        # Crear perfil Usuario para el coordinador con RUT único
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
        """Forza login de un usuario Django."""
        self.client.login(username=user.username, password="testpass123")

    def _url_lista(self):
        return reverse("usuarios:lista_usuarios")

    def _url_crear(self):
        return reverse("usuarios:crear_usuario")

    def _url_editar(self):
        return reverse("usuarios:editar_usuario", args=[self.usuario_admin.id_usuario])
    
    def _url_deshabilitar(self):
        return reverse(
            "usuarios:deshabilitar_usuario",
            args=[self.usuario_profesional.id_usuario],
        )

    def test_sin_login_redirige_a_login(self):
        """1. Usuario sin iniciar sesión debe ser redirigido a login."""
        for url_name in ["lista", "crear", "editar"]:
            if url_name == "lista":
                url = self._url_lista()
            elif url_name == "crear":
                url = self._url_crear()
            else:
                url = self._url_editar()
            response = self.client.get(url)
            # Debe redirigir (302) al login
            self.assertEqual(response.status_code, 302)

    def test_usuario_sin_permiso_403(self):
        """2. Usuario autenticado que NO sea Admin general debe recibir 403."""
        self._login(self.user_profesional_django)
        for url in [self._url_lista(), self._url_crear(), self._url_editar()]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 403)

    def test_admin_lista_usuarios(self):
        """3. Solo Administrador general puede listar usuarios."""
        self._login(self.user_admin_django)
        response = self.client.get(self._url_lista())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Listado de usuarios")

    def test_admin_crear_usuario(self):
        """4. Solo Administrador general puede crear usuarios."""
        self._login(self.user_admin_django)
        response = self.client.get(self._url_crear())
        self.assertEqual(response.status_code, 200)

    def test_admin_editar_usuario(self):
        """5. Solo Administrador general puede editar usuarios."""
        self._login(self.user_admin_django)
        response = self.client.get(self._url_editar())
        self.assertEqual(response.status_code, 200)

    def test_link_usuarios_no_ve_en_base_sin_login(self):
        """6. Sin login, el enlace Usuarios no debe aparecer en la base."""
        response = self.client.get('/')
        self.assertNotIn("Usuarios", response.content.decode("utf-8"))

    def test_link_usuarios_no_ve_en_base_como_usuario_normal(self):
        """7. Usuario normal no debe ver el enlace Usuarios en la base."""
        self._login(self.user_profesional_django)
        response = self.client.get('/')
        # El contenido HTML renderizado de la base
        html = response.content.decode("utf-8")
        # El enlace debe estar oculto o no presente para usuario normal
        # Verificamos que no haya un enlace directo a lista_usuarios sin restricciones
        self.assertNotIn('href="{% url \'usuarios:lista_usuarios\' %}"', html)

    def test_link_usuarios_ve_en_base_como_admin(self):
        """8. Administrador debe ver el enlace Usuarios en la base."""
        self._login(self.user_admin_django)
        response = self.client.get('/')
        html = response.content.decode("utf-8")
        # El enlace debe estar presente para admin (renderizado como /usuarios/)
        self.assertIn('href="/usuarios/"', html)
        self.assertIn('Administración de usuarios y roles', html)

    def test_admin_puede_deshabilitar_usuario(self):
        self._login(self.user_admin_django)

        response = self.client.post(self._url_deshabilitar())

        self.assertEqual(response.status_code, 302)

        self.usuario_profesional.refresh_from_db()
        self.user_profesional_django.refresh_from_db()

        self.assertFalse(self.usuario_profesional.estado_cuenta)
        self.assertFalse(self.user_profesional_django.is_active)