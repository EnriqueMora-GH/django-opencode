from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"cursos", views.CourseViewSet, basename="course")
router.register(r"materias", views.SubjectViewSet, basename="subject")
router.register(r"inscripciones", views.EnrollmentViewSet, basename="enrollment")

urlpatterns = router.urls
