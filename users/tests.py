from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
import time

CustomUser = get_user_model()

class UserAPITests(APITestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='testuser', 
            password='testpassword'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_unauthorized_access(self):
        # A new client without a token
        self.client.credentials() 
        response = self.client.get(reverse('profile-v1'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_versioned_endpoint_v1(self):
        response = self.client.get(reverse('profile-v1'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Check for fields specific to v1
        self.assertIn('username', response.data)
        self.assertNotIn('bio', response.data)

    def test_versioned_endpoint_v2(self):
        response = self.client.get(reverse('profile-v2'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Check for fields specific to v2
        self.assertIn('username', response.data)
        self.assertIn('bio', response.data)

    def test_update_profile(self):
        data = {'bio': 'Updated bio'}
        response = self.client.put(reverse('profile-v2'), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.bio, 'Updated bio')

    def test_delete_profile(self):
        response = self.client.delete(reverse('profile-v2'))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(CustomUser.objects.filter(username='testuser').exists())

    def test_throttle_limit_exceeded(self):
        # The throttle rate is set to 5/min in views.py
        # You'll need to make more than 5 requests
        for i in range(5):
            response = self.client.get(reverse('profile-v1'))
            self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        response = self.client.get(reverse('profile-v1'))
        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)