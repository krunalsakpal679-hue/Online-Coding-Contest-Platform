# accounts/mixins.py
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied

class AdminRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if getattr(request.user, 'profile', None) and not request.user.profile.is_admin:
            raise PermissionDenied("You must be an administrator to access this page.")
        return super().dispatch(request, *args, **kwargs)

class SetterRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if getattr(request.user, 'profile', None) and not request.user.profile.is_setter:
            raise PermissionDenied("You must be a problem setter to access this page.")
        return super().dispatch(request, *args, **kwargs)

class ContestantRequiredMixin(LoginRequiredMixin):
    pass
