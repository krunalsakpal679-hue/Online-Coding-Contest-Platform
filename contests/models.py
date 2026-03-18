# contests/models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.text import slugify
from problems.models import Problem

class Contest(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    problems = models.ManyToManyField(Problem, through='ContestProblem')
    participants = models.ManyToManyField(User, blank=True, related_name='joined_contests')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_public = models.BooleanField(default=True)
    is_rated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def status(self):
        now = timezone.now()
        if now < self.start_time:
            return 'upcoming'
        elif self.start_time <= now <= self.end_time:
            return 'active'
        else:
            return 'ended'

    @property
    def duration_minutes(self):
        duration = self.end_time - self.start_time
        return int(duration.total_seconds() / 60)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.status})"

class ContestProblem(models.Model):
    contest = models.ForeignKey(Contest, on_delete=models.CASCADE)
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)
    points = models.IntegerField(default=100)

    class Meta:
        ordering = ['order']
        unique_together = ('contest', 'problem')

    def __str__(self):
        return f"{self.contest.title} - {self.problem.title}"
