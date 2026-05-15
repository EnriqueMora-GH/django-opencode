from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from django.conf import settings

from accounts.models import User
from courses.models import Course, Subject, Enrollment
from grades.models import Grade
from assignments.models import Assignment, Submission


def login_view(request):
    if request.user.is_authenticated:
        return redirect("web:dashboard")
    if request.method == "POST":
        user = authenticate(
            username=request.POST["username"],
            password=request.POST["password"],
        )
        if user and user.is_active:
            login(request, user)
            return redirect("web:dashboard")
        return render(request, "login.html", {"error": "Usuario o contraseña incorrectos"})
    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("web:login")


@login_required
def dashboard(request):
    user = request.user
    ctx = {"section": "dashboard"}

    if user.role == "STUDENT":
        courses = Course.objects.filter(enrollments__student=user).distinct()
        notas = Grade.objects.filter(student=user)
        tareas_pendientes = Assignment.objects.filter(
            subject__course__enrollments__student=user
        ).exclude(submissions__student=user).distinct().count()
        ctx.update({
            "courses": courses,
            "stats": {
                "cursos": courses.count(),
                "notas": notas.count(),
                "tareas_pendientes": tareas_pendientes,
            },
        })

    elif user.role == "PROFESSOR":
        courses = Course.objects.filter(professors=user).distinct()
        materias = Subject.objects.filter(professors=user).distinct()
        notas = Grade.objects.filter(subject__professors=user)
        tareas = Assignment.objects.filter(subject__professors=user)
        ctx.update({
            "courses": courses,
            "stats": {
                "cursos": courses.count(),
                "materias": materias.count(),
                "notas": notas.count(),
                "tareas": tareas.count(),
            },
        })

    else:
        courses = Course.objects.annotate(
            students_count=Count("students", distinct=True)
        ).order_by("-created_at")[:5]
        ctx.update({
            "courses": [],  # ADMIN vede cero o n/a
            "last_courses": courses,
            "stats": {
                "total_cursos": Course.objects.count(),
                "total_estudiantes": User.objects.filter(role="STUDENT").count(),
                "total_profesores": User.objects.filter(role="PROFESSOR").count(),
                "total_administrativos": User.objects.filter(role="ADMIN").count(),
            },
        })

    return render(request, "dashboard.html", ctx)


@login_required
def cursos_list(request):
    user = request.user
    if user.role == "STUDENT":
        courses = Course.objects.filter(enrollments__student=user)
    elif user.role == "PROFESSOR":
        courses = Course.objects.filter(professors=user)
    else:
        courses = Course.objects.all()
    return render(request, "cursos_list.html", {
        "section": "cursos",
        "courses": courses.distinct(),
        "is_professor": user.role in ("PROFESSOR", "ADMIN"),
    })


@login_required
def curso_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    user = request.user
    if user.role == "STUDENT" and not course.enrollments.filter(student=user).exists():
        messages.error(request, "No estás inscrito en este curso.")
        return redirect("web:cursos")
    return render(request, "curso_detail.html", {
        "section": "cursos",
        "course": course,
    })


@login_required
def curso_create(request):
    if request.user.role not in ("PROFESSOR", "ADMIN"):
        messages.error(request, "No tienes permisos.")
        return redirect("web:dashboard")
    if request.method == "POST":
        from courses.serializers import CourseWriteSerializer
        ser = CourseWriteSerializer(data=request.POST, context={"request": request})
        if ser.is_valid():
            ser.save()
            messages.success(request, "Curso creado correctamente.")
            return redirect("web:curso_detail", pk=ser.instance.id)
        return render(request, "curso_form.html", {
            "section": "cursos",
            "title": "Nuevo curso",
            "form": request.POST,
            "error": str(ser.errors),
        })
    return render(request, "curso_form.html", {
        "section": "cursos",
        "title": "Nuevo curso",
        "form": {},
    })


@login_required
def curso_edit(request, pk):
    if request.user.role not in ("PROFESSOR", "ADMIN"):
        messages.error(request, "No tienes permisos.")
        return redirect("web:dashboard")
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        from courses.serializers import CourseWriteSerializer
        ser = CourseWriteSerializer(course, data=request.POST, partial=True, context={"request": request})
        if ser.is_valid():
            ser.save()
            messages.success(request, "Curso actualizado.")
            return redirect("web:curso_detail", pk=course.id)
        return render(request, "curso_form.html", {
            "section": "cursos",
            "title": "Editar curso",
            "form": request.POST,
            "error": str(ser.errors),
        })
    return render(request, "curso_form.html", {
        "section": "cursos",
        "title": "Editar curso",
        "form": {"name": course.name, "code": course.code, "description": course.description},
    })


