from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from tasks.models import User, Task, TaskState
from wallet.models import Wallet, Withdrawal, Ledger
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken
import uuid
import json

class APIV1IntegrationTests(APITestCase):

    def setUp(self):
        self.system_user = User.objects.create_user(
            username="system_bot", role="SYSTEM", telegram_id=100
        )
        self.admin_user = User.objects.create_user(
            username="admin_user", role="ADMIN", telegram_id=200
        )
        self.executor_user = User.objects.create_user(
            username="executor_user", role="EXECUTOR", telegram_id=300
        )
        # Create wallet for executor
        Wallet.objects.get_or_create(user=self.executor_user)

    def get_headers(self, user):
        refresh = RefreshToken.for_user(user)
        return {
            'HTTP_AUTHORIZATION': f'Bearer {refresh.access_token}'
        }

    def get_data(self, response):
        """Standardizes data access for DRF Response and JsonResponse"""
        if hasattr(response, 'data'):
            return response.data
        try:
            return json.loads(response.content)
        except:
            return {}

    def test_auth_refresh_token(self):
        refresh = RefreshToken.for_user(self.executor_user)
        url = reverse('token_refresh')
        response = self.client.post(url, {'refresh': str(refresh)}, format='json')
        data = self.get_data(response)
        self.assertEqual(response.status_code, status.HTTP_200_OK, data)
        self.assertIn('access', data)

    def test_tasks_flow(self):
        # 1. System creates task
        headers = self.get_headers(self.system_user)
        create_url = reverse('system-tasks')
        task_data = {
            "title": "System Task",
            "description": "Desc",
            "price": "100.00"
        }
        response = self.client.post(create_url, task_data, format='json', **headers)
        data = self.get_data(response)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, data)
        task_id = data['id']

        # 2. Executor views feed
        headers = self.get_headers(self.executor_user)
        feed_url = reverse('task-feed')
        response = self.client.get(feed_url, **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = self.get_data(response)
        results = data['results'] if 'results' in data else data
        self.assertTrue(any(t['id'] == str(task_id) for t in results))

        # 3. Executor takes task
        take_url = reverse('task-take', kwargs={'id': task_id})
        response = self.client.post(take_url, format='json', **headers)
        data = self.get_data(response)
        self.assertEqual(response.status_code, status.HTTP_200_OK, data)
        self.assertEqual(data['state'], 'in_progress')

        # 4. Executor submits task
        submit_url = reverse('task-submit', kwargs={'id': task_id})
        response = self.client.post(submit_url, format='json', **headers)
        data = self.get_data(response)
        self.assertEqual(response.status_code, status.HTTP_200_OK, data)
        self.assertEqual(data['state'], 'review')

        # 5. Admin reviews
        headers = self.get_headers(self.admin_user)
        review_url = reverse('admin-task-review', kwargs={'id': task_id})
        response = self.client.post(review_url, {"action": "approve"}, format='json', **headers)
        data = self.get_data(response)
        self.assertEqual(response.status_code, status.HTTP_200_OK, data)
        self.assertEqual(data['state'], 'done')

    def test_wallet_flow(self):
        wallet = self.executor_user.wallet
        wallet.balance_available = 500
        wallet.save()

        headers = self.get_headers(self.executor_user)
        
        # 1. Request withdrawal
        withdraw_url = reverse('wallet-withdraw')
        response = self.client.post(withdraw_url, {"amount": 200}, format='json', **headers)
        data = self.get_data(response)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, data)
        withdrawal_id = data['id']

        # 2. Admin approves
        headers_admin = self.get_headers(self.admin_user)
        approve_url = reverse('admin-withdrawal-approve', kwargs={'id': withdrawal_id})
        response = self.client.post(approve_url, format='json', **headers_admin)
        self.assertEqual(response.status_code, status.HTTP_200_OK, self.get_data(response))

        # 3. Admin pays
        pay_url = reverse('admin-withdrawal-pay', kwargs={'id': withdrawal_id})
        response = self.client.post(pay_url, format='json', **headers_admin)
        self.assertEqual(response.status_code, status.HTTP_200_OK, self.get_data(response))

    def test_idempotency(self):
        headers = self.get_headers(self.executor_user)
        self.executor_user.wallet.balance_available = 1000
        self.executor_user.wallet.save()

        url = reverse('wallet-withdraw')
        key = "unique-key-final"
        
        # First request
        response1 = self.client.post(url, {"amount": 100}, HTTP_IDEMPOTENCY_KEY=key, format='json', **headers)
        data1 = self.get_data(response1)
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED, data1)
        
        # Second request
        response2 = self.client.post(url, {"amount": 100}, HTTP_IDEMPOTENCY_KEY=key, format='json', **headers)
        data2 = self.get_data(response2)
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED, data2)
        self.assertEqual(data1, data2)
