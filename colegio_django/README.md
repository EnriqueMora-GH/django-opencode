# Colegio San Miguel — Gestión Escolar

API REST para gestión de colegio con Django + PostgreSQL 16.

## Stack

| Componente | Versión |
|---|---|
| Django | 5.2 LTS |
| Python | 3.12+ |
| Base de datos | PostgreSQL 16 |
| API | Django REST Framework |
| Auth | Sesiones + modelos separados (Student, Professor, Admin) |

## Requisitos

- Python 3.12 o superior
- Docker (para PostgreSQL 16)
- pip

## 1. Instalación de PostgreSQL 16 (con Docker)

```bash
docker run -d \
  --name colegio-postgres \
  -e POSTGRES_DB=colegio_db \
  -e POSTGRES_USER=colegio_user \
  -e POSTGRES_PASSWORD=colegio_pass \
  -p 5432:5432 \
  postgres:16
```

Verificar conexión:

```bash
PGPASSWORD=colegio_pass psql -h 127.0.0.1 -U colegio_user -d colegio_db -c "SELECT version();"
```

### Instalación nativa (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install -y postgresql-16 postgresql-client-16
sudo pg_ctlcluster 16 main start

sudo -u postgres psql -c "CREATE USER colegio_user WITH PASSWORD 'colegio_pass';"
sudo -u postgres psql -c "CREATE DATABASE colegio_db OWNER colegio_user;"
sudo -u postgres psql -c "ALTER USER colegio_user CREATEDB;"
```

## 2. Configurar el proyecto

```bash
# Clonar o situarse en el directorio del proyecto
cd colegio_django

# Crear y activar entorno virtual
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Instalar dependencias
pip install -r requirements.txt
```

## 3. Variable de entorno

Crear archivo `.env` (ya incluido con valores por defecto para desarrollo):

```
DJANGO_SECRET_KEY=tu-secret-key-aqui
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=colegio_db
DB_USER=colegio_user
DB_PASSWORD=colegio_pass
DB_HOST=localhost
DB_PORT=5432

CORS_ALLOWED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000
```

## 4. Migraciones y datos de prueba

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py shell < scripts/seed_data.py
```

## 5. Ejecutar servidor

```bash
python manage.py runserver
```

El servidor corre en `http://127.0.0.1:8000/`

## 6. Credenciales de prueba

| Rol | Usuario | Contraseña |
|---|---|---|
| Administrativo | `admin` | `admin123` |
| Profesor | `prof1` | `prof123` |
| Estudiante | `alu1` | `alu123` |

Hay 10 usuarios de cada tipo: `prof1` a `prof10`, `alu1` a `alu10`.

## 7. API — Endpoints

### Autenticación

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/api/auth/login/` | Iniciar sesión |
| POST | `/api/auth/register/` | Registrar nuevo usuario |
| GET | `/api/auth/me/` | Ver perfil propio |
| PATCH | `/api/auth/me/` | Actualizar perfil propio |
| POST | `/api/auth/logout/` | Cerrar sesión |

### Cursos

| Método | Endpoint | Descripción | Rol |
|---|---|---|---|
| GET | `/api/cursos/` | Listar cursos | Alumno (suyos), Prof/Admin (todos) |
| POST | `/api/cursos/` | Crear curso | Profesor, Admin |
| GET | `/api/cursos/{id}/` | Detalle curso | Cualquiera autenticado |
| PUT/PATCH | `/api/cursos/{id}/` | Actualizar curso | Profesor, Admin |
| DELETE | `/api/cursos/{id}/` | Eliminar curso | Profesor, Admin |
| POST | `/api/cursos/{id}/enroll/` | Inscribir alumno | Profesor, Admin |
| POST | `/api/cursos/{id}/add_professor/` | Agregar profesor | Profesor, Admin |

### Materias

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/api/materias/` | Listar materias (filtro: `?course=ID`) |
| POST | `/api/materias/` | Crear materia |
| GET | `/api/materias/{id}/` | Detalle materia |
| PUT/PATCH | `/api/materias/{id}/` | Actualizar materia |
| DELETE | `/api/materias/{id}/` | Eliminar materia |

### Notas

| Método | Endpoint | Descripción | Rol |
|---|---|---|---|
| GET | `/api/notas/` | Listar notas (filtros: `?subject=ID&student=ID`) | Alumno (suyas), Prof (de sus materias) |
| POST | `/api/notas/` | Crear nota | Profesor, Admin |
| GET | `/api/notas/{id}/` | Detalle nota | Cualquiera autenticado |
| PUT/PATCH | `/api/notas/{id}/` | Actualizar nota | Profesor, Admin |
| DELETE | `/api/notas/{id}/` | Eliminar nota | Profesor, Admin |

### Tareas

| Método | Endpoint | Descripción | Rol |
|---|---|---|---|
| GET | `/api/tareas/` | Listar tareas (filtro: `?subject=ID`) | Alumno (de sus cursos), Prof (de sus materias) |
| POST | `/api/tareas/` | Crear tarea | Profesor, Admin |
| GET | `/api/tareas/{id}/` | Detalle tarea | Cualquiera autenticado |
| PUT/PATCH | `/api/tareas/{id}/` | Actualizar tarea | Profesor, Admin |
| DELETE | `/api/tareas/{id}/` | Eliminar tarea | Profesor, Admin |

### Entregas

| Método | Endpoint | Descripción | Rol |
|---|---|---|---|
| GET | `/api/entregas/` | Listar entregas (filtro: `?assignment=ID`) | Alumno (suyas), Prof (de sus materias) |
| POST | `/api/entregas/submit/` | Entregar tarea (subir archivo) | Alumno |
| GET | `/api/entregas/{id}/` | Detalle entrega | Cualquiera autenticado |

## 8. Ejemplos de uso con curl

```bash
# Login como admin
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}' \
  -c cookies.txt

# Listar cursos
curl http://127.0.0.1:8000/api/cursos/ -b cookies.txt

# Crear un curso (profesor/admin)
curl -X POST http://127.0.0.1:8000/api/cursos/ \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"name": "6° A - Secundaria", "code": "6A-SEC", "description": "Nuevo curso"}'

# Crear una nota (profesor/admin)
curl -X POST http://127.0.0.1:8000/api/notas/ \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"student": 3, "subject": 1, "value": 8.5, "description": "Examen final"}'

# Entregar tarea (alumno)
curl -X POST http://127.0.0.1:8000/api/entregas/submit/ \
  -b cookies.txt \
  -F "assignment=1" \
  -F "file=@mi_tarea.pdf" \
  -F "comment="Entrega del TP1"
```

## 9. Modelo de datos

```
User (AbstractUser)
├── role: STUDENT | PROFESSOR | ADMIN
├── Student (1:1)
├── Professor (1:1)
└── Admin (1:1)

Course
├── professors: M2M → User (PROFESSOR)
├── students: M2M → User (STUDENT) via Enrollment
└── subjects: 1:N → Subject
    ├── professors: M2M → User (PROFESSOR)
    ├── grades: 1:N → Grade (student + value)
    └── assignments: 1:N → Assignment
        └── submissions: 1:N → Submission (student + file)
```

## 10. Comandos útiles

```bash
# Crear superusuario manual
python manage.py createsuperuser

# Acceder al panel de admin
# http://127.0.0.1:8000/admin/

# Parar PostgreSQL con Docker
docker stop colegio-postgres && docker rm colegio-postgres

# Ver logs de PostgreSQL
docker logs colegio-postgres
```
