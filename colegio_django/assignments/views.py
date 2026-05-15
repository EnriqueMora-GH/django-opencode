from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Assignment, Submission
from .serializers import (
    AssignmentSerializer,
    AssignmentWriteSerializer,
    SubmissionSerializer,
    SubmissionWriteSerializer,
)


class CanManageAssignments(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.role in ("PROFESSOR", "ADMIN")


class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.all()
    permission_classes = [permissions.IsAuthenticated, CanManageAssignments]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return AssignmentWriteSerializer
        return AssignmentSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Assignment.objects.all()
        subject_id = self.request.query_params.get("subject")
        if subject_id:
            qs = qs.filter(subject_id=subject_id)
        if user.role == "STUDENT":
            qs = qs.filter(subject__course__enrollments__student=user)
        elif user.role == "PROFESSOR":
            qs = qs.filter(subject__professors=user)
        return qs.distinct()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class SubmissionViewSet(viewsets.ModelViewSet):
    queryset = Submission.objects.all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return SubmissionWriteSerializer
        return SubmissionSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Submission.objects.all()
        assignment_id = self.request.query_params.get("assignment")
        if assignment_id:
            qs = qs.filter(assignment_id=assignment_id)
        if user.role == "STUDENT":
            qs = qs.filter(student=user)
        elif user.role == "PROFESSOR":
            qs = qs.filter(assignment__subject__professors=user)
        return qs.distinct()

    @action(detail=False, methods=["post"])
    def submit(self, request):
        serializer = SubmissionWriteSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(student=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
