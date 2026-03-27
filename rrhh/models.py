from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User
from .validators import validate_non_negative, validate_postgrado_email, validate_start_date_not_future


class Sede(models.Model):
    name = models.CharField(max_length=120, unique=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Department(models.Model):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Position(models.Model):
    title = models.CharField(max_length=120, unique=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='positions')
    min_salary = models.DecimalField(max_digits=10, decimal_places=2, validators=[validate_non_negative])
    max_salary = models.DecimalField(max_digits=10, decimal_places=2, validators=[validate_non_negative])

    def clean(self):
        super().clean()
        if self.max_salary < self.min_salary:
            raise models.ValidationError({'max_salary': 'El salario máximo debe ser mayor o igual al mínimo.'})

    def __str__(self):
        return f"{self.title} ({self.department.name})"


class PostgraduateProgram(models.Model):
    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=15, unique=True)
    coordinator_email = models.EmailField(validators=[validate_postgrado_email])
    start_date = models.DateField(validators=[validate_start_date_not_future])

    def __str__(self):
        return f"{self.name} [{self.code}]"


class Employee(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True, validators=[validate_postgrado_email])
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='employee_profile')
    sede = models.ForeignKey(Sede, on_delete=models.SET_NULL, null=True, related_name='employees')
    date_joined = models.DateField(validators=[validate_start_date_not_future])
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='employees')
    position = models.ForeignKey(Position, on_delete=models.SET_NULL, null=True, related_name='employees')
    program = models.ForeignKey(PostgraduateProgram, on_delete=models.SET_NULL, null=True, related_name='alumnos')
    years_experience = models.PositiveSmallIntegerField(validators=[MinValueValidator(0), MaxValueValidator(60)])
    salary = models.DecimalField(max_digits=12, decimal_places=2, validators=[validate_non_negative])

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.last_name}, {self.first_name}"


class Performance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='performances')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    review_period_start = models.DateField()
    review_period_end = models.DateField()
    comments = models.TextField(blank=True)

    def clean(self):
        super().clean()
        if self.review_period_end < self.review_period_start:
            raise models.ValidationError({'review_period_end': 'La fecha final debe ser igual o posterior a la fecha de inicio.'})

    def __str__(self):
        return f"{self.employee} - {self.rating} ({self.review_period_start} to {self.review_period_end})"


class AttendanceLog(models.Model):
    ACTION_CHOICES = (
        ('ENTRADA', 'Entrada'),
        ('SALIDA', 'Salida'),
        ('RETRASO', 'Retraso'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendance_logs')
    timestamp = models.DateTimeField(auto_now_add=True)
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"


class LeaveRequest(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pendiente'),
        ('APPROVED', 'Aprobada'),
        ('REJECTED', 'Rechazada'),
    )
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leave_requests')
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()
        if self.end_date < self.start_date:
            raise models.ValidationError({'end_date': 'La fecha final debe ser igual o posterior a la fecha de inicio.'})

    def __str__(self):
        return f"{self.employee} - {self.start_date} to {self.end_date} ({self.get_status_display()})"
