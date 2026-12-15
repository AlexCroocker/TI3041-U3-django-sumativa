Declaración de uso de IA

Se utilizó IA como apoyo para implementar y documentar los Datos del Sistema y
el catálogo público de cómics en Django.

Datos del Sistema:
- Editorial: registra al menos su nombre, que debe ser único.
- Cómic: registra título, editorial, imagen de portada, precio en pesos
  chilenos, número de tomo, si es tapa dura, stock de ejemplares y si está
  disponible para la venta.
- Reserva: pertenece a un cómic e indica nombre, correo y RUT de quien reserva,
  cantidad de ejemplares, fecha y hora, y un código único que la identifica.
- Al eliminar una editorial, se eliminan sus cómics y las reservas asociadas.
  Al eliminar un cómic, se eliminan sus reservas.
- Los registros tienen representaciones legibles en el panel de administración.

Catálogo público:
- La página de inicio muestra los cómics disponibles con portada, título,
  editorial y precio; los no disponibles no aparecen.
- Permite buscar por título, filtrar por editorial y combinar ambos filtros.
- Cada cómic disponible tiene una página de detalle con su portada y datos.
  Los cómics inexistentes o no disponibles responden con error 404.
- Las páginas comparten una plantilla base con menú y los precios se presentan
  en pesos chilenos (CLP).

Reserva pública y formulario

-La página de formulario en el botón de "Reservar cómic"
-Las validaciones de cada dato a rellenar
-Se puede reservar hasta 3 ejemplares
-El formulario listo sin tener que iniciar sesión
-el comprobante listo para ver los datos de la persona de quien la reserva
-el historial de reservas se ve visualmente
-cada vez que se haga reserva se descuenta el stock
-El catologo se muestran los comics Disponibles y Agotados

Cuentas de usuario en el sitio

-El catalogo se muestra los botones Iniciar sesión y registrarse
-Formulario de login y registro se ven visualmente y funcionan
-Las contraseñas no deben ser nada similar a ningun otro campo como(direccion de correo, nombre de usuario, etc ...)
-Al iniciar sesión aparece el catalogo con el nombre de usuario
-Al cerrar sesión vuelve a estar sin usuario y con los mismos botones iniciar sesión y registrarse

Reservas con Cuenta

-Para reservar un comic, primero se debe de Iniciar sesión
-Si alguien sin sesión intenta reservar, se le lleva a la página de inicio de sesión y, al entrar, vuelve al cómic que estaba viendo.
-Una vez que tiene sesión iniciado, En el formulario de Reservar comic: primero se rellena el nombre y correo, despues al siguiente: pide el RUT y la cantidad
-La persona de quien la reservo solo puede ver sus propios comprobantes
-Al intentar entrar al comprobante de otra cuenta, responde error 404
-Las reservas se asignan a una cuenta de prueba o se eliminan

## Taller final (Unidad 3)

- Herramienta de IA utilizada: GitHub Copilot.
- Se utilizó como apoyo para preparar la documentación del proyecto en
  `README.md`, trabajar en las plantillas y revisar `settings.py`, la
  configuración WSGI y aspectos de despliegue.
- El código Python sugerido o generado con IA fue revisado, comprendido y
  adaptado por el estudiante antes de incorporarlo al proyecto.