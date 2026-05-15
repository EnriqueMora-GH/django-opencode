# Changelog — Colegio San Miguel

Registro de cambios, errores y soluciones desde la instalación inicial.

---

## [1.0.0] — 2026-05-14

### Instalación inicial

- Creación del proyecto Django 5.2 LTS
- PostgreSQL 16 vía Docker
- 5 apps: `accounts`, `courses`, `grades`, `assignments`, `core`
- API REST con Django REST Framework
- Datos mock (10 de cada rol: admin, profesores, estudiantes)

### Credenciales de prueba

| Rol | Usuario | Contraseña |
|---|---|---|
| Admin | `admin` | `admin123` |
| Profesor | `prof1` | `prof123` |
| Estudiante | `alu1` | `alu123` |

---

## Error 1: Root 404 — Sin vista principal

**Síntoma:** `GET /` devolvía 404.

**Causa:** No había una vista configurada para la raíz del proyecto.

**Solución:** Se agregó `core/views.py` con `api_root()` y se añadió la ruta en `config/urls.py`.

**Archivos modificados:**
- `core/views.py` — creado
- `config/urls.py` — agregada ruta raíz

---

## Error 2: No se podía acceder desde Codespaces

**Síntoma:** La URL `https://zany-chainsaw-x56q5w4jj7v5hp4p5.github.dev:8000` no funcionaba.

**Causa:** El formato de URL de Codespaces es `<codespace-name>-<port>.app.github.dev`, no `<codespace-name>.github.dev:<port>`. Además, el puerto estaba en modo `private`.

**Solución:**
- Se cambió la visibilidad del puerto a `public` con `gh codespace ports visibility 8000:public`
- Se actualizó `ALLOWED_HOSTS` para incluir `.github.dev` y `.app.github.dev`
- Se actualizó `CORS_ALLOWED_ORIGINS` y `CSRF_TRUSTED_ORIGINS` con `https://*.app.github.dev`

**Archivos modificados:**
- `.env` — nuevos valores de ALLOWED_HOSTS, CORS, CSRF
- `config/settings.py` — nuevos defaults

---

## Error 3: Interfaz solo JSON — Sin frontend

**Síntoma:** La raíz devolvía JSON en vez de HTML.

**Causa:** Solo existía la API REST, no había templates.

**Solución:** Se creó una interfaz web completa con Bootstrap 5:
- Login page con credenciales de prueba
- Dashboard por rol (estudiante, profesor, admin)
- Vistas para cursos, notas, tareas y entregas
- Formularios para crear/editar cursos, notas, tareas
- Página de entrega de tareas con subida de archivos

**Archivos creados:**
- `templates/base.html` — layout con sidebar, Bootstrap 5, Bootstrap Icons
- `templates/login.html` — formulario de login
- `templates/dashboard.html` — dashboard por rol
- `templates/_student_dashboard.html`
- `templates/_professor_dashboard.html`
- `templates/_admin_dashboard.html`
- `templates/cursos_list.html`
- `templates/curso_detail.html`
- `templates/curso_form.html`
- `templates/notas.html`
- `templates/nota_form.html`
- `templates/tareas.html`
- `templates/tarea_form.html`
- `templates/tarea_entregar.html`
- `templates/entregas.html`
- `core/urls.py` — rutas web
- `core/views.py` — reescrito con todas las vistas web

**Archivos modificados:**
- `config/settings.py` — agregado `DIRS` en templates
- `config/urls.py` — cambiada raíz a `include("core.urls")`

---

## Error 4: CSRF "Origin checking failed"

**Síntoma:** `Origin checking failed - https://localhost:8000 does not match any trusted origins`

**Causa:** El proxy de Codespaces envía el header `Origin: https://localhost:8000`, y Django 5.x verifica el origen contra `CSRF_TRUSTED_ORIGINS`. No estaba incluido.

**Solución:** Se agregó `https://localhost:8000` a `CSRF_TRUSTED_ORIGINS` y `CORS_ALLOWED_ORIGINS`.

**Archivos modificados:**
- `.env`
- `config/settings.py`

---

## Error 5: CSRF "token from POST incorrect" — Multiple configuraciones

**Síntoma:** `CSRF token from POST incorrect` al enviar formularios.

