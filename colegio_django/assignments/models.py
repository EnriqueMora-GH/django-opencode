from django.db import models
from django.conf import settings
from courses.models import Subject


class Assignment(models.Model):
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="assignments",
        verbose_name="Materia",
    )
    title = models.CharField("Título", max_length=200)
    description = models.TextField("Descripción", blank=True, default="")
    file = models.FileField("Archivo", upload_to="assignments/", blank=True, null=True)
    due_date = models.DateTimeField("Fecha de entrega", blank=True, null=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="assignments_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Tarea"
        verbose_name_plural = "Tareas"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Submission(models.Model):
    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name="submissions",
        verbose_name="Tarea",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="submissions",
        verbose_name="Estudiante",
        limit_choices_to={"role": "STUDENT"},
    )
    file = models.FileField("Archivo", upload_to="submissions/", blank=True, null=True)
    comment = models.TextField("Comentario", blank=True, default="")
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Entrega"
        verbose_name_plural = "Entregas"
        unique_together = ("assignment", "student")
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.student} - {self.assignment}"
