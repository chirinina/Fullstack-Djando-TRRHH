import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'system.settings')
django.setup()

from django.contrib.auth.models import User, Group
from rrhh.models import Employee, Department, Position, Sede

def run():
    # 1. Crear Sedes
    print("🚀 Creando Sedes...")
    sede_central, _ = Sede.objects.get_or_create(name="Sede Central", address="Av. Central 123")
    sede_norte, _ = Sede.objects.get_or_create(name="Sede Norte", address="Calle Norte 456")

    # 2. Crear grupos
    grupos = ['Administrador', 'Trabajador', 'Visualizador']
    print("🚀 Creando Grupos de Permisos...")
    for g in grupos:
        group, created = Group.objects.get_or_create(name=g)

    # 3. Dept & Position dummy para enlazar
    dept, _ = Department.objects.get_or_create(name="Recursos Humanos Dummy", defaults={'description': 'Depto Prueba'})
    pos, _ = Position.objects.get_or_create(title="Especialista", department=dept, defaults={'min_salary': 1000, 'max_salary': 5000})

    # 4. Crear Usuarios de prueba (incluimos dos trabajadores en distintas sedes)
    users_data = [
        {"username": "admin_test", "email": "admin@test.com", "password": "adminpassword123", "group": "Administrador", "first_name": "Admin", "last_name": "Supremo", "sede": sede_central},
        {"username": "trabajador_test", "email": "trabajador@test.com", "password": "trabpassword123", "group": "Trabajador", "first_name": "Juan", "last_name": "Perez", "sede": sede_central},
        {"username": "trabajador2", "email": "trabajador2@test.com", "password": "trabpassword123", "group": "Trabajador", "first_name": "María", "last_name": "Gomez", "sede": sede_norte},
        {"username": "visualizador_test", "email": "viewer@test.com", "password": "viewpassword123", "group": "Visualizador", "first_name": "Ojo", "last_name": "Auditor", "sede": sede_central},
    ]

    print("\n🚀 Creando Usuarios de Prueba...")
    for data in users_data:
        if not User.objects.filter(username=data['username']).exists():
            user = User.objects.create_user(
                username=data['username'],
                email=data['email'],
                password=data['password'],
                first_name=data['first_name'],
                last_name=data['last_name']
            )
            g = Group.objects.get(name=data['group'])
            user.groups.add(g)
            
            # Crear perfil de empleado solo para los que deben marcar (todos)
            Employee.objects.create(
                user=user,
                first_name=data['first_name'],
                last_name=data['last_name'],
                email=data['email'],
                date_joined="2026-03-27",
                sede=data['sede'],
                department=dept,
                position=pos,
                years_experience=2,
                salary=2500
            )

            print(f"✅ Usuario {data['username']} ({data['group']} en {data['sede'].name}) creado exitosamente.")
        else:
            print(f"🔸 Usuario {data['username']} ya existía.")

    # Hacer SuperUser al Admin Test por conveniencia Django
    admin_u = User.objects.get(username="admin_test")
    admin_u.is_superuser = True
    admin_u.is_staff = True
    admin_u.save()

    print("\n🎉 Todos los roles, sedes y usuarios de demostración están listos.")

if __name__ == "__main__":
    run()
