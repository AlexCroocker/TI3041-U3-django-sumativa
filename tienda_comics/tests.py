from datetime import timedelta

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from .admin import ComicAdmin, ReservaAdmin
from .models import Comic, Editorial, Reserva


class RegistroYAutenticacionTests(TestCase):
    def setUp(self):
        self.datos_registro = {
            "username": "ana",
            "first_name": "Ana Pérez",
            "email": "ana@example.com",
            "password1": "UnaClaveSegura!482",
            "password2": "UnaClaveSegura!482",
        }

    def test_registro_crea_cuenta_con_email_y_autentica(self):
        response = self.client.post("/accounts/register/", self.datos_registro)

        self.assertRedirects(response, "/")
        usuario = get_user_model().objects.get(username="ana")
        self.assertEqual(usuario.first_name, "Ana Pérez")
        self.assertEqual(usuario.email, "ana@example.com")
        self.assertTrue(usuario.check_password(self.datos_registro["password1"]))
        self.assertContains(self.client.get("/"), "Ana Pérez")
        self.assertContains(self.client.get("/"), "Cerrar sesión")

    def test_email_no_se_puede_repetir_sin_distinguir_mayusculas(self):
        usuario = get_user_model().objects.create_user(
            username="existente",
            first_name="Usuario existente",
            email="ana@example.com",
            password="UnaClaveSegura!482",
        )
        self.datos_registro["email"] = usuario.email.upper()

        response = self.client.post("/accounts/register/", self.datos_registro)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ya existe una cuenta con este correo electrónico.")
        self.assertEqual(get_user_model().objects.filter(email__iexact=usuario.email).count(), 1)

    def test_no_permite_registro_sin_email_o_con_claves_distintas(self):
        datos_sin_email = {**self.datos_registro, "email": ""}
        respuesta_sin_email = self.client.post("/accounts/register/", datos_sin_email)
        self.assertIn("email", respuesta_sin_email.context["form"].errors)

        claves_distintas = {
            **self.datos_registro,
            "password2": "OtraClaveSegura!482",
        }
        respuesta_claves = self.client.post("/accounts/register/", claves_distintas)
        self.assertTrue(respuesta_claves.context["form"].errors.get("password2"))
        self.assertFalse(get_user_model().objects.filter(username="ana").exists())

    def test_inicio_y_cierre_de_sesion(self):
        get_user_model().objects.create_user(
            username="ana",
            first_name="Ana Pérez",
            email="ana@example.com",
            password="UnaClaveSegura!482",
        )

        login_response = self.client.post(
            "/accounts/login/",
            {"username": "ana", "password": "UnaClaveSegura!482"},
        )
        self.assertRedirects(login_response, "/")
        self.assertContains(self.client.get("/"), "Ana Pérez")

        logout_response = self.client.post("/accounts/logout/")
        self.assertRedirects(logout_response, "/")
        self.assertContains(self.client.get("/"), "Registrarse")

    def test_catalogo_y_detalle_siguen_siendo_publicos(self):
        response_catalogo = self.client.get("/")
        response_detalle_inexistente = self.client.get("/comics/999999/")

        self.assertEqual(response_catalogo.status_code, 200)
        self.assertContains(response_catalogo, "Iniciar sesión")
        self.assertContains(response_catalogo, "Registrarse")
        self.assertEqual(response_detalle_inexistente.status_code, 404)


