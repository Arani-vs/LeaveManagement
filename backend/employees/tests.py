from datetime import date
from io import StringIO
import os
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import CommandError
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



class ProfileAndPasswordSettingsTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.login_url = reverse('auth-login')
        self.me_url = reverse('auth-me')
        self.change_password_url = reverse('auth-change-password')
        self.test_password = 'OldStrongPass!2026'

        self.emp1_user = User.objects.create_user(
            username='settings_emp1',
            email='settings_emp1@example.com',
            password=self.test_password,
        )
        self.emp1 = Employee.objects.create(
            user=self.emp1_user,
            employee_code='SEMP01',
            full_name='Original Name',
            email='settings_emp1@example.com',
            department='Engineering',
            job_title='Developer',
            role=Employee.Role.EMPLOYEE,
            date_joined=date(2025, 1, 1),
        )

        self.emp2_user = User.objects.create_user(
            username='settings_emp2',
            email='settings_emp2@example.com',
            password=self.test_password,
        )
        self.emp2 = Employee.objects.create(
            user=self.emp2_user,
            employee_code='SEMP02',
            full_name='Second Employee',
            email='settings_emp2@example.com',
            department='Design',
            role=Employee.Role.EMPLOYEE,
            date_joined=date(2025, 2, 1),
        )

    def test_successful_full_name_update(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.patch(
            self.me_url, {'full_name': 'Updated Name'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.emp1.refresh_from_db()
        self.assertEqual(self.emp1.full_name, 'Updated Name')
        self.assertEqual(response.data['full_name'], 'Updated Name')

    def test_successful_email_update_and_user_email_sync(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.patch(
            self.me_url, {'email': 'New.Email@Example.com'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.emp1.refresh_from_db()
        self.emp1_user.refresh_from_db()
        self.assertEqual(self.emp1.email, 'new.email@example.com')
        self.assertEqual(self.emp1_user.email, 'new.email@example.com')

    def test_duplicate_case_insensitive_email_rejected(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.patch(
            self.me_url, {'email': 'SETTINGS_EMP2@example.com'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.emp1.refresh_from_db()
        self.assertEqual(self.emp1.email, 'settings_emp1@example.com')

    def test_read_only_fields_cannot_be_changed(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.patch(
            self.me_url,
            {
                'full_name': 'Safe Update',
                'employee_code': 'HACK99',
                'department': 'HR',
                'role': 'ADMIN',
                'job_title': 'CEO',
                'is_active': False,
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.emp1.refresh_from_db()
        self.assertEqual(self.emp1.full_name, 'Safe Update')
        self.assertEqual(self.emp1.employee_code, 'SEMP01')
        self.assertEqual(self.emp1.department, 'Engineering')
        self.assertEqual(self.emp1.role, Employee.Role.EMPLOYEE)
        self.assertEqual(self.emp1.job_title, 'Developer')
        self.assertTrue(self.emp1.is_active)

    def test_empty_full_name_rejected(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.patch(
            self.me_url, {'full_name': '   '}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unauthenticated_profile_update_rejected(self):
        response = self.client.patch(
            self.me_url, {'full_name': 'Unauthorized'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_successful_password_change_and_relogin(self):
        new_password = 'NewStrongPass!2027'
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.post(
            self.change_password_url,
            {
                'current_password': self.test_password,
                'new_password': new_password,
                'confirm_password': new_password,
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data.get('relogin_required'))

        self.client.force_authenticate(user=None)
        old_login = self.client.post(
            self.login_url,
            {'identifier': 'settings_emp1', 'password': self.test_password},
            format='json',
        )
        self.assertEqual(old_login.status_code, status.HTTP_400_BAD_REQUEST)

        new_login = self.client.post(
            self.login_url,
            {'identifier': 'settings_emp1', 'password': new_password},
            format='json',
        )
        self.assertEqual(new_login.status_code, status.HTTP_200_OK)

    def test_wrong_current_password_rejected(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.post(
            self.change_password_url,
            {
                'current_password': 'WrongPassword!1',
                'new_password': 'NewStrongPass!2027',
                'confirm_password': 'NewStrongPass!2027',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_mismatched_password_confirmation_rejected(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.post(
            self.change_password_url,
            {
                'current_password': self.test_password,
                'new_password': 'NewStrongPass!2027',
                'confirm_password': 'DifferentPass!2027',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_weak_password_rejected(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.post(
            self.change_password_url,
            {
                'current_password': self.test_password,
                'new_password': '123',
                'confirm_password': '123',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_same_password_rejected(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.post(
            self.change_password_url,
            {
                'current_password': self.test_password,
                'new_password': self.test_password,
                'confirm_password': self.test_password,
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

class SeedAdminCommandTests(TestCase):
    def _run_seed(self, env, *args):
        out = StringIO()
        with patch.dict(os.environ, env, clear=False):
            call_command('seed_admin', *args, stdout=out)
        return out.getvalue()

    def test_missing_required_env_vars_raises_error(self):
        with patch.dict(
            os.environ,
            {'ADMIN_USERNAME': '', 'ADMIN_EMAIL': '', 'ADMIN_PASSWORD': ''},
            clear=False,
        ):
            with self.assertRaises(CommandError):
                call_command('seed_admin', stdout=StringIO())

    def test_placeholder_credentials_rejected(self):
        with patch.dict(
            os.environ,
            {
                'ADMIN_USERNAME': 'your-admin-username',
                'ADMIN_EMAIL': 'admin@example.com',
                'ADMIN_PASSWORD': 'replace-with-a-strong-password',
            },
            clear=False,
        ):
            with self.assertRaises(CommandError):
                call_command('seed_admin', stdout=StringIO())

    def test_creates_admin_user_and_employee_profile_and_allows_login(self):
        env = {
            'ADMIN_USERNAME': 'local_admin',
            'ADMIN_EMAIL': 'local_admin@company.com',
            'ADMIN_PASSWORD': 'StrongLocalPassword!2027',
        }
        output = self._run_seed(env)
        self.assertIn('Created admin account', output)

        user = User.objects.get(username='local_admin')
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_active)
        self.assertTrue(user.check_password('StrongLocalPassword!2027'))

        employee = user.employee_profile
        self.assertEqual(employee.email, 'local_admin@company.com')
        self.assertEqual(employee.role, Employee.Role.ADMIN)
        self.assertTrue(employee.is_active)

        client = APIClient()
        response = client.post(
            reverse('auth-login'),
            {'identifier': 'local_admin@company.com', 'password': 'StrongLocalPassword!2027'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['user']['role'], Employee.Role.ADMIN)

    def test_idempotent_run_does_not_overwrite_password(self):
        initial_env = {
            'ADMIN_USERNAME': 'local_admin',
            'ADMIN_EMAIL': 'local_admin@company.com',
            'ADMIN_PASSWORD': 'InitialPassword!2027',
        }
        self._run_seed(initial_env)

        updated_env = {
            'ADMIN_USERNAME': 'local_admin',
            'ADMIN_EMAIL': 'local_admin@company.com',
            'ADMIN_PASSWORD': 'NewPassword!2027',
        }
        output = self._run_seed(updated_env)
        self.assertIn('password unchanged', output)

        user = User.objects.get(username='local_admin')
        self.assertTrue(user.check_password('InitialPassword!2027'))
        self.assertFalse(user.check_password('NewPassword!2027'))

    def test_update_password_flag_resets_password(self):
        self._run_seed({
            'ADMIN_USERNAME': 'local_admin',
            'ADMIN_EMAIL': 'local_admin@company.com',
            'ADMIN_PASSWORD': 'InitialPassword!2027',
        })

        output = self._run_seed(
            {
                'ADMIN_USERNAME': 'local_admin',
                'ADMIN_EMAIL': 'local_admin@company.com',
                'ADMIN_PASSWORD': 'ResetPassword!2027',
            },
            '--update-password',
        )
        self.assertIn('password updated', output)

        user = User.objects.get(username='local_admin')
        self.assertTrue(user.check_password('ResetPassword!2027'))

