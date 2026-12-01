from django.core.management.base import BaseCommand
from apps.prestamos.services import actualizar_atrasos
class Command(BaseCommand):
    help="Actualiza préstamos vencidos y genera multas/notificaciones idempotentes."
    def handle(self,*args,**options):
        cantidad=actualizar_atrasos()
        self.stdout.write(self.style.SUCCESS(f"Préstamos actualizados: {cantidad}"))
