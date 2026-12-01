from django.contrib.auth.backends import ModelBackend
from .models import User
class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, email=None, **kwargs):
        address = (email or username or kwargs.get("email") or "").lower().strip()
        try: user = User.objects.get(email=address)
        except User.DoesNotExist: return None
        if user.bloqueada or not user.is_active: 
            # Verificar hash para evitar diferencias temporales obvias, sin conceder acceso.
            user.check_password(password or "")
            return None
        if user.check_password(password or "") and self.user_can_authenticate(user):
            return user
        return None
