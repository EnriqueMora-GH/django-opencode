from django.db import models
from django.conf import settings


class Grade(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="grades",
        verbose_name="Estudiante",
        limit_choices_to={"role": "STUDENT"},
    )
    subject = models.ForeignKey(
        "courses.Subject",
        on_delete=models.CASCADE,
        related_name="grades",
        verbose_name="Materia",
    )
    value = models.DecimalField("Nota", max_digits=4, decimal_places=2)
    description = models.CharField("Descripción", max_length=200, blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="grades_created",
        verbose_name="Creado por",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Nota"
        verbose_name_plural = "Notas"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.student} - {self.subject}: {self.value}"
