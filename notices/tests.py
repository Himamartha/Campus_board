from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

from .models import Notice


class RoleAndNoticeTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='student_test', password='Student@123', email='student@example.com'
        )
        self.admin = User.objects.create_superuser(
            username='admin_test', password='Admin@123', email='admin@example.com'
        )
        self.notice = Notice.objects.create(
            title='Exam Notice',
            content='Semester examinations begin next week.',
            department='CSE',
            notice_type='EXAM',
            created_by=self.admin,
            valid_until=timezone.now().date() + timedelta(days=7),
        )

    def test_login_page_shows_student_and_admin_options(self):
        response = self.client.get(reverse('login'))
        self.assertContains(response, 'Student')
        self.assertContains(response, 'Admin')

    def test_student_can_login_as_student(self):
        response = self.client.post(reverse('login'), {
            'role': 'student',
            'username': 'student_test',
            'password': 'Student@123',
        })
        self.assertRedirects(response, reverse('notice_list'))

    def test_student_cannot_login_as_admin(self):
        response = self.client.post(reverse('login'), {
            'role': 'admin',
            'username': 'student_test',
            'password': 'Student@123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'not an admin account')

    def test_admin_can_login_as_admin(self):
        response = self.client.post(reverse('login'), {
            'role': 'admin',
            'username': 'admin_test',
            'password': 'Admin@123',
        })
        self.assertRedirects(response, reverse('notice_list'))

    def test_student_can_view_notices(self):
        self.client.login(username='student_test', password='Student@123')
        response = self.client.get(reverse('notice_detail', args=[self.notice.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Exam Notice')

    def test_student_cannot_create_notice(self):
        self.client.login(username='student_test', password='Student@123')
        response = self.client.get(reverse('notice_create'))
        self.assertEqual(response.status_code, 302)

    def test_admin_can_create_notice(self):
        self.client.login(username='admin_test', password='Admin@123')
        response = self.client.post(reverse('notice_create'), {
            'title': 'Holiday Notice',
            'content': 'College closed tomorrow.',
            'department': 'GENERAL',
            'notice_type': 'HOLIDAY',
            'is_important': 'on',
            'valid_until': (timezone.now().date() + timedelta(days=1)).isoformat(),
        })
        self.assertRedirects(response, reverse('notice_list'))
        self.assertTrue(Notice.objects.filter(title='Holiday Notice').exists())

    def test_public_registration_creates_student(self):
        response = self.client.post(reverse('register'), {
            'username': 'new_student',
            'email': 'newstudent@example.com',
            'password1': 'Campus@Student2026!',
            'password2': 'Campus@Student2026!',
        })
        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(username='new_student')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
