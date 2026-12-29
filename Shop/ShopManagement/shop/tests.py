from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from .models import Shop


class ShopAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user('tester', password='test-pass-123')
        self.data = {
            'name': 'Test Cakes', 'type': 'cake_hub', 'distance': '5.00',
            'opening_time': '08:00', 'closing_time': '22:00', 'rating': '4.5',
        }
        self.shop = Shop.objects.create(**self.data)
        self.url = f'/api/shops/{self.shop.id}/'

    def test_list_and_retrieve(self):
        self.assertEqual(self.client.get('/api/shops/').data['count'], 1)
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_create_update_delete(self):
        self.client.force_authenticate(self.user)
        response = self.client.post('/api/shops/', self.data)
        self.assertEqual(response.status_code, 201)
        response = self.client.put(self.url, {**self.data, 'name': 'New'})
        self.assertEqual(response.status_code, 200)
        response = self.client.patch(self.url, {'rating': '4.0'})
        self.assertEqual(response.status_code, 200)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 204)

    def test_invalid_rating(self):
        self.client.force_authenticate(self.user)
        response = self.client.post('/api/shops/', {**self.data, 'rating': '6.0'})
        self.assertEqual(response.status_code, 400)

    def test_login_required_to_create(self):
        response = self.client.post('/api/shops/', self.data)
        self.assertEqual(response.status_code, 401)