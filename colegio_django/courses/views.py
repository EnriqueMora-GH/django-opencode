from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Course, Subject, Enrollment
from .serializers import (
    CourseListSerializer,
    CourseDetailSerializer,
    CourseWriteSerializer,
    SubjectSerializer,
    EnrollmentSerializer,
)


class IsProfessorOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.role in ("PROFESSOR", "ADMIN")


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsProfessorOrAdmin]

    def get_serializer_class(self):
        if self.action == "list":
            return CourseListSerializer
        if self.action in ("create", "update", "partial_update"):
            return CourseWriteSerializer
        return CourseDetailSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Course.objects.all()
        if user.role == "STUDENT":
            qs = qs.filter(enrollments__student=user)
        elif user.role == "PROFESSOR":
            qs = qs.filter(professors=user)
        return qs.distinct()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def enroll(self, request, pk=None):
        course = self.get_object()
        student_id = request.data.get("student_id")
        if not student_id:
            return Response({"error": "student_id requerido"}, status=status.HTTP_400_BAD_REQUEST)
        from django.contrib.auth import get_user_model
        User = get_user_model()
        student = User.objects.filter(id=student_id, role="STUDENT").first()
        if not student:
            return Response({"error": "Estudiante no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        Enrollment.objects.get_or_create(student=student, course=course)
        return Response({"detail": "Inscrito correctamente"}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def add_professor(self, request, pk=None):
        course = self.get_object()
        professor_id = request.data.get("professor_id")
        if not professor_id:
            return Response({"error": "professor_id requerido"}, status=status.HTTP_400_BAD_REQUEST)
        from django.contrib.auth import get_user_model
        User = get_user_model()
        professor = User.objects.filter(id=professor_id, role="PROFESSOR").first()
        if not professor:
            return Response({"error": "Profesor no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        course.professors.add(professor)
        return Response({"detail": "Profesor agregado"})


class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsProfessorOrAdmin]

    def get_queryset(self):
        qs = Subject.objects.all()
        course_id = self.request.query_params.get("course")
        if course_id:
            qs = qs.filter(course_id=course_id)
        user = self.request.user
        if user.role == "STUDENT":
            qs = qs.filter(course__enrollments__student=user)
        elif user.role == "PROFESSOR":
            qs = qs.filter(professors=user)
        return qs.distinct()


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]
