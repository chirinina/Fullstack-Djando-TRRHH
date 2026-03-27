from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

schema_view = get_schema_view(
   openapi.Info(
      title="Control Asistencia",
      default_version='v1.0',
      description="""

Esta API tiene endpoints para:
- **Gestión de Empleados:** Creación, promoción y estructuración jerárquica.
- **Asistencia Estricta:** Registro de entrada y salida con validación en tiempo real de ventanas horarias.
- **Permisos y Ausencias:** Flujo de aprobación para solicitudes de licencia.
- **Métricas Avanzadas (KPIs):** Análisis en tiempo real de la asistencia, salarios por departamento y más.

### 🔐 Roles:
1. **Administrador:** Control total sobre todos los recursos, configuraciones y aprobaciones.
2. **Trabajador:** Acceso a su propia información de asistencia, y creación de solicitudes de permiso.
3. **Visualizador:** Acceso de solo lectura a los datos estructurales para auditorías o recolección de métricas.

      """,
     
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='index.html'), name='frontend-home'),
    path('rrhh/', include('rrhh.urls')),
    path('swagger<format>/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
