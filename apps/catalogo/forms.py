from django import forms
from .models import Material, Ejemplar
class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ["titulo","autores","isbn","editorial","anio_publicacion","categoria","materia","descripcion","activo"]
class EjemplarForm(forms.ModelForm):
    class Meta:
        model = Ejemplar
        fields = ["identificador","codigo_barras","material","ubicacion"]
