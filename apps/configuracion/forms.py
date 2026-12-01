from django import forms
from .models import ParametroBiblioteca
class ParametroForm(forms.ModelForm):
    class Meta:
        model=ParametroBiblioteca
        fields=["dias_prestamo","max_prestamos","max_renovaciones","dias_reserva","valor_multa_diaria","dias_atencion_cerrada"]
