from django.core.management.base import BaseCommand
from apps.reservas.services import vencer_reservas
class Command(BaseCommand):
    help="Vence reservas y reasigna ejemplares respetando FIFO."
    def handle(self,*args,**options):
        cantidad=vencer_reservas()
        self.stdout.write(self.style.SUCCESS(f"Reservas vencidas: {cantidad}"))
