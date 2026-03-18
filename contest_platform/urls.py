from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from accounts.views import DashboardView

class HomeView(TemplateView):
    template_name = "home.html"
    
    def get_context_data(self, **kwargs):
        from problems.models import Problem
        from django.contrib.auth.models import User
        from contests.models import Contest
        from django.utils import timezone
        
        ctx = super().get_context_data(**kwargs)
        ctx['problems_count'] = Problem.objects.count()
        ctx['users_count'] = User.objects.count()
        ctx['active_contests'] = Contest.objects.filter(start_time__lte=timezone.now(), end_time__gte=timezone.now())[:3]
        ctx['upcoming_contests_count'] = Contest.objects.filter(start_time__gt=timezone.now()).count()
        return ctx

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Home and Dashboard
    path('', HomeView.as_view(), name='home'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    
    # Apps
    path('accounts/', include('accounts.urls')),
    path('problems/', include('problems.urls')),
    path('contests/', include('contests.urls')),
    path('submissions/', include('submissions.urls')),
    path('leaderboard/', include('leaderboard.urls')),

    # Error Testing
    path('errors/404-test/', TemplateView.as_view(template_name="404.html"), name='404_test'),
]

handler404 = TemplateView.as_view(template_name="404.html")

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
