from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Student, Professor, Admin


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "role", "is_active")
    list_filter = ("role", "is_active")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Información adicional", {"fields": ("role", "dni", "phone")}),
    )


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("user",)


@admin.register(Professor)
class ProfessorAdmin(admin.ModelAdmin):
    list_display = ("user",)


@admin.register(Admin)
class AdminAdmin(admin.ModelAdmin):
    list_display = ("user",)
