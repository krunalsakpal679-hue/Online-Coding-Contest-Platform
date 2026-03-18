# accounts/views.py
from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import CreateView, DetailView, TemplateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import RegisterForm, LoginForm, ProfileUpdateForm, UserUpdateForm
from contests.models import Contest
from submissions.models import Submission
from leaderboard.models import ContestRank

class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('dashboard')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        user = form.instance
        login(self.request, user, backend='django.contrib.auth.backends.ModelBackend')
        messages.success(self.request, f"Welcome to CodeArena, {user.username}!")
        return response

class CustomLoginView(LoginView):
    form_class = LoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')
        if not remember_me:
            self.request.session.set_expiry(0)
        return super().form_valid(form)

class CustomLogoutView(LogoutView):
    next_page = '/'
    http_method_names = ['post', 'options']

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        messages.success(request, "You have been logged out.")
        return response

class ProfileView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'accounts/profile.html'
    context_object_name = 'profile_user'

    def get_object(self):
        return get_object_or_404(User, username=self.kwargs.get('username'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        
        context['recent_submissions'] = user.submissions.order_by('-submitted_at')[:10]
        context['contests'] = Contest.objects.filter(participants=user).distinct()
        context['problems_solved'] = Submission.objects.filter(user=user, verdict='AC').values('problem').distinct().count()
        context['is_own_profile'] = (self.request.user == user)
        return context

class EditProfileView(LoginRequiredMixin, View):
    template_name = 'accounts/edit_profile.html'
    
    def get(self, request, *args, **kwargs):
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=getattr(request.user, 'profile', None))
        return render(request, self.template_name, {
            'user_form': user_form,
            'profile_form': profile_form
        })

    def post(self, request, *args, **kwargs):
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=getattr(request.user, 'profile', None))
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile', username=request.user.username)
        
        return render(request, self.template_name, {
            'user_form': user_form,
            'profile_form': profile_form
        })

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        context['recent_submissions'] = user.submissions.order_by('-submitted_at')[:5]
        
        all_participating = list(Contest.objects.filter(participants=user).distinct())
        context['active_contests'] = [c for c in all_participating if c.status == 'active']
        
        all_upcoming = list(Contest.objects.filter(is_public=True).distinct())
        context['upcoming_contests'] = [c for c in all_upcoming if c.status == 'upcoming'][:3]
        
        context['problems_solved'] = Submission.objects.filter(user=user, verdict='AC').values('problem').distinct().count()
        context['total_submissions'] = user.submissions.count()
        context['user_rank'] = ContestRank.objects.filter(user=user).order_by('-contest__end_time')[:3]
        
        return context
