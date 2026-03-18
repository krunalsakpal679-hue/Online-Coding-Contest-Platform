# leaderboard/tests.py
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from problems.models import Problem
from contests.models import Contest
from submissions.models import Submission
from .models import ContestRank
from .utils import update_leaderboard

class LeaderboardTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='player', password='pass123password')
        self.problem = Problem.objects.create(title='P1', author=self.user, status='published')
        self.now = timezone.now()
        self.contest = Contest.objects.create(
            title='Cup', slug='cup', 
            start_time=self.now - timezone.timedelta(minutes=30),
            end_time=self.now + timezone.timedelta(hours=1)
        )
        self.contest.problems.add(self.problem)

    def test_ac_submission_updates_rank(self):
        sub = Submission.objects.create(
            user=self.user, 
            problem=self.problem, 
            contest=self.contest, 
            verdict='AC',
            submitted_at=self.now
        )
        update_leaderboard(sub)
        rank = ContestRank.objects.get(user=self.user, contest=self.contest)
        self.assertEqual(rank.score, 1)

    def test_wa_adds_penalty(self):
        # WA first
        sub1 = Submission.objects.create(
            user=self.user, problem=self.problem, contest=self.contest, 
            verdict='WA', submitted_at=self.now - timezone.timedelta(minutes=10)
        )
        update_leaderboard(sub1)
        
        # AC later
        sub2 = Submission.objects.create(
            user=self.user, problem=self.problem, contest=self.contest, 
            verdict='AC', submitted_at=self.now
        )
        update_leaderboard(sub2)
        
        rank = ContestRank.objects.get(user=self.user, contest=self.contest)
        # 1 point + (minutes from start) + 20 min penalty
        # 30 min duration + 20 penalty = 50 total penalty
        self.assertEqual(rank.score, 1)
        self.assertEqual(rank.penalty, 50)

    def test_rank_ordering(self):
        u2 = User.objects.create_user(username='player2', password='pass123password')
        # U1 (self.user) has 1 AC
        Submission.objects.create(user=self.user, problem=self.problem, contest=self.contest, verdict='AC', submitted_at=self.now)
        # U2 has 0 AC
        
        # update both
        for u in [self.user, u2]:
            last_sub = Submission.objects.filter(user=u, contest=self.contest).last()
            if last_sub: update_leaderboard(last_sub)
            else: ContestRank.objects.get_or_create(user=u, contest=self.contest)

        url = reverse('leaderboard:contest_leaderboard', kwargs={'slug': self.contest.slug})
        response = self.client.get(url)
        # self.user should be listed before player2
        content = response.content.decode()
        self.assertTrue(content.find('player') < content.find('player2'))

    def test_leaderboard_view_accessible(self):
        url = reverse('leaderboard:contest_leaderboard', kwargs={'slug': self.contest.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
