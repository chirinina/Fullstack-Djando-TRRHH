from rest_framework import viewsets, status, permissions, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Avg, Max, Min, Count, Q
from django.utils import timezone
from datetime import time
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Sede, Department, Position, PostgraduateProgram, Employee, Performance, AttendanceLog, LeaveRequest
from .serializers import (
    SedeSerializer,
    DepartmentSerializer,
    PositionSerializer,
    PostgraduateProgramSerializer,
    EmployeeSerializer,
    PerformanceSerializer,
    AttendanceLogSerializer,
    LeaveRequestSerializer,
)
from .permissions import IsAdminRole, IsTrabajadorRole, IsVisualizadorRole, IsAdminOrReadOnly


class BaseRRHHViewSet(viewsets.ModelViewSet):
    """
    ViewSet base para RRHH.
    Los usuarios autenticados tienen permisos de lectura.
    Solo los Administradores tienen permisos de escritura/creación.
    """
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [IsAdminRole]
        return [permission() for permission in permission_classes]


class SedeViewSet(BaseRRHHViewSet):
    """
    Gestiona la creación, lectura, actualización y eliminación de Sedes.
    Permite asignar ubicaciones (Sedes) a las cuales pertenecerán los usuarios y empleados.
    """
    queryset = Sede.objects.all()
    serializer_class = SedeSerializer


class DepartmentViewSet(BaseRRHHViewSet):
    """
    API para la administración de Departamentos dentro de la organización.
    """
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer


class PositionViewSet(BaseRRHHViewSet):
    """
    API para la gestión de Cargos (Positions).
    Cada cargo pertenece a un departamento y maneja rangos salariales permitidos.
    """
    queryset = Position.objects.all()
    serializer_class = PositionSerializer


class PostgraduateProgramViewSet(BaseRRHHViewSet):
    """
    Gestión de Programas de Postgrado.
    """
    queryset = PostgraduateProgram.objects.all()
    serializer_class = PostgraduateProgramSerializer


class EmployeeViewSet(BaseRRHHViewSet):
    """
    API integral de Empleados.
    Permite gestionar los perfiles de empleados, su sede, cargo, departamento y salario asignado.
    Contiene un endpoint personalizado para Promociones salariales.
    """
    serializer_class = EmployeeSerializer

    def get_queryset(self):
        user = self.request.user
        base_qs = Employee.objects.select_related('sede', 'department', 'position', 'program', 'user').all()
        # Visualizador y Admin ven a todos
        if user.is_superuser or user.groups.filter(name__in=['Administrador', 'Visualizador']).exists():
            return base_qs
        # Trabajador ve solo a los de su sede
        if hasattr(user, 'employee_profile') and user.employee_profile.sede:
            return base_qs.filter(sede=user.employee_profile.sede)
        return Employee.objects.none()

    @swagger_auto_schema(
        operation_description="Aumentar el salario de un empleado de manera directa y justificada.",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'increase': openapi.Schema(type=openapi.TYPE_NUMBER, description='Monto de dinero a aumentar al salario actual.')
            },
            required=['increase']
        ),
        responses={200: 'Salario actualizado exitosamente', 400: 'Valor negativo o inválido proporcionado'},
        tags=['Employees actions']
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAdminRole])
    def promote(self, request, pk=None):
        employee = self.get_object()
        extra = float(request.data.get('increase', 0))
        if extra <= 0:
            return Response({'error': 'Debe enviar un valor positivo en "increase"'}, status=status.HTTP_400_BAD_REQUEST)
        employee.salary += extra
        employee.save()
        return Response({'salary': employee.salary})


class PerformanceViewSet(BaseRRHHViewSet):
    """
    Registro y gestión de evaluaciones de desempeño para empleados.
    Maneja periodos de evaluación y un rating cualitativo.
    """
    queryset = Performance.objects.select_related('employee').all()
    serializer_class = PerformanceSerializer


