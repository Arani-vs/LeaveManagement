from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIClient, APIRequestFactory, force_authenticate
from rest_framework.views import APIView

from .models import Employee
from .permissions import IsAdmin, IsEmployee, IsManager, IsManagerOrAdmin


class AuthenticationAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.login_url = reverse('auth-login')
        self.refresh_url = reverse('token-refresh')
        self.me_url = reverse('auth-me')
        self.test_password = 'TestPass!2026'

        self.emp_user = User.objects.create_user(
            username='emp_user',
            email='emp_user@example.com',
            password=self.test_password,
        )
        self.employee = Employee.objects.create(
            user=self.emp_user,
            employee_code='EMP101',
            full_name='Test Employee',
            email='employee@example.com',
            department='Engineering',
            job_title='Software Engineer',
            role=Employee.Role.EMPLOYEE,
            date_joined=date(2025, 1, 10),
        )

        self.mgr_user = User.objects.create_user(
            username='mgr_user',
            email='mgr_user@example.com',
            password=self.test_password,
        )
        self.manager = Employee.objects.create(
            user=self.mgr_user,
            employee_code='MGR101',
            full_name='Test Manager',
            email='manager@example.com',
            department='Engineering',
            job_title='Engineering Manager',
            role=Employee.Role.MANAGER,
            date_joined=date(2024, 3, 1),
        )

        self.adm_user = User.objects.create_user(
            username='adm_user',
            email='adm_user@example.com',
            password=self.test_password,
        )
        self.admin = Employee.objects.create(
            user=self.adm_user,
            employee_code='ADM101',
            full_name='Test Admin',
            email='admin@example.com',
            department='HR',
            job_title='System Administrator',
            role=Employee.Role.ADMIN,
            date_joined=date(2023, 6, 15),
        )

    def test_employee_login_using_username(self):
        response = self.client.post(
            self.login_url,
            {'identifier': 'emp_user', 'password': self.test_password},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['id'], self.employee.id)
        self.assertEqual(response.data['user']['employee_code'], 'EMP101')
        self.assertEqual(response.data['user']['role'], Employee.Role.EMPLOYEE)

    def test_employee_login_using_email(self):
        response = self.client.post(
            self.login_url,
            {'identifier': 'EMPLOYEE@example.com', 'password': self.test_password},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['role'], Employee.Role.EMPLOYEE)

    def test_manager_login(self):
        response = self.client.post(
            self.login_url,
            {'identifier': 'mgr_user', 'password': self.test_password},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['role'], Employee.Role.MANAGER)

    def test_admin_login(self):
        response = self.client.post(
            self.login_url,
            {'identifier': 'admin@example.com', 'password': self.test_password},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['role'], Employee.Role.ADMIN)

    def test_invalid_password_rejected(self):
        response = self.client.post(
            self.login_url,
            {'identifier': 'emp_user', 'password': 'WrongPassword!'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_inactive_django_user_rejected(self):
        self.emp_user.is_active = False
        self.emp_user.save(update_fields=['is_active'])

        response = self.client.post(
            self.login_url,
            {'identifier': 'emp_user', 'password': self.test_password},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_inactive_employee_profile_rejected(self):
        self.employee.is_active = False
        self.employee.save(update_fields=['is_active'])

        response = self.client.post(
            self.login_url,
            {'identifier': 'emp_user', 'password': self.test_password},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_without_employee_profile_rejected(self):
        User.objects.create_user(
            username='no_profile_user',
            email='noprofile@example.com',
            password=self.test_password,
        )

        response = self.client.post(
            self.login_url,
            {'identifier': 'no_profile_user', 'password': self.test_password},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_current_user_with_valid_jwt(self):
        login_res = self.client.post(
            self.login_url,
            {'identifier': 'emp_user', 'password': self.test_password},
            format='json',
        )
        access_token = login_res.data['access']

        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        me_res = self.client.get(self.me_url)

        self.assertEqual(me_res.status_code, status.HTTP_200_OK)
        self.assertEqual(me_res.data['id'], self.employee.id)
        self.assertEqual(me_res.data['employee_code'], 'EMP101')
        self.assertEqual(me_res.data['full_name'], 'Test Employee')
        self.assertEqual(me_res.data['email'], 'employee@example.com')
        self.assertEqual(me_res.data['department'], 'Engineering')
        self.assertEqual(me_res.data['role'], Employee.Role.EMPLOYEE)

    def test_current_user_without_jwt_returns_401(self):
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_jwt_refresh_returns_new_access_token(self):
        login_res = self.client.post(
            self.login_url,
            {'identifier': 'mgr_user', 'password': self.test_password},
            format='json',
        )
        refresh_token = login_res.data['refresh']

        refresh_res = self.client.post(
            self.refresh_url,
            {'refresh': refresh_token},
            format='json',
        )
        self.assertEqual(refresh_res.status_code, status.HTTP_200_OK)
        self.assertIn('access', refresh_res.data)
        self.assertTrue(len(refresh_res.data['access']) > 0)


def _make_protected_view(permission_cls):
    class ProtectedTestView(APIView):
        permission_classes = [permission_cls]

        def get(self, request):
            return Response({'ok': True}, status=status.HTTP_200_OK)

    return ProtectedTestView.as_view()


class RolePermissionTests(TestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.test_password = 'TestPass!2026'

        self.emp_user = User.objects.create_user(
            username='perm_emp',
            password=self.test_password,
        )
        self.employee = Employee.objects.create(
            user=self.emp_user,
            employee_code='PEMP01',
            full_name='Perm Employee',
            email='perm_emp@example.com',
            department='Engineering',
            role=Employee.Role.EMPLOYEE,
            date_joined=date(2025, 1, 1),
        )

        self.mgr_user = User.objects.create_user(
            username='perm_mgr',
            password=self.test_password,
        )
        self.manager = Employee.objects.create(
            user=self.mgr_user,
            employee_code='PMGR01',
            full_name='Perm Manager',
            email='perm_mgr@example.com',
            department='Engineering',
            role=Employee.Role.MANAGER,
            date_joined=date(2024, 1, 1),
        )

        self.adm_user = User.objects.create_user(
            username='perm_adm',
            password=self.test_password,
        )
        self.admin = Employee.objects.create(
            user=self.adm_user,
            employee_code='PADM01',
            full_name='Perm Admin',
            email='perm_adm@example.com',
            department='HR',
            role=Employee.Role.ADMIN,
            date_joined=date(2023, 1, 1),
        )

        self.employee_view = _make_protected_view(IsEmployee)
        self.manager_view = _make_protected_view(IsManager)
        self.admin_view = _make_protected_view(IsAdmin)
        self.manager_or_admin_view = _make_protected_view(IsManagerOrAdmin)

    def _get_status(self, view, user):
        request = self.factory.get('/dummy-protected/')
        if user is not None:
            force_authenticate(request, user=user)
        return view(request).status_code

    def test_employee_can_access_is_employee(self):
        self.assertEqual(self._get_status(self.employee_view, self.emp_user), 200)

    def test_manager_cannot_access_is_employee(self):
        self.assertEqual(self._get_status(self.employee_view, self.mgr_user), 403)

    def test_admin_cannot_access_is_employee(self):
        self.assertEqual(self._get_status(self.employee_view, self.adm_user), 403)

    def test_manager_can_access_is_manager(self):
        self.assertEqual(self._get_status(self.manager_view, self.mgr_user), 200)

    def test_employee_cannot_access_is_manager(self):
        self.assertEqual(self._get_status(self.manager_view, self.emp_user), 403)

    def test_admin_can_access_is_admin(self):
        self.assertEqual(self._get_status(self.admin_view, self.adm_user), 200)

    def test_employee_cannot_access_is_admin(self):
        self.assertEqual(self._get_status(self.admin_view, self.emp_user), 403)

    def test_manager_cannot_access_is_admin(self):
        self.assertEqual(self._get_status(self.admin_view, self.mgr_user), 403)

    def test_manager_can_access_is_manager_or_admin(self):
        self.assertEqual(self._get_status(self.manager_or_admin_view, self.mgr_user), 200)

    def test_admin_can_access_is_manager_or_admin(self):
        self.assertEqual(self._get_status(self.manager_or_admin_view, self.adm_user), 200)

    def test_employee_cannot_access_is_manager_or_admin(self):
        self.assertEqual(self._get_status(self.manager_or_admin_view, self.emp_user), 403)

    def test_inactive_django_user_rejected(self):
        self.emp_user.is_active = False
        self.emp_user.save(update_fields=['is_active'])
        self.assertEqual(self._get_status(self.employee_view, self.emp_user), 403)

    def test_inactive_employee_profile_rejected(self):
        self.employee.is_active = False
        self.employee.save(update_fields=['is_active'])
        self.assertEqual(self._get_status(self.employee_view, self.emp_user), 403)

    def test_user_without_employee_profile_rejected(self):
        no_profile_user = User.objects.create_user(
            username='perm_no_profile',
            password=self.test_password,
        )
        self.assertEqual(self._get_status(self.employee_view, no_profile_user), 403)
        self.assertEqual(self._get_status(self.manager_or_admin_view, no_profile_user), 403)
