# Control de Asistencia al personaal de Trabajo




1. ** Jerarquía de Roles de Seguridad (Granularidad Activa)**
   - **Administrador:** Acceso completo para editar, revisar permisos, medir métricas globales y analizar salarios.
   - ** Trabajador:** Acceso propio. ¡Puede consultar su información, registrar su asistencia y pedir permisos (vacaciones/licencias)!
   - **Visualizador:** El ojo que todo lo ve (solo lectura) diseñado perfectamente para Auditores externos o miembros directivos que deben consultar KPIS organizacionales en tiempo real sin riesgo a modificar la Data.

2. **⏱ Asistencia Biométrica-Virtual (Tolerancia Cero - Estricta)**
   - *¿Marcar a cualquier hora?* **¡Imposible!** 
   - El sistema vigila el cruce horario desde el propio Servidor. **Nadie** puede forzar ni editar un reloj de entrada o salida.
   - **Mañana**: Entrada (08:00–08:30) | Salida (12:00–12:30).
   - **Tarde**: Entrada (14:30–15:00) | Salida (18:30–19:00).
   - Si no marcó, se queda sin huella digital virtual en ese ciclo. ¡Control empresarial en su máxima expresión!

3. **Tablero de Métricas HR (KPIs Avanzados en Tiempo Real)**
   - Conoce empleados bajo salario tope.
   - Monitorea al instante el registro masivo diario de asistencias y licencias por aprobar.
   
4. **UI/UX Premium - Autodocumentada mediante DRF-YASG**
   - No más APIs aburridas. Esta interfaz de Swagger es limpia, estandarizada y descrita a nivel exquisito.

---

## 💻 Guía de Instalación Rápida "Plug & Play"

Configura y admira el poder de este software en solo 3 minutos:

1. **Activa el Entorno Virtual y Ubicación**
   ```bash
   source venv/bin/activate
   # (Asegúrate que estás en la carpeta del repositorio)
   ```

2. **Migra las Estructuras y Tablas al Motor de Base de Datos**
   ```bash
   python manage.py makemigrations rrhh
   python manage.py migrate
   ```

3. **¡Inyectar Roles y Mágia de Pruebas!**
   Hemos creado un poderoso script para generar los tres mundos (Admin/Trabajador/Auditor) y llenarte de data base lista.
   ```bash
   python create_roles.py
   ```

4. **Despega y Vuela**
   ```bash
   python manage.py runserver
   ```

Disfruta del espectáculo en la siguiente ruta radiante:  
 **[Documentación Viva & Elegante (Swagger)](http://127.0.0.1:8000/swagger/)**

---

##  Credenciales Creadas Automáticamente

| Nombre | Usuario | Contraseña | Rol / Permiso |
| :---: | :--- | :--- | :--- |
| **Admin Supremo** | `admin_test` | `adminpassword123` | **Administrador** (Poder Absoluto) |
| **Juan Perez** | `trabajador_test` | `trabpassword123` | **Trabajador** (Empleado Regular) |
| **Ojo Auditor** | `visualizador_test`| `viewpassword123` | **Visualizador** (Solo Lectura - SAFE) |

### *¡Creado para dominar la gestión empresarial en este 2026!
Autor: Efrain Chiri
*Modulo 5*

