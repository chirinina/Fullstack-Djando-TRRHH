from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SedeViewSet,
    DepartmentViewSet,
    PositionViewSet,
    PostgraduateProgramViewSet,
    EmployeeViewSet,
    PerformanceViewSet,
    AttendanceViewSet,
    LeaveRequestViewSet,
    HrKpisApi,
    UserProfileApi,
)

router = DefaultRouter()
router.register('sedes', SedeViewSet, basename='sede')
router.register('departments', DepartmentViewSet, basename='department')
router.register('positions', PositionViewSet, basename='position')
router.register('programs', PostgraduateProgramViewSet, basename='program')
router.register('employees', EmployeeViewSet, basename='employee')
router.register('performances', PerformanceViewSet, basename='performance')
router.register('attendance', AttendanceViewSet, basename='attendance')
router.register('leave-requests', LeaveRequestViewSet, basename='leave-requests')

urlpatterns = [
    path('', include(router.urls)),
    path('kpis/', HrKpisApi.as_view(), name='hr-kpis'),
    path('users/me/', UserProfileApi.as_view(), name='user-profile'),
]
