from django.urls import path

from .views import EmployeeDashboardView

urlpatterns = [
    path('employee/', EmployeeDashboardView.as_view(), name='employee-dashboard'),
]
