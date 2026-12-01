from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from django_ratelimit.decorators import ratelimit
from .forms import LoginForm, RecuperacionForm, DesbloqueoForm
from .services import registrar_fallo_login, registrar_login_exitoso, desbloquear_cuenta, solicitar_recuperacion, cambiar_password_recuperacion
from django.contrib.auth.password_validation import validate_password

User = get_user_model()
def _ip(request): return request.META.get("REMOTE_ADDR")

@ratelimit(key="ip", rate="10/h", method="POST", block=True)
def login_view(request):
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["username"].lower().strip()
        user = authenticate(request, username=email, password=form.cleaned_data["password"])
        if user and not user.bloqueada and user.is_active:
            try:
                registrar_login_exitoso(user, _ip(request))
            except PermissionError:
                user = None
            if user:
                login(request, user)
                return redirect("home")
        else:
            registrar_fallo_login(email, _ip(request))
        messages.error(request, "No fue posible iniciar sesión. Verifica tus credenciales o contacta a un administrador.")
    return render(request, "accounts/login.html", {"form": form})

@login_required
def logout_view(request):
    if request.method != "POST": return HttpResponseForbidden()
    logout(request)
    return redirect("accounts:login")

def recuperar_view(request):
    form = RecuperacionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user, token = solicitar_recuperacion(form.cleaned_data["email"])
        if user:
            from django.urls import reverse
            from django.utils.http import urlsafe_base64_encode
            from django.utils.encoding import force_bytes
            link = request.build_absolute_uri(reverse("accounts:restablecer", args=[urlsafe_base64_encode(force_bytes(user.pk)), token]))
            from django.core.mail import send_mail
            send_mail("Recuperación de contraseña", f"Usa este enlace dentro de 30 minutos: {link}", None, [user.email])
        messages.success(request, "Si el correo está registrado, recibirás instrucciones para continuar.")
        return redirect("accounts:login")
    return render(request, "accounts/recuperar.html", {"form": form})

def restablecer_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid, is_active=True)
    except (ValueError, TypeError, OverflowError, User.DoesNotExist):
        user = None
    if not user or not default_token_generator.check_token(user, token):
        messages.error(request, "El enlace no es válido o expiró.")
        return redirect("accounts:recuperar")
    if request.method == "POST":
        password = request.POST.get("password", "")
        try:
            validate_password(password, user)
            cambiar_password_recuperacion(user, password)
            messages.success(request, "Contraseña actualizada. Si tu cuenta está bloqueada, solicita el desbloqueo al Administrador.")
            return redirect("accounts:login")
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
    return render(request, "accounts/restablecer.html")

@login_required
def desbloquear_view(request, pk):
    if not request.user.tiene_rol(User.Rol.ADMINISTRADOR): return HttpResponseForbidden()
    cuenta = get_object_or_404(User, pk=pk)
    form = DesbloqueoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            desbloquear_cuenta(actor=request.user, usuario_id=pk, motivo=form.cleaned_data["motivo"], ip=_ip(request))
            messages.success(request, "Cuenta desbloqueada.")
            return redirect("accounts:usuarios")
        except ValueError as exc: messages.error(request, str(exc))
    return render(request, "accounts/desbloquear.html", {"cuenta": cuenta, "form": form})

@login_required
def usuarios_view(request):
    if not request.user.tiene_rol(User.Rol.ADMINISTRADOR): return HttpResponseForbidden()
    return render(request, "accounts/usuarios.html", {"usuarios": User.objects.all()})
