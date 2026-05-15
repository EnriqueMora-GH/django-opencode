"""
Script para poblar la base de datos con datos de ejemplo.
Uso: python manage.py shell < scripts/seed_data.py
"""
import os
import sys
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
django.setup()

from django.utils import timezone
from django.contrib.auth import get_user_model
from accounts.models import Student, Professor, Admin
from courses.models import Course, Subject, Enrollment
from grades.models import Grade
from assignments.models import Assignment, Submission
import random
from datetime import timedelta

User = get_user_model()

COLEGIO = "Colegio San Miguel"
print(f"Poblando datos para {COLEGIO}...")

# ─── Admin ───
admin_user, _ = User.objects.get_or_create(
    username="admin",
    defaults={
        "email": "admin@sanmiguel.edu",
        "first_name": "Admin",
        "last_name": "Sistema",
        "role": "ADMIN",
        "dni": "00000001",
    },
)
admin_user.set_password("admin123")
admin_user.is_staff = True
admin_user.is_superuser = True
admin_user.save()
Admin.objects.get_or_create(user=admin_user)
print("✓ Admin creado (admin / admin123)")

# ─── Profesores ───
professors_data = [
    ("prof1", "María", "García", "10000001"),
    ("prof2", "Carlos", "López", "10000002"),
    ("prof3", "Ana", "Martínez", "10000003"),
    ("prof4", "José", "Rodríguez", "10000004"),
    ("prof5", "Laura", "Fernández", "10000005"),
    ("prof6", "Pedro", "González", "10000006"),
    ("prof7", "Sofía", "Ramírez", "10000007"),
    ("prof8", "Diego", "Torres", "10000008"),
    ("prof9", "Valentina", "Díaz", "10000009"),
    ("prof10", "Andrés", "Pérez", "10000010"),
]
professors = []
for username, fn, ln, dni in professors_data:
    u, _ = User.objects.get_or_create(
        username=username,
        defaults={
            "email": f"{username}@sanmiguel.edu",
            "first_name": fn,
            "last_name": ln,
            "role": "PROFESSOR",
            "dni": dni,
        },
    )
    u.set_password("prof123")
    u.save()
    Professor.objects.get_or_create(user=u)
    professors.append(u)
print(f"✓ {len(professors)} profesores creados")

# ─── Estudiantes ───
students_data = [
    ("alu1", "Mateo", "Álvarez", "20000001"),
    ("alu2", "Camila", "Moreno", "20000002"),
    ("alu3", "Benjamín", "Castro", "20000003"),
    ("alu4", "Isabella", "Ortiz", "20000004"),
    ("alu5", "Sebastián", "Silva", "20000005"),
    ("alu6", "Emma", "Vargas", "20000006"),
    ("alu7", "Gabriel", "Reyes", "20000007"),
    ("alu8", "Martina", "Mendoza", "20000008"),
    ("alu9", "Emilio", "Castillo", "20000009"),
    ("alu10", "Luciana", "Flores", "20000010"),
]
students = []
for username, fn, ln, dni in students_data:
    u, _ = User.objects.get_or_create(
        username=username,
        defaults={
            "email": f"{username}@sanmiguel.edu",
            "first_name": fn,
            "last_name": ln,
            "role": "STUDENT",
            "dni": dni,
        },
    )
    u.set_password("alu123")
    u.save()
    Student.objects.get_or_create(user=u)
    students.append(u)
print(f"✓ {len(students)} estudiantes creados")

# ─── Cursos ───
courses_data = [
    ("1° A - Primaria", "1A-PRI"),
    ("2° B - Primaria", "2B-PRI"),
    ("3° A - Secundaria", "3A-SEC"),
    ("4° B - Secundaria", "4B-SEC"),
    ("5° A - Secundaria", "5A-SEC"),
]
created_courses = []
for name, code in courses_data:
    course, _ = Course.objects.get_or_create(
        code=code,
        defaults={
            "name": name,
            "description": f"Curso {name} del {COLEGIO}",
            "created_by": admin_user,
        },
    )
    course.professors.add(*random.sample(professors, 3))
    created_courses.append(course)
print(f"✓ {len(created_courses)} cursos creados")

# ─── Materias por curso ───
subjects_pool = [
    "Matemáticas", "Lengua y Literatura", "Ciencias Naturales",
    "Historia", "Geografía", "Inglés", "Educación Física",
    "Arte", "Música", "Tecnología",
]
all_subjects = []
for course in created_courses:
    chosen = random.sample(subjects_pool, 4)
    for subj_name in chosen:
        code = f"{subj_name[:3].upper()}-{course.code}"
        subject, _ = Subject.objects.get_or_create(
            code=code,
            defaults={
                "name": subj_name,
                "course": course,
                "description": f"{subj_name} - {course.name}",
            },
        )
        subject.professors.add(*course.professors.all()[:2])
        all_subjects.append(subject)
print(f"✓ {len(all_subjects)} materias creadas")

# ─── Inscripciones ───
for student in students:
    enrolled_courses = random.sample(created_courses, 2)
    for course in enrolled_courses:
        Enrollment.objects.get_or_create(student=student, course=course)
print("✓ Inscripciones creadas")

# ─── Notas ───
for student in students:
    enrolled_subjects = Subject.objects.filter(course__enrollments__student=student)
    for subject in enrolled_subjects:
        Grade.objects.get_or_create(
            student=student,
            subject=subject,
            defaults={
                "value": round(random.uniform(4.0, 10.0), 2),
                "description": "Nota parcial",
                "created_by": random.choice(professors),
            },
        )
print("✓ Notas creadas")

# ─── Tareas ───
titles = [
    "Trabajo práctico N°1",
    "Ejercicios de repaso",
    "Investigación grupal",
    "Cuestionario",
    "Proyecto final",
]
for subject in all_subjects:
    for i in range(random.randint(1, 3)):
        Assignment.objects.get_or_create(
            subject=subject,
            title=f"{random.choice(titles)} - {subject.name}",
            defaults={
                "description": f"Tarea de {subject.name} para el curso {subject.course.name}",
                "due_date": timezone.now() + timedelta(days=random.randint(5, 30)),
                "created_by": random.choice(professors),
            },
        )
print("✓ Tareas creadas")

# ─── Entregas ───
for student in students:
    available = Assignment.objects.filter(subject__course__enrollments__student=student)
    for assignment in available[:random.randint(1, 3)]:
        Submission.objects.get_or_create(
            assignment=assignment,
            student=student,
            defaults={
                "comment": "Entrega realizada",
            },
        )
print("✓ Entregas creadas")

print("\n✅ Poblado completado exitosamente.")
print("\nCredenciales de prueba:")
print("  Admin:      admin / admin123")
print("  Profesor:   prof1 / prof123")
print("  Estudiante: alu1 / alu123")
