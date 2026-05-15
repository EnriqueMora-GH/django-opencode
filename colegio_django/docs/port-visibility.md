# Visibilidad del Puerto — GitHub Codespaces

El proyecto se ejecuta en el puerto `8000` dentro de GitHub Codespaces.  
La visibilidad del puerto controla quién puede acceder a la web.

---

## Cambiar visibilidad

### A privado (solo tú)

```bash
gh codespace ports visibility 8000:private -c $CODESPACE_NAME
```

### A público (cualquiera con el link)

```bash
gh codespace ports visibility 8000:public -c $CODESPACE_NAME
```

### Ver estado actual

```bash
gh codespace ports -c $CODESPACE_NAME
```

Ejemplo de salida:

```
5432    private    https://xxx-5432.app.github.dev
8000    public     https://xxx-8000.app.github.dev
```

---

## ¿Qué archivos se modifican?

**Ninguno.** La visibilidad del puerto es una configuración de GitHub Codespaces, no del proyecto Django. No se modifica ningún archivo del repositorio.

Cuando ejecutás el comando `gh codespace ports visibility`, GitHub actualiza la configuración del entorno de Codespaces en la nube. No hay archivos locales que cambiar.

---

## ¿Afecta en algo al código?

No. El servidor Django sigue corriendo en `0.0.0.0:8000` escuchando en todas las interfaces. El cambio de visibilidad solo controla si el proxy de Codespaces permite conexiones externas.

- **Private** — solo vos (autenticado en GitHub) podés acceder
- **Public** — cualquiera con el link puede acceder (sin autenticación)

Ambos modos usan HTTPS, y el servidor Django no necesita reiniciarse ni reconfigurarse al cambiar.

---

## URL según el modo

| Modo | URL |
|---|---|
| Private | `https://<nombre>-8000.app.github.dev` |
| Public | `https://<nombre>-8000.app.github.dev` |

La URL es la misma. La diferencia está en quién puede abrirla.
