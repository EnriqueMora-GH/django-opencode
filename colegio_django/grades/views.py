from rest_framework import viewsets, permissions
from .models import Grade
from .serializers import GradeSerializer, GradeWriteSerializer


class CanManageGrades(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.role in ("PROFESSOR", "ADMIN")


class GradeViewSet(viewsets.ModelViewSet):
    queryset = Grade.objects.all()
    permission_classes = [permissions.IsAuthenticated, CanManageGrades]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return GradeWriteSerializer
        return GradeSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Grade.objects.all()
        if user.role == "STUDENT":
            qs = qs.filter(student=user)
        elif user.role == "PROFESSOR":
            subject_ids = user.subjects_taught.values_list("id", flat=True)
            qs = qs.filter(subject_id__in=subject_ids)
        subject_id = self.request.query_params.get("subject")
        if subject_id:
            qs = qs.filter(subject_id=subject_id)
        student_id = self.request.query_params.get("student")
        if student_id:
            qs = qs.filter(student_id=student_id)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
