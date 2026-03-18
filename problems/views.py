# problems/views.py
from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q
from .models import Problem, Tag
from .forms import ProblemForm
from submissions.models import Submission
from accounts.mixins import SetterRequiredMixin, AdminRequiredMixin
from submissions.forms import SubmissionForm

class ProblemListView(ListView):
    model = Problem
    paginate_by = 20
    template_name = 'problems/list.html'
    context_object_name = 'problems'

    def get_queryset(self):
        qs = Problem.objects.select_related('author').prefetch_related('tags').filter(status='published')
        
        difficulty = self.request.GET.get('difficulty')
        if difficulty:
            qs = qs.filter(difficulty=difficulty)
            
        tag_slug = self.request.GET.get('tag')
        if tag_slug:
            qs = qs.filter(tags__slug=tag_slug)
            
        search = self.request.GET.get('search')
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(statement__icontains=search))
            
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['all_tags'] = Tag.objects.all()
        context['current_filters'] = {
            'difficulty': self.request.GET.get('difficulty', ''),
            'tag': self.request.GET.get('tag', ''),
            'search': self.request.GET.get('search', ''),
        }
        
        user = self.request.user
        if user.is_authenticated:
            # Set of problem IDs solved by user
            solved = Submission.objects.filter(user=user, verdict='AC').values_list('problem_id', flat=True)
            context['solved_problem_ids'] = set(solved)
        else:
            context['solved_problem_ids'] = set()
            
        return context

class ProblemDetailView(DetailView):
    model = Problem
    template_name = 'problems/detail.html'
    context_object_name = 'problem'

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if getattr(user, 'profile', None) and (user.profile.is_setter or user.profile.is_admin):
            return qs
        return qs.filter(status='published')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        problem = self.object
        
        if user.is_authenticated:
            submissions = Submission.objects.filter(user=user, problem=problem).order_by('-submitted_at')
            context['user_submissions'] = submissions[:5]
            context['has_solved'] = submissions.filter(verdict='AC').exists()
            context['submission_form'] = SubmissionForm()
        else:
            context['submission_form'] = None
            
        context['contest'] = self.request.GET.get('contest', '')
        
        related = Problem.objects.filter(tags__in=problem.tags.all(), status='published').exclude(id=problem.id).distinct()[:5]
        context['related_problems'] = related
        return context

class ProblemCreateView(SetterRequiredMixin, CreateView):
    form_class = ProblemForm
    template_name = 'problems/create.html'
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, "Problem created successfully!")
        return super().form_valid(form)
        
    def get_success_url(self):
        return reverse_lazy('problems:detail', kwargs={'slug': self.object.slug})

class ProblemEditView(SetterRequiredMixin, UpdateView):
    model = Problem
    form_class = ProblemForm
    template_name = 'problems/edit.html'

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if getattr(user, 'profile', None) and user.profile.is_admin:
            return qs
        return qs.filter(author=user)

    def form_valid(self, form):
        messages.success(self.request, "Problem updated successfully!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('problems:detail', kwargs={'slug': self.object.slug})

class ProblemDeleteView(AdminRequiredMixin, DeleteView):
    model = Problem
    success_url = reverse_lazy('problems:list')
    template_name = 'problems/delete_confirm.html'