class CatalogoYReservasTests(TestCase):
    def setUp(self):
        self.usuario = get_user_model().objects.create_user(
            username="cliente",
            first_name="Ana Pérez",
            email="ana@example.com",
            password="UnaClaveSegura!482",
        )
        self.editorial = Editorial.objects.create(nombre="Editorial de prueba")
        self.comic = Comic.objects.create(
            titulo="Aventura",
            editorial=self.editorial,
            portada="portadas/aventura.jpg",
            precio=5000,
            numero_tomo=1,
            stock=3,
        )
        self.reserva = Reserva.objects.create(
            usuario=self.usuario,
            comic=self.comic,
            nombre="Ana Pérez",
            correo="ana@example.com",
            rut="12.345.678-9",
            cantidad=1,
        )

    def test_registros_tienen_nombres_legibles(self):
        self.assertEqual(str(self.editorial), "Editorial de prueba")
        self.assertEqual(str(self.comic), "Aventura (tomo 1)")
        self.assertIn("Ana Pérez", str(self.reserva))

    def test_eliminar_editorial_elimina_comics_y_reservas(self):
        self.editorial.delete()

        self.assertFalse(Comic.objects.exists())
        self.assertFalse(Reserva.objects.exists())

    def test_eliminar_comic_elimina_sus_reservas(self):
        self.comic.delete()

        self.assertTrue(Editorial.objects.filter(pk=self.editorial.pk).exists())
        self.assertFalse(Reserva.objects.exists())

    def test_nombre_de_editorial_no_se_puede_repetir(self):
        editorial_duplicada = Editorial(nombre=self.editorial.nombre)

        with self.assertRaises(ValidationError):
            editorial_duplicada.full_clean()

    def test_reserva_debe_indicar_al_menos_un_ejemplar(self):
        reserva_sin_ejemplares = Reserva(
            comic=self.comic,
            nombre="Ana Pérez",
            correo="ana@example.com",
            rut="12.345.678-9",
            cantidad=0,
        )

        with self.assertRaises(ValidationError):
            reserva_sin_ejemplares.full_clean()

    def test_admin_formatea_precio_en_pesos_chilenos(self):
        comic_admin = ComicAdmin(Comic, admin.site)

        self.assertEqual(comic_admin.precio_formateado(self.comic), "$5.000")

    def test_admin_indica_si_el_comic_tiene_reservas(self):
        comic_admin = ComicAdmin(Comic, admin.site)
        comic_sin_reservas = Comic.objects.create(
            titulo="Sin reservas",
            editorial=self.editorial,
            portada="portadas/sin-reservas.jpg",
            precio=3000,
            numero_tomo=2,
        )

        self.assertTrue(comic_admin.tiene_reservas(self.comic))
        self.assertFalse(comic_admin.tiene_reservas(comic_sin_reservas))

    def test_admin_agrega_puntos_al_rut_sin_puntos(self):
        reserva_admin = ReservaAdmin(Reserva, admin.site)
        ejemplos = (
            ("2188945-1", "2.188.945-1"),
            ("21889451-1", "21.889.451-1"),
        )

        for rut, rut_esperado in ejemplos:
            with self.subTest(rut=rut):
                self.reserva.rut = rut
                self.assertEqual(reserva_admin.rut_formateado(self.reserva), rut_esperado)

    def test_admin_muestra_la_cuenta_asociada_a_la_reserva(self):
        self.assertIn("usuario", ReservaAdmin.list_display)


