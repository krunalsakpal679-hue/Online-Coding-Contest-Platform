# problems/tests.py
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Problem, Tag

class ProblemTests(TestCase):
    def setUp(self):
        self.contestant = User.objects.create_user(username='contestant', password='pass123password')
        self.setter = User.objects.create_user(username='setter', email='s@ex.com', password='pass123password')
        self.setter.profile.role = 'setter'
        self.setter.profile.save()
        
        self.admin = User.objects.create_superuser(username='admin', email='a@ex.com', password='pass123password')
        self.admin.profile.role = 'admin'
        self.admin.profile.save()

        self.published = Problem.objects.create(
            title='Published Problem', 
            statement='Hello world', 
            author=self.setter, 
            status='published',
            difficulty='easy',
            time_limit=1.0,
            memory_limit=256
        )
        self.draft = Problem.objects.create(
            title='Draft Problem', 
            statement='Drafty world', 
            author=self.setter, 
            status='draft',
            difficulty='medium',
            time_limit=1.0,
            memory_limit=256
        )

    def test_problem_list_shows_published_only(self):
        url = reverse('problems:list')
        response = self.client.get(url)
        self.assertContains(response, 'Published Problem')
        self.assertNotContains(response, 'Draft Problem')

    def test_problem_detail_published_accessible(self):
        url = reverse('problems:detail', kwargs={'slug': self.published.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_problem_detail_draft_requires_permission(self):
        # Contestant should get 404 on a draft problem
        self.client.login(username='contestant', password='pass123password')
        url = reverse('problems:detail', kwargs={'slug': self.draft.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_create_problem_requires_setter(self):
        # A normal contestant shouldn't be able to access the create page (GetterRedirect or 403)
        self.client.login(username='contestant', password='pass123password')
        url = reverse('problems:create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)

    def test_create_problem_as_setter(self):
        self.client.login(username='setter', password='pass123password')
        url = reverse('problems:create')
        data = {
            'title': 'New Code Challenge',
            'statement': 'Solve this hard problem',
            'difficulty': 'hard',
            'time_limit': 1.0,
            'memory_limit': 512,
            'status': 'published'
        }
        response = self.client.post(url, data)
        new_problem = Problem.objects.get(title='New Code Challenge')
        self.assertRedirects(response, reverse('problems:detail', kwargs={'slug': new_problem.slug}))

    def test_problem_slug_auto_generated(self):
        problem = Problem.objects.create(
            title='Distinct Values In An Array',
            statement='...',
            author=self.setter,
            status='published'
        )
        self.assertEqual(problem.slug, 'distinct-values-in-an-array')
