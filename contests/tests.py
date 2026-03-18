# contests/tests.py
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Contest

class ContestTests(TestCase):
    def setUp(self):
        self.contestant = User.objects.create_user(username='contestant', password='pass123password')
        
        self.setter = User.objects.create_user(username='setter', password='pass123password')
        self.setter.profile.role = 'setter'
        self.setter.profile.save()
        
        self.admin = User.objects.create_user(username='admin', password='pass123password')
        self.admin.profile.role = 'admin'
        self.admin.profile.save()

        now = timezone.now()
        self.active_contest = Contest.objects.create(
            title='Active Monthly', 
            slug='active-monthly',
            start_time=now - timezone.timedelta(hours=1),
            end_time=now + timezone.timedelta(hours=1),
            description='Active contest'
        )
        self.upcoming_contest = Contest.objects.create(
            title='Upcoming Yearly', 
            slug='upcoming-yearly',
            start_time=now + timezone.timedelta(days=1),
            end_time=now + timezone.timedelta(days=2),
            description='Upcoming contest'
        )

    def test_contest_list_shows_public(self):
        url = reverse('contests:list')
        response = self.client.get(url)
        self.assertContains(response, 'Active Monthly')
        self.assertContains(response, 'Upcoming Yearly')

    def test_join_active_contest(self):
        self.client.login(username='contestant', password='pass123password')
        url = reverse('contests:join', kwargs={'slug': self.active_contest.slug})
        response = self.client.post(url)
        self.assertTrue(self.active_contest.participants.filter(username='contestant').exists())

    def test_join_ended_contest(self):
        now = timezone.now()
        ended_contest = Contest.objects.create(
            title='Ended Contest', 
            slug='ended',
            start_time=now - timezone.timedelta(days=2),
            end_time=now - timezone.timedelta(days=1)
        )
        self.client.login(username='contestant', password='pass123password')
        url = reverse('contests:join', kwargs={'slug': ended_contest.slug})
        response = self.client.post(url, follow=True)
        self.assertContains(response, "This contest has already ended")

    def test_join_twice_no_duplicate(self):
        self.client.login(username='contestant', password='pass123password')
        url = reverse('contests:join', kwargs={'slug': self.active_contest.slug})
        self.client.post(url)
        # Second attempt
        response = self.client.post(url, follow=True)
        self.assertContains(response, "You are already a participant")

    def test_create_contest_requires_admin(self):
        self.client.login(username='setter', password='pass123password')
        url = reverse('contests:create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)

    def test_contest_problems_hidden_before_start(self):
        self.client.login(username='contestant', password='pass123password')
        # Problems view should redirect or refuse if not started
        url = reverse('contests:problems', kwargs={'slug': self.upcoming_contest.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302) # Should redirect to contest detail
