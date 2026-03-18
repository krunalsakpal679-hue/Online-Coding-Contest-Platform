# submissions/models.py
from django.db import models
from django.contrib.auth.models import User
from problems.models import Problem
from contests.models import Contest

class Submission(models.Model):
    LANGUAGE_CHOICES = [
        ('python3', 'Python 3'),
        ('cpp', 'C++'),
        ('java', 'Java'),
        ('javascript', 'JavaScript'),
    ]
    VERDICT_CHOICES = [
        ('pending', 'Pending'),
        ('AC', 'Accepted'),
        ('WA', 'Wrong Answer'),
        ('TLE', 'Time Limit Exceeded'),
        ('MLE', 'Memory Limit Exceeded'),
        ('RE', 'Runtime Error'),
        ('CE', 'Compilation Error'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submissions')
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE, related_name='submissions')
    contest = models.ForeignKey(Contest, on_delete=models.SET_NULL, null=True, blank=True)
    code = models.TextField()
    language = models.CharField(max_length=20, choices=LANGUAGE_CHOICES)
    verdict = models.CharField(max_length=20, choices=VERDICT_CHOICES, default='pending')
    time_used = models.FloatField(null=True, help_text="Milliseconds")
    memory_used = models.IntegerField(null=True, help_text="KB")
    error_output = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']

    @property
    def verdict_css_class(self):
        mapping = {
            'pending': 'text-secondary',
            'AC': 'text-success',
            'WA': 'text-danger',
            'TLE': 'text-warning',
            'MLE': 'text-warning',
            'RE': 'text-danger',
            'CE': 'text-info',
        }
        return mapping.get(self.verdict, 'text-dark')

    def __str__(self):
        return f"Submission {self.id} by {self.user.username} - {self.verdict}"
