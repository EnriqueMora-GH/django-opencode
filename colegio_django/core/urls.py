from django.urls import path
from . import views

app_name = "web"

urlpatterns = [
    path("", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("cursos/", views.cursos_list, name="cursos"),
    path("cursos/nuevo/", views.curso_create, name="curso_create"),
    path("cursos/<int:pk>/", views.curso_detail, name="curso_detail"),
    path("cursos/<int:pk>/editar/", views.curso_edit, name="curso_edit"),
    path("notas/", views.notas_list, name="notas"),
    path("notas/nueva/", views.nota_create, name="nota_create"),
    path("tareas/", views.tareas_list, name="tareas"),
    path("tareas/nueva/", views.tarea_create, name="tarea_create"),
    path("tareas/<int:pk>/entregar/", views.tarea_entregar, name="tarea_entregar"),
    path("entregas/", views.entregas_list, name="entregas"),
]
