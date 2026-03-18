# contests/views.py
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, View
from django.urls import reverse_lazy
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.mixins import LoginRequiredMixin
from accounts.mixins import AdminRequiredMixin
from .models import Contest, ContestProblem
from leaderboard.models import ContestRank
from submissions.models import Submission
from .forms import ContestForm, ContestProblemFormSet

class ContestListView(ListView):
    model = Contest
    paginate_by = 15
    template_name = 'contests/list.html'
    context_object_name = 'contests'

    def get_queryset(self):
        return Contest.objects.filter(is_public=True).prefetch_related('participants', 'problems').order_by('-start_time')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        qs = self.get_queryset()
        now = timezone.now()
        
        context['active_contests'] = qs.filter(start_time__lte=now, end_time__gt=now).order_by('end_time')
        context['upcoming_contests'] = qs.filter(start_time__gt=now).order_by('start_time')
        context['past_contests'] = qs.filter(end_time__lte=now).order_by('-end_time')
        
        user = self.request.user
        if user.is_authenticated:
            context['joined_contests'] = list(user.joined_contests.values_list('id', flat=True))
        else:
            context['joined_contests'] = []
            
        context['now'] = now
        return context

class ContestDetailView(DetailView):
    model = Contest
    template_name = 'contests/detail.html'
    context_object_name = 'contest'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        contest = self.object
        user = self.request.user
        now = timezone.now()
        
        if user.is_authenticated:
            context['is_participant'] = contest.participants.filter(id=user.id).exists()
            context['user_rank'] = ContestRank.objects.filter(user=user, contest=contest).first()
        else:
            context['is_participant'] = False
            context['user_rank'] = None
            
        context['participant_count'] = contest.participants.count()
        context['problems'] = ContestProblem.objects.filter(contest=contest).select_related('problem').order_by('order')
        
        if contest.status == 'upcoming':
            context['time_remaining_seconds'] = int((contest.start_time - now).total_seconds())
        elif contest.status == 'active':
            context['time_remaining_seconds'] = int((contest.end_time - now).total_seconds())
        else:
            context['time_remaining_seconds'] = 0
            
        return context

class ContestCreateView(AdminRequiredMixin, CreateView):
    model = Contest
    form_class = ContestForm
    template_name = 'contests/create.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = ContestProblemFormSet(self.request.POST)
        else:
            context['formset'] = ContestProblemFormSet()
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        
        if form.is_valid() and formset.is_valid():
            self.object = form.save(commit=False)
            self.object.created_by = self.request.user
            self.object.save()
            formset.instance = self.object
            formset.save()
            messages.success(self.request, "Contest created successfully!")
            return redirect('contests:detail', slug=self.object.slug)
        else:
            return self.render_to_response(self.get_context_data(form=form))

class ContestEditView(AdminRequiredMixin, UpdateView):
    model = Contest
    form_class = ContestForm
    template_name = 'contests/edit.html'

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if getattr(user, 'profile', None) and user.profile.is_admin:
            return qs
        return qs.filter(created_by=user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = ContestProblemFormSet(self.request.POST, instance=self.object)
        else:
            context['formset'] = ContestProblemFormSet(instance=self.object)
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        
        if form.is_valid() and formset.is_valid():
            self.object = form.save()
            formset.instance = self.object
            formset.save()
            messages.success(self.request, "Contest updated successfully!")
            return redirect('contests:detail', slug=self.object.slug)
        else:
            return self.render_to_response(self.get_context_data(form=form))

class ContestJoinView(LoginRequiredMixin, View):
    def post(self, request, slug, *args, **kwargs):
        contest = get_object_or_404(Contest, slug=slug)
        if contest.status == 'ended':
            messages.error(request, "Contest has ended.")
        elif contest.participants.filter(id=request.user.id).exists():
            messages.info(request, "Already registered.")
        else:
            contest.participants.add(request.user)
            ContestRank.objects.get_or_create(contest=contest, user=request.user)
            messages.success(request, f"Successfully joined {contest.title}!")
        return redirect('contests:detail', slug=slug)

class ContestLeaveView(LoginRequiredMixin, View):
    def post(self, request, slug, *args, **kwargs):
        contest = get_object_or_404(Contest, slug=slug)
        if contest.status == 'upcoming':
            contest.participants.remove(request.user)
            ContestRank.objects.filter(contest=contest, user=request.user).delete()
            messages.success(request, f"You have left {contest.title}.")
        else:
            messages.error(request, "You can only leave upcoming contests.")
        return redirect('contests:detail', slug=slug)

class ContestProblemsView(LoginRequiredMixin, DetailView):
    model = Contest
    template_name = 'contests/problems.html'
    context_object_name = 'contest'

    def dispatch(self, request, *args, **kwargs):
        contest = self.get_object()
        user = request.user
        is_participant = contest.participants.filter(id=user.id).exists()
        is_admin = getattr(user, 'profile', None) and user.profile.is_admin
        if not (is_participant or is_admin):
            messages.error(request, "You must be a participant or admin to view these problems.")
            return redirect('contests:detail', slug=contest.slug)
        if contest.status == 'upcoming' and not is_admin:
            messages.error(request, "Contest has not started yet.")
            return redirect('contests:detail', slug=contest.slug)
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        contest = self.object
        user = self.request.user
        
        cps = ContestProblem.objects.filter(contest=contest).select_related('problem').order_by('order')
        
        labels = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        problems_list = []
        
        for i, cp in enumerate(cps):
            label = labels[i] if i < len(labels) else str(i)
            subs = Submission.objects.filter(user=user, problem=cp.problem, contest=contest)
            if subs.filter(verdict='AC').exists():
                status = 'AC'
            elif subs.exists():
                status = 'attempted'
            else:
                status = 'unsolved'
                
            problems_list.append({
                'label': label,
                'problem': cp.problem,
                'points': cp.points,
                'status': status
            })
            
        context['problems_list'] = problems_list
        return context