class CatalogoPublicoTests(TestCase):
    def setUp(self):
        self.usuario = get_user_model().objects.create_user(
            username="cliente",
            first_name="Ana Pérez",
            email="ana@example.com",
            password="UnaClaveSegura!482",
        )
        self.client.force_login(self.usuario)
        self.editorial = Editorial.objects.create(nombre="Editorial principal")
        self.otra_editorial = Editorial.objects.create(nombre="Otra editorial")
        self.comic = Comic.objects.create(
            titulo="Aventura espacial",
            editorial=self.editorial,
            portada="portadas/aventura-espacial.jpg",
            precio=12500,
            numero_tomo=2,
            tapa_dura=True,
            stock=4,
        )
        self.otro_comic = Comic.objects.create(
            titulo="Aventura medieval",
            editorial=self.otra_editorial,
            portada="portadas/aventura-medieval.jpg",
            precio=8000,
            numero_tomo=1,
            stock=2,
        )
        self.comic_no_disponible = Comic.objects.create(
            titulo="Edición agotada",
            editorial=self.editorial,
            portada="portadas/agotada.jpg",
            precio=3000,
            numero_tomo=1,
            stock=0,
            disponible_venta=False,
        )
        self.comic_no_disponible_con_stock = Comic.objects.create(
            titulo="Edición retirada",
            editorial=self.editorial,
            portada="portadas/retirada.jpg",
            precio=4000,
            numero_tomo=2,
            stock=2,
            disponible_venta=False,
        )

    def test_inicio_lista_solo_disponibles_y_formatea_precios_en_clp(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Aventura espacial")
        self.assertContains(response, "Editorial principal")
        self.assertContains(response, "$12.500")
        self.assertContains(response, "CLP")
        self.assertContains(response, "Edición agotada")
        self.assertContains(response, "Edición retirada")
        self.assertContains(response, "Agotado")
        self.assertContains(response, 'aria-label="Menú principal"')

    def test_busqueda_y_editorial_se_pueden_combinar(self):
        response = self.client.get(
            "/",
            {"q": "Aventura", "editorial": self.editorial.pk},
        )

        self.assertContains(response, "Aventura espacial")
        self.assertNotContains(response, "Aventura medieval")
        self.assertNotContains(response, "Edición agotada")

    def test_filtro_por_editorial_muestra_solo_sus_comics(self):
        response = self.client.get("/", {"editorial": self.otra_editorial.pk})

        self.assertContains(response, "Aventura medieval")
        self.assertNotContains(response, "Aventura espacial")

    def test_detalle_muestra_datos_del_comic_disponible(self):
        response = self.client.get(f"/comics/{self.comic.pk}/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Editorial principal")
        self.assertContains(response, "Número de tomo")
        self.assertContains(response, "$12.500")
        self.assertContains(response, "CLP")
        self.assertContains(response, "Tapa dura")
        self.assertContains(response, "Stock")

    def test_detalle_de_comic_inexistente_o_no_disponible_responde_404(self):
        for pk in (self.comic_no_disponible.pk, self.comic.pk + 100):
            with self.subTest(pk=pk):
                response = self.client.get(f"/comics/{pk}/")
                self.assertEqual(response.status_code, 404)

    def test_editorial_invalida_no_muestra_todos_los_comics(self):
        response = self.client.get("/", {"editorial": "no-es-un-id"})

        self.assertNotContains(response, "Aventura espacial")
        self.assertNotContains(response, "Aventura medieval")

    def test_reserva_valida_descuenta_stock_y_muestra_comprobante(self):
        comic = Comic.objects.create(
            titulo="Reserva prueba",
            editorial=self.editorial,
            portada="portadas/reserva-prueba.jpg",
            precio=7000,
            numero_tomo=3,
            stock=3,
        )

        response = self.client.post(
            f"/reserva/{comic.pk}/",
            {
                "nombre": "Nombre no confiable",
                "email": "otro@example.com",
                "rut": "12.345.678-5",
                "cantidad": 2,
            },
        )

        self.assertEqual(response.status_code, 302)
        comic.refresh_from_db()
        self.assertEqual(comic.stock, 1)
        self.assertEqual(Reserva.objects.filter(comic=comic).count(), 1)

        reserva = Reserva.objects.get(comic=comic)
        self.assertEqual(reserva.usuario, self.usuario)
        self.assertEqual(reserva.nombre, self.usuario.first_name)
        self.assertEqual(reserva.correo, self.usuario.email)
        comprobante = self.client.get(f"/reserva/comprobante/{reserva.codigo}/")
        self.assertEqual(comprobante.status_code, 200)
        self.assertContains(comprobante, reserva.codigo)
        self.assertContains(comprobante, "Ana Pérez")
        self.assertContains(comprobante, "$14.000")
        self.assertEqual(Reserva.objects.filter(comic=comic).count(), 1)

    def test_formulario_rechaza_rut_invalido_y_stock_insuficiente(self):
        comic = Comic.objects.create(
            titulo="Compra con error",
            editorial=self.editorial,
            portada="portadas/error.jpg",
            precio=5000,
            numero_tomo=4,
            stock=2,
        )

        invalid_rut = self.client.post(
            f"/reserva/{comic.pk}/",
            {
                "rut": "12.345.678-1",
                "cantidad": 1,
            },
        )
        self.assertContains(invalid_rut, "El RUT ingresado no es válido.")
        self.assertEqual(Reserva.objects.filter(comic=comic).count(), 0)

        stock_excedido = self.client.post(
            f"/reserva/{comic.pk}/",
            {
                "rut": "12.345.678-5",
                "cantidad": 3,
            },
        )
        self.assertContains(stock_excedido, "Solo quedan 2 ejemplar(es) disponibles.")
        self.assertEqual(Reserva.objects.filter(comic=comic).count(), 0)

    def test_comic_sin_stock_se_muestra_como_agotado_y_no_permite_reserva(self):
        comic = Comic.objects.create(
            titulo="Sin stock",
            editorial=self.editorial,
            portada="portadas/agotado.jpg",
            precio=4500,
            numero_tomo=5,
            stock=0,
        )

        response = self.client.get("/")
        self.assertContains(response, "Agotado")

        detail = self.client.get(f"/comics/{comic.pk}/")
        self.assertContains(detail, "Agotado")

        reserva = self.client.get(f"/reserva/{comic.pk}/")
        self.assertContains(reserva, "Este cómic está agotado")
        self.assertEqual(Reserva.objects.filter(comic=comic).count(), 0)

    def test_historial_muestra_reservas_y_enlaces_de_navegacion(self):
        reserva = Reserva.objects.create(
            usuario=self.usuario,
            comic=self.comic,
            nombre=self.usuario.first_name,
            correo=self.usuario.email,
            rut="12.345.678-5",
            cantidad=2,
        )

        response = self.client.get("/reservas/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Historial de reservas")
        self.assertContains(response, "Ana Pérez")
        self.assertContains(response, reserva.codigo)
        self.assertContains(response, "$25.000")
        self.assertContains(response, "Ver comprobante")
        self.assertContains(response, "Volver al catálogo")
        self.assertContains(response, 'href="/reservas/">Mis reservas</a>')

    def test_sin_sesion_reserva_redirige_a_login_y_retorna_al_comic(self):
        self.client.logout()
        reserva_url = f"/reserva/{self.comic.pk}/"

        response = self.client.get(reserva_url)

        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)
        self.assertIn(reserva_url, response.url)

        login_response = self.client.post(
            "/accounts/login/",
            {
                "username": "cliente",
                "password": "UnaClaveSegura!482",
                "next": reserva_url,
            },
        )

        self.assertRedirects(login_response, reserva_url)
        self.assertContains(self.client.get(reserva_url), "Reservar Aventura espacial")

    def test_formulario_reserva_solo_pide_rut_y_cantidad(self):
        response = self.client.get(f"/reserva/{self.comic.pk}/")

        self.assertEqual(set(response.context["form"].fields), {"rut", "cantidad"})
        self.assertNotContains(response, 'name="nombre"')
        self.assertNotContains(response, 'name="email"')

    def test_historial_y_comprobante_solo_muestran_reservas_propias(self):
        ahora = timezone.now()
        propia = Reserva.objects.create(
            usuario=self.usuario,
            comic=self.comic,
            nombre=self.usuario.first_name,
            correo=self.usuario.email,
            rut="12.345.678-5",
            cantidad=1,
            fecha_hora=ahora - timedelta(days=1),
        )
        reciente = Reserva.objects.create(
            usuario=self.usuario,
            comic=self.comic,
            nombre=self.usuario.first_name,
            correo=self.usuario.email,
            rut="12.345.678-5",
            cantidad=1,
            fecha_hora=ahora,
        )
        otra_persona = get_user_model().objects.create_user(
            username="otra",
            first_name="Carlos Rojas",
            email="carlos@example.com",
            password="OtraClaveSegura!482",
        )
        ajena = Reserva.objects.create(
            usuario=otra_persona,
            comic=self.comic,
            nombre=otra_persona.first_name,
            correo=otra_persona.email,
            rut="12.345.678-5",
            cantidad=1,
        )

        historial = self.client.get("/reservas/")
        self.assertContains(historial, propia.codigo)
        self.assertContains(historial, reciente.codigo)
        self.assertNotContains(historial, ajena.codigo)
        self.assertEqual(
            list(historial.context["reservas"].values_list("pk", flat=True)),
            [reciente.pk, propia.pk],
        )

        response_propio = self.client.get(f"/reserva/comprobante/{propia.codigo}/")
        self.assertEqual(response_propio.status_code, 200)
        response_ajeno = self.client.get(f"/reserva/comprobante/{ajena.codigo}/")
        self.assertEqual(response_ajeno.status_code, 404)


