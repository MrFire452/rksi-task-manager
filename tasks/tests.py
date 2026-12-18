from django.contrib.auth.models import User
from django.test import TestCase

from .models import Task


class AccessTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user('rita')
        self.other = User.objects.create_user('oleg')
        self.client.force_login(self.owner)

    def test_home(self):
        self.client.logout()
        self.assertContains(self.client.get('/'), '/users/register/')

    def task(self):
        return Task.objects.create(owner=self.owner, title='Сдать отчёт')

    def test_guest(self):
        self.client.logout()
        self.assertRedirects(self.client.get('/tasks/'), '/users/login/?next=/tasks/')

    def test_own_list(self):
        self.task()
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get('/tasks/'), 'Сдать отчёт')

    def test_create_and_update(self):
        self.client.post('/tasks/new/', {'title': 'Дом', 'priority': 'normal', 'owner': self.other.pk})
        item = Task.objects.get()
        self.assertEqual(item.owner, self.owner)
        self.client.post(f'/tasks/{item.pk}/edit/', {
            'title': 'Дом', 'priority': 'high', 'due_date': '2020-03-01T10:00',
        })
        item.refresh_from_db()
        self.assertEqual(item.priority, 'high')
        self.assertTrue(item.overdue)
        self.assertContains(self.client.get('/tasks/'), 'Просрочена')

    def test_invalid_date(self):
        response = self.client.post('/tasks/new/', {'title': 'Дом', 'priority': 'low', 'due_date': 'abc'})
        self.assertIn('due_date', response.context['form'].errors)
        self.assertFalse(Task.objects.exists())

    def test_foreign(self):
        item = self.task()
        self.client.force_login(self.other)
        for action in ['', 'edit/', 'delete/', 'toggle/']:
            response = self.client.post(f'/tasks/{item.pk}/{action}', {'title': 'X', 'priority': 'low'})
            self.assertEqual(response.status_code, 404)
        item.refresh_from_db()
        self.assertFalse(item.completed)
        self.assertEqual(item.title, 'Сдать отчёт')

    def test_missing(self):
        self.assertEqual(self.client.get('/tasks/999/edit/').status_code, 404)

    def test_toggle(self):
        item = self.task()
        url = f'/tasks/{item.pk}/toggle/'
        self.assertEqual(self.client.get(url).status_code, 405)
        for expected in [True, False]:
            self.client.post(url)
            item.refresh_from_db()
            self.assertEqual(item.completed, expected)

    def test_delete(self):
        url = f'/tasks/{self.task().pk}/delete/'
        self.assertContains(self.client.get(url), 'Удалить задачу?')
        self.assertTrue(Task.objects.exists())
        self.client.post(url)
        self.assertFalse(Task.objects.exists())