**Causa raíz:** Múltiples intentos de configuración que interactuaban mal entre sí:
1. `CSRF_COOKIE_SECURE = True` + `SECURE_PROXY_SSL_HEADER` → cookies Secure sin HTTPS real
2. `CSRF_USE_SESSIONS = True` → conflicto con sesiones existentes
3. `CSRF_COOKIE_SAMESITE = None` → comportamiento de navegador impredecible

**Intentos y soluciones aplicadas:**

| Intento | Configuración | Resultado |
|---|---|---|
| 1 | `CSRF_TRUSTED_ORIGINS += https://localhost:8000` | Falló: "token from POST incorrect" |
| 2 | `CSRF_USE_SESSIONS = True` | Falló: "CSRF cookie not set" |
| 3 | `CSRF_COOKIE_SECURE = True`, `SESSION_COOKIE_SECURE = True` | Falló por SameSite |
| 4 | `SECURE_PROXY_SSL_HEADER` comentado | Falló porque Chrome rechaza cookies sin Secure en HTTPS |
| 5 | `CSRF_COOKIE_SAMESITE = "None"`, `CSRF_COOKIE_SECURE = True` | Cookies se enviaban pero origin check fallaba |
| 6 | `SECURE_PROXY_SSL_HEADER` desactivado, defaults limpios | **Funcionó local pero no en el proxy** |

**Solución final:** Se eliminó `SECURE_PROXY_SSL_HEADER`. Django 5.x activa un origin check estricto cuando `request.is_secure()` es True. Al desactivarlo, Django ve la conexión como HTTP (que es lo que realmente es entre el proxy de Codespaces y Django), saltea el origin check, y solo valida el CSRF mediante la cookie.

**Archivos modificados:**
- `config/settings.py` — múltiples cambios de CSRF/Session/SSL settings

---

## Error 6: UnboundLocalError en dashboard

**Síntoma:** `UnboundLocalError: cannot access local variable 'Grade' where it is not associated with a value`

**Causa:** `from grades.models import Grade` dentro del bloque `if user.role == "STUDENT"` creaba una variable local. En el bloque `elif user.role == "PROFESSOR"`, la variable local `Grade` no estaba definida. Python no usaba la importación global del tope del archivo porque la importación local la sombreaba (shadowing).

**Solución:** Se eliminaron las importaciones locales redundantes dentro de la función `dashboard()` — `Grade` y `Assignment` ya estaban importados al inicio del archivo.

**Archivos modificados:**
- `core/views.py` — líneas 41-43 eliminadas

---

## Error 7: Admin sin permisos de staff

**Síntoma:** `Se ha autenticado como admin, pero no está autorizado a acceder a esta página.`

**Causa:** El usuario `admin` del seed no tenía `is_staff = True` ni `is_superuser = True`.

**Solución:** Se actualizó el usuario admin y se corrigió `scripts/seed_data.py` para que futuras ejecuciones creen el admin correctamente.

**Archivos modificados:**
- `scripts/seed_data.py` — agregado `is_staff = True`, `is_superuser = True`

---

## Error 8: Admin Panel visible para profesores

**Síntoma:** Los profesores veían el enlace "Admin Panel" en el menú lateral pero no tenían acceso.

**Causa:** La condición en `base.html` mostraba el enlace para `PROFESSOR` y `ADMIN`.

**Solución:** Se cambió la condición para mostrar el enlace solo a usuarios `ADMIN`.

**Archivos modificados:**
- `templates/base.html` — línea 40: `{% if user.role == "ADMIN" %}`

---

## Configuración final (settings.py)

```python
# SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")  # DESACTIVADO

CORS_ALLOWED_ORIGINS = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "https://localhost:8000",
    "https://*.app.github.dev",
]

CSRF_TRUSTED_ORIGINS = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "https://localhost:8000",
    "https://*.app.github.dev",
]

# CSRF y Session usan valores DEFAULT de Django:
#   CSRF_COOKIE_SECURE = False
#   SESSION_COOKIE_SECURE = False
#   CSRF_COOKIE_SAMESITE = "Lax"
#   SESSION_COOKIE_SAMESITE = "Lax"
```

---

## URLs de acceso

| Entorno | URL |
|---|---|
| Local (HTTP) | `http://127.0.0.1:8000` |
| Codespaces | `https://zany-chainsaw-x56q5w4jj7v5hp4p5-8000.app.github.dev` |
