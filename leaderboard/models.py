# leaderboard/models.py
from django.db import models
from django.contrib.auth.models import User
from contests.models import Contest

class ContestRank(models.Model):
    contest = models.ForeignKey(Contest, on_delete=models.CASCADE, related_name='rankings')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contest_ranks')
    rank = models.IntegerField(default=0)
    score = models.IntegerField(default=0)
    penalty = models.IntegerField(default=0, help_text="In minutes")
    problems_solved = models.IntegerField(default=0)
    last_accepted = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('contest', 'user')
        ordering = ['rank', 'penalty']

    def __str__(self):
        return f"{self.user.username} in {self.contest.title} - Rank: {self.rank}"
