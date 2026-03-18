# leaderboard/views.py
from django.views.generic import DetailView, ListView
from django.utils import timezone
from accounts.models import UserProfile
from contests.models import Contest, ContestProblem
from leaderboard.models import ContestRank
from submissions.models import Submission

class ContestLeaderboardView(DetailView):
    model = Contest
    template_name = 'leaderboard/contest.html'
    context_object_name = 'contest'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        contest = self.object
        now = timezone.now()
        
        is_active = (contest.start_time <= now < contest.end_time)
        context['is_active'] = is_active
        
        if contest.status == 'upcoming':
            context['time_remaining_seconds'] = int((contest.start_time - now).total_seconds())
        elif contest.status == 'active':
            context['time_remaining_seconds'] = int((contest.end_time - now).total_seconds())
        else:
            context['time_remaining_seconds'] = 0
            
        rankings = ContestRank.objects.filter(contest=contest).select_related('user', 'user__userprofile').order_by('rank')
        context['rankings'] = rankings
        
        cps = list(ContestProblem.objects.filter(contest=contest).select_related('problem').order_by('order'))
        labels = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        for i, cp in enumerate(cps):
            cp.label = labels[i] if i < len(labels) else str(i)
        context['contest_problems'] = cps
        
        grid = {}
        all_subs = Submission.objects.filter(contest=contest).order_by('submitted_at')
        
        for sub in all_subs:
            uid = sub.user_id
            pid = sub.problem_id
            
            if uid not in grid:
                grid[uid] = {}
            if pid not in grid[uid]:
                grid[uid][pid] = {'solved': False, 'attempts': 0, 'time': 0}
                
            if grid[uid][pid]['solved']:
                continue
                
            if sub.verdict == 'AC':
                grid[uid][pid]['solved'] = True
                minutes = int((sub.submitted_at - contest.start_time).total_seconds() / 60)
                grid[uid][pid]['time'] = max(0, minutes)
            elif sub.verdict != 'CE':
                grid[uid][pid]['attempts'] += 1
                
        # Pass the grid dictionary down -> access using custom template tag or dictionary lookup helper. 
        # Wait, Django templates can't do dict lookup using variable keys easily without a custom tag or passing array instead of dict.
        # Let's map it firmly for the template context.
        # rankings is a queryset of logic. Let's pre-bundle the grid directly onto the ranking objects in Python!
        
        for r in rankings:
            u_grid = grid.get(r.user_id, {})
            # We want to iterate exactly over `cps` and pluck out the values
            r.problem_cells = []
            for cp in cps:
                cell = u_grid.get(cp.problem.id, {'solved': False, 'attempts': 0, 'time': 0})
                r.problem_cells.append(cell)
                
        user = self.request.user
        if user.is_authenticated:
            context['my_rank'] = rankings.filter(user=user).first()
            context['my_user_id'] = user.id
            
        return context

class GlobalLeaderboardView(ListView):
    model = UserProfile
    template_name = 'leaderboard/global.html'
    context_object_name = 'profiles'
    paginate_by = 50

    def get_queryset(self):
        qs = UserProfile.objects.select_related('user').order_by('-rating')
        search = self.request.GET.get('search')
        if search:
            qs = qs.filter(user__username__icontains=search)
        return qs
        
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        page_obj = ctx['page_obj']
        start_rank = (page_obj.number - 1) * page_obj.paginator.per_page
        
        ranked_profiles = []
        for idx, profile in enumerate(ctx['profiles']):
            ranked_profiles.append({
                'profile': profile,
                'rank': start_rank + idx + 1
            })
            
        ctx['ranked_profiles'] = ranked_profiles
        return ctx
