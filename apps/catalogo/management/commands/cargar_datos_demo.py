"""Carga datos de demostración en TODAS las tablas usando los servicios reales del sistema.

Así los estados, las notificaciones y la auditoría quedan coherentes, como si se hubieran
generado usando la aplicación. Requiere que ya exista un Administrador (createsuperuser).
Solo para desarrollo: todas las cuentas demo comparten la misma contraseña.
"""
from collections import Counter
from datetime import timedelta

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.test.utils import override_settings
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.services import crear_usuario, registrar_fallo_login, registrar_login_exitoso
from apps.auditoria.models import EventoAuditoria
from apps.catalogo.models import Ejemplar, Material
from apps.catalogo.services import gestionar_baja_ejemplar
from apps.configuracion.services import actualizar_parametros, obtener_parametros
from apps.multas.models import Multa, PagoMulta
from apps.multas.services import registrar_pago
from apps.notificaciones.models import Notificacion
from apps.prestamos.models import Prestamo
from apps.prestamos.services import actualizar_atrasos, crear_prestamo, devolver_prestamo, renovar_prestamo
from apps.reservas.models import Reserva
from apps.reservas.services import cancelar_reserva, crear_reserva, vencer_reservas

CLAVE_DEMO = "Demo-Biblioteca-2026!"
IP = "127.0.0.1"
BIBLIOTECARIA = ("bibliotecaria.demo@biblioteca.local", "Marcela Araya", "EMP-001", "99999999-9")
ESTUDIANTES = {  # clave: (correo, nombre, matrícula, RUT ficticio)
    "ana": ("ana.perez@alumnos.local", "Ana Pérez", "2026-0001", "11111111-1"),
    "benjamin": ("benjamin.soto@alumnos.local", "Benjamín Soto", "2026-0002", "22222222-2"),
    "camila": ("camila.rojas@alumnos.local", "Camila Rojas", "2026-0003", "33333333-3"),
    "diego": ("diego.fuentes@alumnos.local", "Diego Fuentes", "2026-0004", "44444444-4"),
    "elena": ("elena.castro@alumnos.local", "Elena Castro", "2026-0005", "55555555-5"),
    "felipe": ("felipe.munoz@alumnos.local", "Felipe Muñoz", "2026-0006", "66666666-6"),
    "gabriela": ("gabriela.nunez@alumnos.local", "Gabriela Núñez", "2026-0007", "77777777-7"),
    "hugo": ("hugo.vera@alumnos.local", "Hugo Vera", "2026-0008", "88888888-8"),
}


