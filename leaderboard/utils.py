# leaderboard/utils.py
from django.utils import timezone
from submissions.models import Submission
from leaderboard.models import ContestRank
from contests.models import ContestProblem

def update_leaderboard(submission):
    if not submission.contest:
        return
        
    if submission.verdict == 'pending':
        return
        
    contest = submission.contest
    user = submission.user
    
    # 3. Get or create ContestRank
    rank_obj, _ = ContestRank.objects.get_or_create(contest=contest, user=user)
    
    # Fetch all submissions for this user in this contest ordered by time
    subs = Submission.objects.filter(contest=contest, user=user).order_by('submitted_at')
    
    # Map problems to their points and order using ContestProblem
    cps = ContestProblem.objects.filter(contest=contest)
    problem_points = {cp.problem.id: cp.points for cp in cps}
    
    solved_problems = set()
    total_score = 0
    total_penalty = 0
    last_ac_time = None
    
    # Track stats per problem -> {problem_id: {'wrong_count': 0, 'is_solved': False, 'ac_time': None}}
    p_stats = {}
    
    for sub in subs:
        pid = sub.problem.id
        if pid not in p_stats:
            p_stats[pid] = {'wrong_count': 0, 'is_solved': False, 'ac_time': None}
            
        if p_stats[pid]['is_solved']:
            continue
            
        if sub.verdict == 'AC':
            p_stats[pid]['is_solved'] = True
            p_stats[pid]['ac_time'] = sub.submitted_at
            
            # Score
            pts = problem_points.get(pid, 0)
            total_score += pts
            solved_problems.add(pid)
            
            # Penalty
            minutes_elapsed = int((sub.submitted_at - contest.start_time).total_seconds() / 60)
            minutes_elapsed = max(0, minutes_elapsed)
            problem_penalty = minutes_elapsed + (p_stats[pid]['wrong_count'] * 20)
            total_penalty += problem_penalty
            
            last_ac_time = sub.submitted_at
        elif sub.verdict != 'CE':
            p_stats[pid]['wrong_count'] += 1
            
    # 6. Update ContestRank
    rank_obj.score = total_score
    rank_obj.penalty = total_penalty
    rank_obj.problems_solved = len(solved_problems)
    if last_ac_time:
        rank_obj.last_accepted = last_ac_time
    rank_obj.save()
    
    # 7. Recalculate ranks for ALL participants
    # Order by score DESC, penalty ASC, last_accepted ASC
    all_ranks = list(ContestRank.objects.filter(contest=contest).order_by(
        '-score', 'penalty', 'last_accepted'
    ))
    
    for idx, r in enumerate(all_ranks):
        r.rank = idx + 1
        
    # Bulk update for efficiency
    if all_ranks:
        ContestRank.objects.bulk_update(all_ranks, ['rank'])
def update_global_rankings(submission):
    """Update global stats for the user: problems solved and potentially rating."""
    if submission.verdict != 'AC':
        return
        
    user = submission.user
    profile = getattr(user, 'profile', None)
    if not profile:
        return
        
    # 1. Update solved count (unique problems only)
    # Check if this is the first AC for this problem by this user
    already_solved = Submission.objects.filter(
        user=user, 
        problem=submission.problem, 
        verdict='AC'
    ).exclude(id=submission.id).exists()
    
    if not already_solved:
        profile.solved += 1
        # Simple rating gain for each unique problem solved (e.g., +10)
        # In a real system, this would be Elo or Glicko-2 based on problem difficulty
        profile.rating += 10
        profile.save(update_fields=['solved', 'rating'])

def recalculate_all_global_stats():
    """Recalculate everyone's stats from scratch from submissions."""
    from accounts.models import UserProfile
    from django.db.models import Count
    
    profiles = UserProfile.objects.all()
    for profile in profiles:
        # Count unique problems solved with AC
        unique_solved = Submission.objects.filter(
            user=profile.user, 
            verdict='AC'
        ).values('problem').distinct().count()
        
        profile.solved = unique_solved
        profile.rating = 1200 + (unique_solved * 10)
        profile.save()
