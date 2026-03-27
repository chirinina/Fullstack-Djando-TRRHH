from django.contrib import admin
from .models import Sede, Department, Position, PostgraduateProgram, Employee, Performance, AttendanceLog, LeaveRequest


@admin.register(Sede)
class SedeAdmin(admin.ModelAdmin):
    list_display = ('name', 'address')
    search_fields = ('name',)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ('title', 'department', 'min_salary', 'max_salary')
    list_filter = ('department',)
    search_fields = ('title',)


@admin.register(PostgraduateProgram)
class PostgraduateProgramAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'coordinator_email', 'start_date')
    search_fields = ('name', 'code')
    list_filter = ('start_date',)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'sede', 'department', 'position', 'salary')
    list_filter = ('sede', 'department', 'position', 'program')
    search_fields = ('first_name', 'last_name', 'email')


@admin.register(Performance)
class PerformanceAdmin(admin.ModelAdmin):
    list_display = ('employee', 'rating', 'review_period_start', 'review_period_end')
    list_filter = ('rating',)
    search_fields = ('employee__first_name', 'employee__last_name')


@admin.register(AttendanceLog)
class AttendanceLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'timestamp')
    list_filter = ('action', 'timestamp')
    search_fields = ('user__username', 'user__first_name', 'user__last_name')
    date_hierarchy = 'timestamp'


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'status', 'start_date', 'end_date', 'created_at')
    list_filter = ('status', 'start_date')
    search_fields = ('employee__first_name', 'employee__last_name', 'reason')
    date_hierarchy = 'created_at'