class AttendanceViewSet(viewsets.ModelViewSet):
    """
    Sistema estricto de control de asistencia.
    Registra entradas, salidas y retrasos de los usuarios del sistema de forma automática.
    """
    serializer_class = AttendanceLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_superuser or self.request.user.groups.filter(name='Administrador').exists():
            return AttendanceLog.objects.all()
        return AttendanceLog.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        return Response({'error': 'Utiliza el endpoint /mark/ para registrar asistencia.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def update(self, request, *args, **kwargs):
        return Response({'error': 'No se puede editar el registro de asistencia.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def partial_update(self, request, *args, **kwargs):
        return Response({'error': 'No se puede editar el registro de asistencia.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
    
    def destroy(self, request, *args, **kwargs):
        if not (self.request.user.is_superuser or self.request.user.groups.filter(name='Administrador').exists()):
            return Response({'error': 'Solo el administrador puede eliminar registros.'}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Registra un log de asistencia para el usuario autenticado (Entrada, Salida, o Retraso).",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'action': openapi.Schema(type=openapi.TYPE_STRING, description='Acción a registrar: ENTRADA, SALIDA o RETRASO.')
            },
            required=['action']
        ),
        responses={200: AttendanceLogSerializer()},
        tags=['Attendance Custom']
    )
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def mark(self, request):
        action_type = request.data.get('action')
        valid_actions = dict(AttendanceLog.ACTION_CHOICES).keys()
        
        if not action_type or action_type not in valid_actions:
            return Response({'error': 'Debe proveer una acción válida (ENTRADA, SALIDA, RETRASO).'}, status=status.HTTP_400_BAD_REQUEST)
        
        log = AttendanceLog.objects.create(user=request.user, action=action_type)
        return Response({'message': f'Registro de {action_type} guardado.', 'data': AttendanceLogSerializer(log).data})


class LeaveRequestViewSet(viewsets.ModelViewSet):
    """
    Gestión de Permisos y Vacaciones.
    Los empleados pueden solicitar permisos. Los administradores pueden aprobarlos o rechazarlos desde aquí.
    """
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_superuser or self.request.user.groups.filter(name='Administrador').exists():
            return LeaveRequest.objects.all()
        return LeaveRequest.objects.filter(employee__user=self.request.user)

    def perform_create(self, serializer):
        if not hasattr(self.request.user, 'employee_profile'):
            raise serializers.ValidationError('Este usuario no tiene un perfil de Empleado asignado para pedir vacaciones.')
        serializer.save(employee=self.request.user.employee_profile)

    @swagger_auto_schema(
        operation_description="Aprobar una solicitud de permiso pendiente.",
        responses={200: 'Permiso Aprobado'},
        tags=['Leave Request Actions']
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAdminRole])
    def approve(self, request, pk=None):
        leave_request = self.get_object()
        leave_request.status = 'APPROVED'
        leave_request.save()
        return Response({'status': 'Permiso Aprobado'})

    @swagger_auto_schema(
        operation_description="Rechazar una solicitud de permiso pendiente.",
        responses={200: 'Permiso Rechazado'},
        tags=['Leave Request Actions']
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAdminRole])
    def reject(self, request, pk=None):
        leave_request = self.get_object()
        leave_request.status = 'REJECTED'
        leave_request.save()
        return Response({'status': 'Permiso Rechazado'})


class HrKpisApi(APIView):
    """
    API Personalizada de Panel HR (KPIs).
    Devuelve un dashboard con datos y métricas financieras, de recursos y de asistencia para ayudar a la alta dirección a tomar decisiones.
    """
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Devuelve múltiples Key Performance Indicators (KPI) en tiempo real, incluyendo salarios medios, las métricas de asistencia diaria y peticiones pendientes.",
        responses={200: openapi.Response('Métricas RRHH generadas correctamente')}
    )
    def get(self, request):
        today = timezone.now().date()
        
        departments = Department.objects.all().values('name').annotate(
            average_salary=Avg('employees__salary'),
            max_salary=Max('employees__salary'),
            min_salary=Min('employees__salary'),
        )
        employees_top_salary = Employee.objects.order_by('-salary')[:5]
        
        # Asistencia de hoy (basado en Logs)
        logs_today = AttendanceLog.objects.filter(timestamp__date=today)
        present_am_count = logs_today.filter(action='ENTRADA', timestamp__hour__lt=12).values('user').distinct().count()
        present_pm_count = logs_today.filter(action='ENTRADA', timestamp__hour__gte=12).values('user').distinct().count()
        late_count = logs_today.filter(action='RETRASO').values('user').distinct().count()
        
        # Permisos
        pending_leaves = LeaveRequest.objects.filter(status='PENDING').count()

        response = {
            'total_employees': Employee.objects.count(),
            'average_salary': Employee.objects.aggregate(avg=Avg('salary'))['avg'],
            'top_paid_employees': [
                {'id': e.id, 'name': str(e), 'salary': float(e.salary)} for e in employees_top_salary
            ],
            'department_kpis': list(departments),
            'daily_attendance_metrics': {
                'date': today,
                'staff_present_morning': present_am_count,
                'staff_present_afternoon': present_pm_count,
                'staff_late': late_count,
            },
            'pending_leave_requests': pending_leaves
        }
        return Response(response)


class UserProfileApi(APIView):
    """
    API Personalizada de Perfil de Usuario.
    Retorna toda la información base, rol y sede asignada del usuario que está realizando la petición.
    """
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Permite a cualquier usuario logueado saber sus privilegios, información general y Sede asignada actual.",
        responses={200: openapi.Response('Información del Perfil y Sede devuelta exitosamente')}
    )
    def get(self, request):
        user = request.user
        role = "Sin Rol"
        if user.groups.exists():
            role = user.groups.first().name

        sede_name = "Sin Sede"
        if hasattr(user, 'employee_profile') and user.employee_profile.sede:
            sede_name = user.employee_profile.sede.name

        data = {
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "full_name": f"{user.first_name} {user.last_name}".strip() or user.username,
            "role": role,
            "email": user.email,
            "sede": sede_name
        }
        return Response(data)