class Command(BaseCommand):
    help = "Carga usuarios, catálogo, préstamos, reservas, multas, notificaciones y auditoría de prueba."

    def handle(self, *args, **options):
        admin = (User.objects.filter(is_active=True, rol=User.Rol.ADMINISTRADOR).order_by("pk").first()
                 or User.objects.filter(is_active=True, is_superuser=True).order_by("pk").first())
        if not admin:
            raise CommandError("Primero crea tu administrador: manage.py createsuperuser")
        call_command("cargar_catalogo_demo")
        # Dummy: los correos de las notificaciones no se envían ni se imprimen. Todo ocurre en
        # una sola transacción: si algo falla, no queda nada a medias y se puede repetir.
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.dummy.DummyEmailBackend"):
            with transaction.atomic():
                self._cargar(admin)

    def _cargar(self, admin):
        hoy = timezone.localdate()

        # --- Parámetros de la biblioteca (con un día de cierre de ejemplo) ---
        if obtener_parametros().actualizado_por_id is None:
            actualizar_parametros(actor=admin, dias_prestamo=14, max_prestamos=3, max_renovaciones=1,
                                  dias_reserva=2, valor_multa_diaria=500,
                                  dias_atencion_cerrada="2026-12-25,2027-01-01")

        # --- Usuarios ---
        def usuario(correo, nombre, rol, rut, matricula=None, codigo=None, activo=True):
            return (User.objects.filter(email=correo).first()
                    or crear_usuario(actor=admin, email=correo, password=CLAVE_DEMO, nombre=nombre,
                                     rol=rol, rut=rut, matricula=matricula, codigo_empleado=codigo,
                                     is_active=activo))

        correo, nombre, codigo, rut = BIBLIOTECARIA
        biblio = usuario(correo, nombre, User.Rol.BIBLIOTECARIO, rut, codigo=codigo)
        est = {k: usuario(c, n, User.Rol.ESTUDIANTE, r, matricula=m, activo=(k != "hugo"))
               for k, (c, n, m, r) in ESTUDIANTES.items()}

        if Prestamo.objects.filter(estudiante__in=est.values()).exists():
            self.stdout.write("Los datos de demostración ya estaban cargados. No se repite nada.")
            return

        # --- Ayudas para armar las historias ---
        def libre(titulo):
            e = Ejemplar.objects.filter(material__titulo=titulo, estado=Ejemplar.Estado.DISPONIBLE
                                        ).order_by("identificador").first()
            if not e:
                raise CommandError(f"No hay ejemplar disponible de «{titulo}». ¿Cargaste el catálogo?")
            return e

        def fechas(p, prestado_hace, vence_en):
            # update() evita auto_now_add: sirve para simular préstamos de días anteriores.
            Prestamo.objects.filter(pk=p.pk).update(
                fecha_prestamo=timezone.now() - timedelta(days=prestado_hace),
                fecha_vencimiento=hoy + timedelta(days=vence_en))
            p.refresh_from_db()
            return p

        def prestar(estudiante, titulo, prestado_hace=1, vence_en=13):
            p = crear_prestamo(actor=biblio, estudiante_id=estudiante.pk, ejemplar_id=libre(titulo).pk)
            return fechas(p, prestado_hace, vence_en)

        def devolver(p, condicion="BUENA"):
            return devolver_prestamo(actor=biblio, prestamo_id=p.pk, condicion=condicion)

        ana, benjamin, camila, diego = est["ana"], est["benjamin"], est["camila"], est["diego"]
        elena, felipe, gabriela = est["elena"], est["felipe"], est["gabriela"]

        # --- Préstamos: activo, renovado, devuelto a tiempo, con multa pendiente y con multa pagada ---
        prestar(ana, "Clean Code", 6, 8)
        patrones = prestar(ana, "Design Patterns", 9, 5)
        renovar_prestamo(actor=ana, prestamo_id=patrones.pk)
        prestar(benjamin, "Python Crash Course", 3, 11)
        devolver(prestar(camila, "Cien años de soledad", 12, 2))
        devolver(prestar(diego, "Introduction to Algorithms", 24, -10))        # multa pendiente: 10 días
        atrasado_pagado = prestar(elena, "Operating System Concepts", 19, -5)
        devolver(atrasado_pagado)
        registrar_pago(actor=biblio, multa_id=Multa.objects.get(prestamo=atrasado_pagado).pk,
                       referencia="BOLETA-0001")
        devolver(prestar(elena, "Python Crash Course", 8, 6), condicion="REPARACION")  # ejemplar en reparación
        prestar(elena, "Computer Networking: A Top-Down Approach", 2, 12)
        prestar(felipe, "Database System Concepts", 17, -3)                    # quedará ATRASADO

        # --- Un ejemplar dado de baja ---
        baja = Ejemplar.objects.filter(material__titulo="Operating System Concepts",
                                       estado=Ejemplar.Estado.DISPONIBLE).order_by("-identificador").first()
        gestionar_baja_ejemplar(actor=biblio, ejemplar_id=baja.pk, motivo="Tapa y páginas deterioradas; no es reparable.")

        # --- Reservas FIFO sobre Don Quijote (un solo ejemplar): vencida -> convertida -> pendiente ---
        quijote = prestar(benjamin, "Don Quijote de la Mancha", 5, 9)
        material_id = quijote.ejemplar.material_id
        r_camila = crear_reserva(actor=camila, material_id=material_id)
        r_elena = crear_reserva(actor=elena, material_id=material_id)
        crear_reserva(actor=ana, material_id=material_id)                      # queda PENDIENTE
        devolver(quijote)                                                       # la reserva de Camila pasa a DISPONIBLE
        Reserva.objects.filter(pk=r_camila.pk).update(vence_en=timezone.now() - timedelta(hours=3))
        vencer_reservas()                                                       # Camila VENCIDA; sigue Elena
        r_elena.refresh_from_db()
        crear_prestamo(actor=biblio, estudiante_id=elena.pk, ejemplar_id=r_elena.ejemplar_id,
                       reserva_id=r_elena.pk)                                   # Elena CONVERTIDA en préstamo

        # --- Reservas sobre el Handbook (2 ejemplares prestados): cancelada y disponible ---
        titulo_web = "The Web Application Hacker's Handbook"
        prestar(ana, titulo_web, 2, 12)
        web_benjamin = prestar(benjamin, titulo_web, 4, 10)
        web_id = web_benjamin.ejemplar.material_id
        r_cancelada = crear_reserva(actor=camila, material_id=web_id)
        crear_reserva(actor=felipe, material_id=web_id)
        cancelar_reserva(actor=camila, reserva_id=r_cancelada.pk)               # CANCELADA
        devolver(web_benjamin)                                                  # la de Felipe pasa a DISPONIBLE

        # --- Atrasos: el préstamo de Felipe pasa a ATRASADO y genera multa + notificación ---
        actualizar_atrasos()

        # --- Notificaciones leídas y eventos de autenticación ---
        Notificacion.objects.filter(usuario__in=[ana, camila]).update(leida_en=timezone.now())
        registrar_fallo_login(ana.email, ip=IP)                                 # un fallo y luego un acceso correcto
        for u in (admin, biblio, ana, benjamin, camila, elena):
            registrar_login_exitoso(u, ip=IP)
        for _ in range(3):                                                      # tres fallos: cuenta BLOQUEADA
            registrar_fallo_login(gabriela.email, ip=IP)
        registrar_fallo_login("desconocido@alumnos.local", ip=IP)

        self._resumen()

    def _resumen(self):
        def contar(titulo, qs, campo="estado"):
            datos = ", ".join(f"{k}: {v}" for k, v in sorted(Counter(qs.values_list(campo, flat=True)).items()))
            self.stdout.write(f"  {titulo:<14} {datos}")

        self.stdout.write(self.style.SUCCESS("\nDatos de demostración cargados:"))
        self.stdout.write(f"  Materiales: {Material.objects.count()} | Ejemplares: {Ejemplar.objects.count()}")
        contar("Ejemplares", Ejemplar.objects.all())
        contar("Préstamos", Prestamo.objects.all())
        contar("Reservas", Reserva.objects.all())
        contar("Multas", Multa.objects.all())
        self.stdout.write(f"  Pagos: {PagoMulta.objects.count()} | Notificaciones: {Notificacion.objects.count()}"
                          f" | Eventos de auditoría: {EventoAuditoria.objects.count()}")
        self.stdout.write(self.style.WARNING(f"\nContraseña de TODAS las cuentas demo: {CLAVE_DEMO}"))
        self.stdout.write(f"  Bibliotecaria: {BIBLIOTECARIA[0]}")
        for correo, nombre, _m, _r in ESTUDIANTES.values():
            self.stdout.write(f"  Estudiante:    {correo}  ({nombre})")
        self.stdout.write("  Gabriela está BLOQUEADA y Hugo INACTIVO, para probar el desbloqueo y el control de cuentas.")
