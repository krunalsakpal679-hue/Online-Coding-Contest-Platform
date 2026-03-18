# accounts/tests.py
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import UserProfile

class AuthenticationTests(TestCase):
    def setUp(self):
        # Contestant
        self.contestant = User.objects.create_user(username='contestant', email='c@ex.com', password='pass123password')
        
        # Setter
        self.setter = User.objects.create_user(username='setter', email='s@ex.com', password='pass123password')
        self.setter.profile.role = 'setter'
        self.setter.profile.save()
        
        # Admin
        self.admin = User.objects.create_superuser(username='admin', email='a@ex.com', password='pass123password')
        self.admin.profile.role = 'admin'
        self.admin.profile.save()

    def test_register_new_user(self):
        url = reverse('accounts:register')
        data = {
            'username': 'newuser',
            'email': 'new@ex.com',
            'password': 'newpassword123',
            'password_confirmation': 'newpassword123',
            'first_name': 'New',
            'last_name': 'User'
        }
        response = self.client.post(url, data)
        self.assertEqual(User.objects.filter(username='newuser').count(), 1)
        user = User.objects.get(username='newuser')
        self.assertTrue(hasattr(user, 'profile'))
        self.assertRedirects(response, reverse('dashboard'))

    def test_register_duplicate_email(self):
        url = reverse('accounts:register')
        data = {
            'username': 'unique_user',
            'email': 'c@ex.com',  # Duplicate email
            'password': 'newpassword123',
            'password_confirmation': 'newpassword123'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A user with that email already exists")

    def test_login_valid_credentials(self):
        url = reverse('accounts:login')
        data = {'username': 'contestant', 'password': 'pass123password'}
        response = self.client.post(url, data)
        self.assertIn('_auth_user_id', self.client.session)
        self.assertRedirects(response, reverse('dashboard'))

    def test_login_invalid_credentials(self):
        url = reverse('accounts:login')
        data = {'username': 'contestant', 'password': 'wrongpassword'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_profile_page_accessible(self):
        url = reverse('accounts:profile', kwargs={'username': 'contestant'})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "contestant")

    def test_edit_profile_requires_login(self):
        url = reverse('accounts:edit_profile')
        response = self.client.get(url)
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={url}")
