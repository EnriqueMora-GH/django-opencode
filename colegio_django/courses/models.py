from django.db import models
from django.conf import settings


class Course(models.Model):
    name = models.CharField("Nombre", max_length=200)
    code = models.CharField("Código", max_length=20, unique=True)
    description = models.TextField("Descripción", blank=True, default="")
    professors = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="courses_taught",
        verbose_name="Profesores",
        limit_choices_to={"role": "PROFESSOR"},
    )
    students = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Enrollment",
        related_name="courses_enrolled",
        verbose_name="Estudiantes",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="courses_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Curso"
        verbose_name_plural = "Cursos"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Subject(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="subjects", verbose_name="Curso")
    name = models.CharField("Nombre", max_length=200)
    code = models.CharField("Código", max_length=20, unique=True)
    description = models.TextField("Descripción", blank=True, default="")
    professors = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="subjects_taught",
        verbose_name="Profesores",
        limit_choices_to={"role": "PROFESSOR"},
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Materia"
        verbose_name_plural = "Materias"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} - {self.course.name}"


class Enrollment(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="enrollments",
        limit_choices_to={"role": "STUDENT"},
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Inscripción"
        verbose_name_plural = "Inscripciones"
        unique_together = ("student", "course")
        ordering = ["-enrolled_at"]

    def __str__(self):
        return f"{self.student} -> {self.course}"
