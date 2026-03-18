# submissions/views.py
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import CreateView, DetailView, ListView
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.mixins import LoginRequiredMixin
from accounts.mixins import AdminRequiredMixin
from .models import Submission
from problems.models import Problem
from contests.models import Contest
from .forms import SubmissionForm
from .evaluator import evaluate_submission

class SubmitView(LoginRequiredMixin, CreateView):
    model = Submission
    form_class = SubmissionForm
    template_name = 'submissions/submit.html'

    def dispatch(self, request, *args, **kwargs):
        self.problem = get_object_or_404(Problem, slug=kwargs.get('problem_slug'))
        
        contest_slug = kwargs.get('contest_slug') or request.GET.get('contest')
        if contest_slug:
            self.contest = get_object_or_404(Contest, slug=contest_slug)
            
            has_rights = getattr(request.user, 'profile', None) and request.user.profile.is_admin
            if not self.contest.participants.filter(id=request.user.id).exists() and not has_rights:
                messages.error(request, "You are not participating in this contest.")
                return redirect('contests:detail', slug=contest_slug)
                
            if self.contest.status == 'ended':
                messages.error(request, "Contest has ended, no more submissions.")
                return redirect('contests:detail', slug=contest_slug)
        else:
            self.contest = None
            
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['problem'] = self.problem
        context['contest'] = self.contest
        return context

    def form_valid(self, form):
        submission = form.save(commit=False)
        submission.user = self.request.user
        submission.problem = self.problem
        submission.contest = self.contest
        submission.save()
        
        # Synchronous execution
        evaluate_submission(submission.id)
        
        submission.refresh_from_db()
        messages.success(self.request, f"Verdict: {submission.get_verdict_display()}")
        
        return redirect('submissions:detail', pk=submission.pk)

class SubmissionDetailView(LoginRequiredMixin, DetailView):
    model = Submission
    template_name = 'submissions/detail.html'
    context_object_name = 'submission'

    def get_object(self, queryset=None):
        sub = super().get_object(queryset)
        if sub.user != self.request.user and not (getattr(self.request.user, 'profile', None) and self.request.user.profile.is_admin):
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("You can only view your own submissions.")
        return sub

class SubmissionHistoryView(LoginRequiredMixin, ListView):
    model = Submission
    paginate_by = 20
    template_name = 'submissions/history.html'
    context_object_name = 'submissions'

    def get_queryset(self):
        qs = Submission.objects.select_related('problem', 'contest').filter(user=self.request.user).order_by('-submitted_at')
        
        verdict = self.request.GET.get('verdict')
        if verdict:
            qs = qs.filter(verdict=verdict)
            
        language = self.request.GET.get('language')
        if language:
            qs = qs.filter(language=language)
            
        problem_slug = self.request.GET.get('problem')
        if problem_slug:
            qs = qs.filter(problem__slug=problem_slug)
            
        return qs

class AllSubmissionsView(AdminRequiredMixin, ListView):
    model = Submission
    paginate_by = 20
    template_name = 'submissions/history.html'
    context_object_name = 'submissions'

    def get_queryset(self):
        qs = Submission.objects.select_related('user', 'problem', 'contest').order_by('-submitted_at')
        
        verdict = self.request.GET.get('verdict')
        if verdict:
            qs = qs.filter(verdict=verdict)
            
        language = self.request.GET.get('language')
        if language:
            qs = qs.filter(language=language)
            
        problem_slug = self.request.GET.get('problem')
        if problem_slug:
            qs = qs.filter(problem__slug=problem_slug)
            
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['is_all_submissions'] = True
        return ctx
