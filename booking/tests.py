from datetime import timedelta
from io import BytesIO
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from openpyxl import load_workbook
from .models import Restaurant, Table, Booking

class BookingTests(TestCase):
    def setUp(self):
        self.restaurant = Restaurant.objects.create(name='Beach Club')
        self.table = Table.objects.create(restaurant=self.restaurant, number=99)
        self.user = User.objects.create_user(username='guest1', password='Password123!')
        self.url = reverse('book', args=[self.table.pk])
        self.data = {'date': timezone.localdate() + timedelta(days=1), 'time': '18:00', 'room': '101'}

    def test_guest(self):
        self.assertEqual(self.client.get(reverse('home')).status_code, 200)
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_registration(self):
        response = self.client.post(reverse('register'), {'username': 'newuser', 'password1': 'UniquePass123!', 'password2': 'UniquePass123!'})
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='newuser')
        self.assertNotEqual(user.password, 'UniquePass123!')
        self.assertTrue(user.check_password('UniquePass123!'))

    def test_duplicate(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(self.url, self.data).status_code, 302)
        self.assertContains(self.client.post(self.url, self.data), 'Этот столик уже занят')
        self.assertEqual(Booking.objects.count(), 1)

    def test_past_date(self):
        self.client.force_login(self.user)
        self.data['date'] = timezone.localdate() - timedelta(days=1)
        self.assertContains(self.client.post(self.url, self.data), 'Нельзя выбрать прошедшую дату')
        self.assertFalse(Booking.objects.exists())

    def test_search_and_xss(self):
        self.assertContains(self.client.get('/', {'q': '99'}), 'Столик №99')
        self.assertNotContains(self.client.get('/', {'q': '<script>alert(1)</script>'}), '<script>alert(1)</script>')

    def test_other_user_cannot_cancel(self):
        self.client.force_login(self.user)
        self.client.post(self.url, self.data)
        booking = Booking.objects.get()
        other = User.objects.create_user(username='other')
        self.client.force_login(other)
        self.assertEqual(self.client.post(reverse('cancel', args=[booking.pk])).status_code, 404)
        self.assertTrue(Booking.objects.exists())

    def test_report(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get('/admin/report/').status_code, 302)
        admin = User.objects.create_superuser('admin', '', 'Password123!')
        self.client.force_login(admin)
        self.assertEqual(self.client.get('/admin/report/').status_code, 200)
        response = self.client.post('/admin/report/', {'tables': ['number'], 'restaurants': ['name']})
        self.assertEqual(response.status_code, 200)
        workbook = load_workbook(BytesIO(response.content))
        self.assertIn(99, [cell[0] for cell in workbook['Столики'].iter_rows(min_row=2, values_only=True)])
        self.assertEqual(len(workbook.sheetnames), 2)
