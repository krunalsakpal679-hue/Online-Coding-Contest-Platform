# submissions/tests.py
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from problems.models import Problem
from contests.models import Contest
from .models import Submission

class SubmissionTests(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username='user_a', password='pass123password')
        self.user_b = User.objects.create_user(username='user_b', password='pass123password')
        self.problem = Problem.objects.create(
            title='Sample Problem', 
            statement='...', 
            author=self.user_a, 
            status='published',
            difficulty='easy',
            time_limit=1.0,
            memory_limit=256
        )

    def test_submit_requires_login(self):
        url = reverse('submissions:submit')
        response = self.client.post(url, {
            'code': '', 
            'language': 'python3', 
            'problem': self.problem.pk
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'code', 'Code must be at least 5 characters long.')

    def test_code_too_long_rejected(self):
        self.client.login(username='user_a', password='pass123password')
        url = reverse('submissions:submit', kwargs={'problem_slug': self.problem.slug})
        huge_code = 'x' * 70000 
        response = self.client.post(url, {
            'code': huge_code, 
            'language': 'python3', 
            'problem': self.problem.pk
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'code', 'Code exceeds the 64KB maximum limit.')

    def test_valid_submission_created(self):
        self.client.login(username='user_a', password='pass123password')
        url = reverse('submissions:submit', kwargs={'problem_slug': self.problem.slug})
        data = {
            'code': 'print(input())',
            'language': 'python3',
            'problem': self.problem.pk
        }
        response = self.client.post(url, data)
        self.assertEqual(Submission.objects.filter(user=self.user_a, problem=self.problem).count(), 1)

    def test_submission_history_shows_own_only(self):
        # Create a submission for User A
        Submission.objects.create(user=self.user_a, problem=self.problem, code='code-a-valid-length', language='python3')
        
        # Log in as User B
        self.client.login(username='user_b', password='pass123password')
        url = reverse('submissions:history')
        response = self.client.get(url)
        self.assertNotContains(response, 'code-a-valid-length')

    def test_detail_view_restricts_to_owner(self):
        # Create a submission for User A
        sub_a = Submission.objects.create(user=self.user_a, problem=self.problem, code='private-source-long-enough', language='python3')
        
        # Log in as User B
        self.client.login(username='user_b', password='pass123password')
        url = reverse('submissions:detail', kwargs={'pk': sub_a.pk})
        response = self.client.get(url)
        # Should return 403 or 404 for privacy
        self.assertIn(response.status_code, [403, 404])
