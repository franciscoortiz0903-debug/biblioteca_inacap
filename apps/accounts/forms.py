from django import forms
from django.contrib.auth import password_validation
from .models import User

class LoginForm(forms.Form):
    username = forms.EmailField(label="Correo electrónico")
    password = forms.CharField(label="Contraseña", widget=forms.PasswordInput)

class RecuperacionForm(forms.Form):
    email = forms.EmailField(label="Correo electrónico")

class DesbloqueoForm(forms.Form):
    motivo = forms.CharField(label="Motivo del desbloqueo", widget=forms.Textarea, min_length=10)

class AltaUsuarioForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label="Contraseña")
    class Meta:
        model = User
        fields = ["email","nombre","rol","rut_cifrado","matricula","codigo_empleado","is_active","password"]
    def clean_password(self):
        value = self.cleaned_data["password"]
        password_validation.validate_password(value)
        return value