class ApiPublicaTests(TestCase):
    def setUp(self):
        self.editorial = Editorial.objects.create(nombre="Editorial principal")
        self.otra_editorial = Editorial.objects.create(nombre="Otra editorial")
        self.comic = Comic.objects.create(
            titulo="Batman: Año uno",
            editorial=self.editorial,
            portada="portadas/batman.webp",
            precio=12500,
            numero_tomo=1,
            stock=4,
        )
        self.comic_agotado = Comic.objects.create(
            titulo="Batman: El regreso",
            editorial=self.editorial,
            portada="portadas/batman.webp",
            precio=9000,
            numero_tomo=2,
            stock=0,
        )
        self.comic_otra_editorial = Comic.objects.create(
            titulo="Batman: Año dos",
            editorial=self.otra_editorial,
            portada="portadas/batman.webp",
            precio=8000,
            numero_tomo=2,
            stock=2,
        )
        self.comic_no_disponible = Comic.objects.create(
            titulo="Batman: Edición retirada",
            editorial=self.editorial,
            portada="portadas/batman.webp",
            precio=7000,
            numero_tomo=3,
            stock=2,
            disponible_venta=False,
        )

    def test_api_publica_editoriales_y_comics_disponibles_sin_autenticacion(self):
        editoriales = self.client.get("/api/editoriales/")
        comics = self.client.get("/api/comics/")

        self.assertEqual(editoriales.status_code, 200)
        self.assertEqual(
            editoriales.json(),
            [
                {"id": self.editorial.pk, "nombre": "Editorial principal"},
                {"id": self.otra_editorial.pk, "nombre": "Otra editorial"},
            ],
        )
        self.assertEqual(comics.status_code, 200)
        resultados = {comic["id"]: comic for comic in comics.json()}
        self.assertEqual(set(resultados), {
            self.comic.pk,
            self.comic_agotado.pk,
            self.comic_otra_editorial.pk,
        })
        self.assertEqual(
            resultados[self.comic.pk],
            {
                "id": self.comic.pk,
                "titulo": "Batman: Año uno",
                "editorial_nombre": "Editorial principal",
                "precio": "12500",
                "stock": 4,
                "agotado": False,
                "portada": "http://testserver/media/portadas/batman.webp",
            },
        )
        self.assertTrue(resultados[self.comic_agotado.pk]["agotado"])

    def test_busqueda_y_filtro_de_editorial_se_pueden_combinar(self):
        response = self.client.get(
            "/api/comics/",
            {"editorial": self.editorial.pk, "buscar": "batman"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            {comic["id"] for comic in response.json()},
            {self.comic.pk, self.comic_agotado.pk},
        )

    def test_detalle_solo_devuelve_comics_disponibles(self):
        response = self.client.get(f"/api/comics/{self.comic.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], self.comic.pk)

        for comic_id in (self.comic_no_disponible.pk, self.comic.pk + 100):
            with self.subTest(comic_id=comic_id):
                unavailable = self.client.get(f"/api/comics/{comic_id}/")
                self.assertEqual(unavailable.status_code, 404)

    def test_api_solo_lectura_rechaza_metodos_de_escritura(self):
        comic_detail = f"/api/comics/{self.comic.pk}/"
        editorial_detail = f"/api/editoriales/{self.editorial.pk}/"

        for url in ("/api/comics/", "/api/editoriales/"):
            with self.subTest(method="POST", url=url):
                self.assertEqual(self.client.post(url, {}).status_code, 405)

        for method in ("put", "patch", "delete"):
            with self.subTest(method=method, resource="comic"):
                response = getattr(self.client, method)(comic_detail, {})
                self.assertEqual(response.status_code, 405)
            with self.subTest(method=method, resource="editorial"):
                response = getattr(self.client, method)(editorial_detail, {})
                self.assertEqual(response.status_code, 405)
