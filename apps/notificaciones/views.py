from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Notificacion
@login_required
def lista(request):
    return render(request,"notificaciones/lista.html",{"notificaciones":Notificacion.objects.filter(usuario=request.user)})
