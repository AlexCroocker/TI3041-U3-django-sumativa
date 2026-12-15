# Tienda de cómics

Aplicación Django para una tienda de cómics. Incluye catálogo público, panel de administración, cuentas de usuario, reservas con control de stock y una API REST protegida con JWT.

## Despliegue público

[https://xd269.pythonanywhere.com/](https://xd269.pythonanywhere.com/)

## Integrantes

- Fabian Calderon
- Alex Crooker Vasquez

## Tecnologías

- Python
- Django
- Django REST Framework
- SimpleJWT para autenticación JWT
- Pillow para imágenes
- WhiteNoise para archivos estáticos
- Gunicorn como servidor WSGI en plataformas compatibles
- SQLite en desarrollo

## Ejecutar en local

Desde la raíz del proyecto:

1. Crear un entorno virtual:

   ```bash
   python -m venv .venv
   ```

2. Activarlo:

   ```bash
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1

   # macOS o Linux
   source .venv/bin/activate
   ```

3. Instalar dependencias, aplicar migraciones e iniciar Django:

   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py runserver
   ```

   El catálogo estará en `http://127.0.0.1:8000/` y el panel en `http://127.0.0.1:8000/admin/`.

4. Ejecutar las pruebas automáticas:

   ```bash
   python manage.py test
   ```

### Variables de entorno

`.env.example` documenta las variables disponibles, pero el proyecto no carga archivos `.env` automáticamente. Configura las variables en el entorno de ejecución o en la plataforma de despliegue. En desarrollo, si no se indican, Django usa `DEBUG=True`, una clave aleatoria temporal y los hosts locales.

Para producción se deben configurar, como mínimo:

- `DJANGO_SECRET_KEY`: clave secreta única, configurada fuera del repositorio.
- `DJANGO_DEBUG=False`.
- `DJANGO_ALLOWED_HOSTS`: hosts permitidos, separados por comas; no usar `*`.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: orígenes completos con `https://`.

`DJANGO_DB_PATH` y `DJANGO_MEDIA_ROOT` permiten indicar las ubicaciones persistentes de SQLite y las portadas cuando la plataforma las proporcione. Sus valores predeterminados locales son `db.sqlite3` y `media/`.

## Usuarios de prueba

Estos datos de cuenta fueron proporcionados para el entorno de evaluación. Las contraseñas corresponden a credenciales de prueba y deben cambiarse si el proyecto se publica en un entorno real.

| Usuario | Contraseña | Grupo | Staff | Superusuario |
|---|---|---|---|---|
| `admin` | Inacap.2026 | Ninguno | Sí | Sí |
| `tienda` | Inacap.2026 | Tienda | Sí | No |
| `cliente1` | Inacap.2026 | Ninguno | No | No |
| `cliente2` | Inacap.2026 | Ninguno | No | No |

## Rutas web principales

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Catálogo de cómics |
| GET | `/comics/<int:pk>/` | Detalle de un cómic disponible |
| GET, POST | `/accounts/register/` | Registro de cuenta |
| GET, POST | `/accounts/login/` | Inicio de sesión |
| POST | `/accounts/logout/` | Cierre de sesión |
| GET, POST | `/reserva/<int:id_comic>/` | Formulario y creación de una reserva |
| GET | `/reservas/` | Historial de reservas del usuario |
| GET | `/reserva/comprobante/<uuid:codigo>/` | Comprobante de reserva propio |
| GET | `/admin/` | Panel de administración |

## API REST

La API está montada bajo `/api/`. En los ejemplos, reemplaza los identificadores por valores existentes y `<access_token>` / `<refresh_token>` por los tokens recibidos. Los ejemplos usan la URL pública indicada arriba.

```bash
BASE_URL="https://xd269.pythonanywhere.com"
ACCESS_TOKEN="<access_token>"
```

| Método | Ruta | ¿Requiere token? | Descripción | Ejemplo de petición con curl |
|---|---|---|---|---|
| GET | `/api/` | Sí | Índice del router de la API. | `curl -H "Authorization: Bearer $ACCESS_TOKEN" "$BASE_URL/api/"` |
| GET | `/api/editoriales/` | No | Lista editoriales (`id`, `nombre`). | `curl "$BASE_URL/api/editoriales/"` |
| GET | `/api/editoriales/<pk>/` | No | Consulta una editorial. | `curl "$BASE_URL/api/editoriales/1/"` |
| GET | `/api/comics/` | No | Lista cómics disponibles. Acepta filtros `editorial` y `buscar`. | `curl -G "$BASE_URL/api/comics/" --data-urlencode "editorial=1" --data-urlencode "buscar=batman"` |
| GET | `/api/comics/<pk>/` | No | Consulta un cómic disponible. La respuesta incluye editorial, precio, stock, portada y si está agotado. | `curl "$BASE_URL/api/comics/1/"` |
| POST | `/api/token/` | Credenciales de usuario | Obtiene tokens `access` y `refresh`. | `curl -X POST "$BASE_URL/api/token/" -H "Content-Type: application/json" -d '{"username":"<usuario>","password":"<contrasena>"}'` |
| POST | `/api/token/refresh/` | Token `refresh` | Obtiene un nuevo token de acceso. | `curl -X POST "$BASE_URL/api/token/refresh/" -H "Content-Type: application/json" -d '{"refresh":"<refresh_token>"}'` |
| GET | `/api/reservas/` | Sí, Bearer | Lista solo las reservas del usuario autenticado. | `curl -H "Authorization: Bearer $ACCESS_TOKEN" "$BASE_URL/api/reservas/"` |
| GET | `/api/reservas/<pk>/` | Sí, Bearer | Consulta una reserva propia; las reservas ajenas responden 404. | `curl -H "Authorization: Bearer $ACCESS_TOKEN" "$BASE_URL/api/reservas/1/"` |
| POST | `/api/reservas/` | Sí, Bearer | Crea una reserva y asigna automáticamente al usuario autenticado. | `curl -X POST "$BASE_URL/api/reservas/" -H "Authorization: Bearer $ACCESS_TOKEN" -H "Content-Type: application/json" -d '{"comic":1,"nombre":"Cliente de prueba","correo":"cliente@example.com","rut":"12.345.678-5","cantidad":1}'` |
| PATCH | `/api/comics/<pk>/` | Sí, Bearer y usuario staff | Modifica `stock` y/o `disponible_venta`. | `curl -X PATCH "$BASE_URL/api/comics/1/" -H "Authorization: Bearer $ACCESS_TOKEN" -H "Content-Type: application/json" -d '{"stock":5,"disponible_venta":true}'` |

Las operaciones `DELETE` no están implementadas y, al superar la autenticación y permisos de la ruta, responden `405 Method Not Allowed`. En rutas privadas, una petición sin token puede responder `401 Unauthorized` antes de comprobar el método. Las reservas tampoco permiten `PUT` ni `PATCH`. Para modificar cómics, la cuenta debe tener `is_staff=True`; pertenecer al grupo `Tienda` por sí solo no concede ese permiso.

La creación de reservas acepta `comic`, `nombre`, `correo`, `rut` y `cantidad`. `nombre` y `correo` son opcionales; si se omiten, se usan los datos del usuario autenticado. El propietario no se acepta desde el JSON: se asigna a partir del token.

## Reglas de negocio

- La cantidad de una reserva debe estar entre 1 y 3 ejemplares.
- El RUT se valida con el algoritmo de verificación chileno.
- Se comprueba el stock al crear la reserva y se descuenta dentro de una transacción.
- No se puede reservar un cómic agotado ni uno marcado como no disponible para la venta.
- La respuesta de cómics indica si el stock está agotado. Los cómics no disponibles no aparecen en las consultas de usuarios no staff.
- Cada reserva tiene un código UUID usado en el comprobante web.
- El comprobante solo se muestra a su propietario; si otro usuario intenta consultarlo, recibe 404.

## Despliegue en PythonAnywhere

1. Configura las variables de entorno de producción indicadas en la sección local. Define el dominio asignado en `DJANGO_ALLOWED_HOSTS` y su origen HTTPS en `DJANGO_CSRF_TRUSTED_ORIGINS`; no uses dominios de ejemplo.
2. Mantén `DJANGO_DEBUG=False` y genera una `DJANGO_SECRET_KEY` distinta de cualquier valor de desarrollo. Con `DEBUG=False`, la aplicación activa la redirección HTTPS y las cookies seguras.
3. Instala `requirements.txt`, aplica `python manage.py migrate` y ejecuta `python manage.py collectstatic`.
4. Configura la aplicación WSGI de PythonAnywhere para cargar `config.wsgi:application`.
5. En la configuración de archivos estáticos de PythonAnywhere, mapea `/static/` al directorio `STATIC_ROOT` generado por `collectstatic`. WhiteNoise también está configurado para servir estáticos.
6. Mapea `/media/` a `MEDIA_ROOT` para que las portadas subidas se puedan servir. A diferencia de los estáticos, los archivos de `media/` son datos de usuario: conserva esa carpeta en almacenamiento persistente y respáldala junto con la base SQLite.

No se incluyen rutas absolutas del servidor porque dependen de la ubicación asignada por PythonAnywhere. Si el proxy TLS requiere una configuración de cabecera HTTPS, complétala según la configuración real del proveedor. HSTS permanece desactivado hasta verificar el HTTPS del dominio final.
