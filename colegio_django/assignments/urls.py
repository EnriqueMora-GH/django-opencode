from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"tareas", views.AssignmentViewSet, basename="assignment")
router.register(r"entregas", views.SubmissionViewSet, basename="submission")

urlpatterns = router.urls
