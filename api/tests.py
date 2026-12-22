from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from api.models import Company, KBEntry, QueryLog


class TeamBoardAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        call_command('seed_kb')

    def _register_company(self, username='acmecorp', password='securepass123', company_name='Acme Corp', email='dev@acmecorp.com', extra=None):
        payload = {
            'username': username,
            'password': password,
            'company_name': company_name,
            'email': email,
        }
        if extra:
            payload.update(extra)
        return self.client.post('/api/auth/register/', payload, format='json')

    def test_register_success_and_signal_creates_company_and_api_key(self):
        response = self._register_company(extra={'role': 'admin'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['username'], 'acmecorp')
        self.assertEqual(response.data['company_name'], 'Acme Corp')
        self.assertTrue(response.data['api_key'])
        self.assertTrue(response.data['access'])

        company = Company.objects.get(user__username='acmecorp')
        self.assertEqual(company.role, Company.Role.CLIENT)
        self.assertEqual(company.api_key, response.data['api_key'])

    def test_register_duplicate_username_returns_400(self):
        self._register_company()
        response = self._register_company()
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_valid_and_invalid_credentials(self):
        self._register_company()

        ok_resp = self.client.post(
            '/api/auth/login/',
            {'username': 'acmecorp', 'password': 'securepass123'},
            format='json',
        )
        self.assertEqual(ok_resp.status_code, status.HTTP_200_OK)
        self.assertIn('access', ok_resp.data)
        self.assertEqual(ok_resp.data['company_name'], 'Acme Corp')
        self.assertTrue(ok_resp.data['api_key'])

        bad_resp = self.client.post(
            '/api/auth/login/',
            {'username': 'acmecorp', 'password': 'wrongpassword'},
            format='json',
        )
        self.assertEqual(bad_resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_kb_query_requires_auth_and_logs_results(self):
        # 5. No token -> 401
        unauth_resp = self.client.post('/api/kb/query/', {'search': 'select_related'}, format='json')
        self.assertEqual(unauth_resp.status_code, status.HTTP_401_UNAUTHORIZED)

        reg_resp = self._register_company()
        token = reg_resp.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # 6. Keyword with results -> 200 + QueryLog created
        match_resp = self.client.post('/api/kb/query/', {'search': 'select_related'}, format='json')
        self.assertEqual(match_resp.status_code, status.HTTP_200_OK)
        self.assertGreater(match_resp.data['count'], 0)
        self.assertEqual(len(match_resp.data['results']), match_resp.data['count'])

        # 7. No matching results -> 200 with count 0 + QueryLog still created
        empty_resp = self.client.post('/api/kb/query/', {'search': 'nonexistent_xyz'}, format='json')
        self.assertEqual(empty_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(empty_resp.data['count'], 0)
        self.assertEqual(empty_resp.data['results'], [])

        # 8. Missing/blank search -> 400
        blank_resp = self.client.post('/api/kb/query/', {'search': '   '}, format='json')
        self.assertEqual(blank_resp.status_code, status.HTTP_400_BAD_REQUEST)
        missing_resp = self.client.post('/api/kb/query/', {}, format='json')
        self.assertEqual(missing_resp.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertEqual(QueryLog.objects.count(), 2)

    def test_admin_usage_summary_permissions_and_stats(self):
        # Regular client (even if is_staff=True) should receive 403
        reg_client = self._register_company(username='client1', company_name='Client One')
        client_user = User.objects.get(username='client1')
        client_user.is_staff = True
        client_user.save()

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {reg_client.data['access']}")
        forbidden_resp = self.client.get('/api/admin/usage-summary/')
        self.assertEqual(forbidden_resp.status_code, status.HTTP_403_FORBIDDEN)

        # Make queries from two different companies
        self.client.post('/api/kb/query/', {'search': 'select_related'}, format='json')
        self.client.post('/api/kb/query/', {'search': 'select_related'}, format='json')

        reg_admin = self._register_company(username='adminco', company_name='Admin Co')
        admin_company = Company.objects.get(user__username='adminco')
        admin_company.role = Company.Role.ADMIN
        admin_company.save()

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {reg_admin.data['access']}")
        self.client.post('/api/kb/query/', {'search': 'JWT'}, format='json')

        summary_resp = self.client.get('/api/admin/usage-summary/')
        self.assertEqual(summary_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(summary_resp.data['total_queries'], 3)
        self.assertEqual(summary_resp.data['active_companies'], 2)
        self.assertEqual(
            summary_resp.data['top_search_terms'][0],
            {'search_term': 'select_related', 'count': 2},
        )