@login_required
def notas_list(request):
    user = request.user
    qs = Grade.objects.all()
    if user.role == "STUDENT":
        qs = qs.filter(student=user)
    elif user.role == "PROFESSOR":
        qs = qs.filter(subject__professors=user)
    subject_id = request.GET.get("subject")
    if subject_id:
        qs = qs.filter(subject_id=subject_id)
    from grades.serializers import GradeSerializer
    ser = GradeSerializer(qs, many=True)
    subjects = Subject.objects.all()
    if user.role == "PROFESSOR":
        subjects = subjects.filter(professors=user)
    return render(request, "notas.html", {
        "section": "notas",
        "notas": ser.data,
        "subjects": subjects.distinct(),
    })


@login_required
def nota_create(request):
    if request.user.role not in ("PROFESSOR", "ADMIN"):
        messages.error(request, "No tienes permisos.")
        return redirect("web:dashboard")
    if request.method == "POST":
        from grades.serializers import GradeWriteSerializer
        ser = GradeWriteSerializer(data=request.POST, context={"request": request})
        if ser.is_valid():
            ser.save()
            messages.success(request, "Nota guardada.")
            return redirect("web:notas")
        return render(request, "nota_form.html", {
            "section": "notas",
            "error": str(ser.errors),
            "students": User.objects.filter(role="STUDENT"),
            "subjects": Subject.objects.filter(professors=request.user) if request.user.role == "PROFESSOR" else Subject.objects.all(),
        })
    subjects = Subject.objects.filter(professors=request.user) if request.user.role == "PROFESSOR" else Subject.objects.all()
    return render(request, "nota_form.html", {
        "section": "notas",
        "students": User.objects.filter(role="STUDENT"),
        "subjects": subjects,
    })


@login_required
def tareas_list(request):
    user = request.user
    qs = Assignment.objects.all()
    if user.role == "STUDENT":
        qs = qs.filter(subject__course__enrollments__student=user)
    elif user.role == "PROFESSOR":
        qs = qs.filter(subject__professors=user)
    subject_id = request.GET.get("subject")
    if subject_id:
        qs = qs.filter(subject_id=subject_id)
    from assignments.serializers import AssignmentSerializer
    ser = AssignmentSerializer(qs.distinct(), many=True)
    subjects = Subject.objects.all()
    if user.role == "PROFESSOR":
        subjects = subjects.filter(professors=user)
    return render(request, "tareas.html", {
        "section": "tareas",
        "tareas": ser.data,
        "subjects": subjects.distinct(),
    })


@login_required
def tarea_create(request):
    if request.user.role not in ("PROFESSOR", "ADMIN"):
        messages.error(request, "No tienes permisos.")
        return redirect("web:dashboard")
    if request.method == "POST":
        from assignments.serializers import AssignmentWriteSerializer
        ser = AssignmentWriteSerializer(data=request.POST, context={"request": request})
        if ser.is_valid():
            ser.save()
            messages.success(request, "Tarea creada.")
            return redirect("web:tareas")
        return render(request, "tarea_form.html", {
            "section": "tareas",
            "error": str(ser.errors),
            "subjects": Subject.objects.filter(professors=request.user) if request.user.role == "PROFESSOR" else Subject.objects.all(),
        })
    subjects = Subject.objects.filter(professors=request.user) if request.user.role == "PROFESSOR" else Subject.objects.all()
    return render(request, "tarea_form.html", {
        "section": "tareas",
        "subjects": subjects,
    })


@login_required
def tarea_entregar(request, pk):
    if request.user.role != "STUDENT":
        messages.error(request, "Solo los estudiantes pueden entregar tareas.")
        return redirect("web:dashboard")
    tarea = get_object_or_404(Assignment, pk=pk)
    if not tarea.subject.course.enrollments.filter(student=request.user).exists():
        messages.error(request, "No estás inscrito en este curso.")
        return redirect("web:tareas")
    if Submission.objects.filter(assignment=tarea, student=request.user).exists():
        messages.warning(request, "Ya entregaste esta tarea.")
        return redirect("web:tareas")
    if request.method == "POST":
        from assignments.serializers import SubmissionWriteSerializer
        ser = SubmissionWriteSerializer(
            data=request.POST | {"file": request.FILES.get("file")} if request.FILES else request.POST,
            context={"request": request},
        )
        if ser.is_valid():
            ser.save(student=request.user)
            messages.success(request, "Tarea entregada correctamente.")
            return redirect("web:tareas")
        return render(request, "tarea_entregar.html", {
            "section": "tareas",
            "tarea": tarea,
            "error": str(ser.errors),
        })
    return render(request, "tarea_entregar.html", {
        "section": "tareas",
        "tarea": tarea,
    })


@login_required
def entregas_list(request):
    user = request.user
    if user.role == "STUDENT":
        qs = Submission.objects.filter(student=user)
    elif user.role == "PROFESSOR":
        qs = Submission.objects.filter(assignment__subject__professors=user)
    else:
        qs = Submission.objects.all()
    assignment_id = request.GET.get("assignment")
    if assignment_id:
        qs = qs.filter(assignment_id=assignment_id)
    from assignments.serializers import SubmissionSerializer
    ser = SubmissionSerializer(qs.distinct(), many=True)
    return render(request, "entregas.html", {
        "section": "tareas",
        "entregas": ser.data,
    })
