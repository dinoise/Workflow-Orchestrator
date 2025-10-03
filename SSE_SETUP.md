# Server-Sent Events (SSE) - Configuración

## Implementación Completada ✅

Se ha implementado Server-Sent Events para actualizaciones en tiempo real de las ejecuciones de workflow.

### Archivos Modificados:

1. **Backend:**
   - `app/routes/workflow_routes.py` - Nueva ruta `/api/workflow-executions/<id>/stream`
   - `app/controllers/workflow_controller.py` - Método `stream_execution()` con generador SSE

2. **Frontend:**
   - `app/templates/execution_detail.html` - Indicador "En vivo"
   - `app/static/js/execution_detail.js` - Cliente EventSource para SSE

### Cómo Funciona:

1. El cliente se conecta a `/api/workflow-executions/{id}/stream`
2. El servidor envía actualizaciones cada 2 segundos si hay cambios
3. Se cierra automáticamente cuando la ejecución termina
4. Timeout de 10 minutos máximo

---

## ⚠️ IMPORTANTE: Configuración de Gunicorn

Para que SSE funcione correctamente, **debes usar workers asíncronos**:

### Opción 1: gevent (Recomendado)

```bash
pip install gevent
gunicorn --worker-class gevent -w 1 -b 0.0.0.0:8080 app.main:app
```

### Opción 2: eventlet

```bash
pip install eventlet
gunicorn --worker-class eventlet -w 1 -b 0.0.0.0:8080 app.main:app
```

### ⚠️ NO usar workers síncronos

```bash
# ❌ ESTO NO FUNCIONARÁ CON SSE
gunicorn -w 4 app.main:app
```

---

## Configuración para Cloud Run

Si estás usando Cloud Run, actualiza tu `Dockerfile` o comando de inicio:

### Dockerfile
```dockerfile
CMD exec gunicorn --worker-class gevent -w 1 --bind :$PORT app.main:app
```

### requirements.txt
Agrega:
```
gevent>=23.9.1
```

---

## Configuración de Timeouts

### Cloud Run
El timeout por defecto es 5 minutos. Si necesitas más:

```yaml
# cloudbuild.yaml o configuración de Cloud Run
timeout: 600s  # 10 minutos
```

### Nginx (si aplica)
```nginx
location /api/workflow-executions {
    proxy_pass http://backend;
    proxy_read_timeout 600s;
    proxy_buffering off;  # IMPORTANTE para SSE
    proxy_set_header Connection '';
    proxy_http_version 1.1;
}
```

---

## Testing Local

1. Instala gevent:
   ```bash
   pip install gevent
   ```

2. Ejecuta con Gunicorn:
   ```bash
   gunicorn --worker-class gevent -w 1 -b 0.0.0.0:8080 app.main:app
   ```

3. Abre el navegador y ve a una ejecución
4. Deberías ver el badge "En vivo" 🟢 mientras la ejecución está activa

---

## Características Implementadas:

✅ Actualizaciones en tiempo real sin recargar página
✅ Indicador visual "En vivo" con animación
✅ Reconexión automática en caso de error (EventSource)
✅ Cierre automático cuando termina la ejecución
✅ Manejo de errores y timeouts
✅ Optimización: solo envía datos cuando hay cambios
✅ Limpieza de conexión al cerrar página

---

## Monitoreo y Debug

### Ver conexiones SSE activas:
```python
# En el servidor, puedes agregar logging:
print(f"SSE connection opened for execution {execution_id}")
```

### En el navegador:
```javascript
// Abre DevTools > Network > Filter: EventStream
// Verás las actualizaciones en tiempo real
```

---

## Notas Importantes:

1. **Workers**: Solo usa 1 worker con gevent/eventlet (no más)
2. **Buffering**: Desactiva buffering en proxies (nginx, etc.)
3. **Timeout**: Ajusta según tus necesidades (default: 10 min)
4. **Escalabilidad**: Para muchos usuarios, considera Redis pub/sub

---

## Troubleshooting:

### No recibo actualizaciones
- Verifica que uses `gevent` o `eventlet` worker class
- Revisa que no haya proxies con buffering activado
- Checa los logs del servidor

### Timeout muy pronto
- Aumenta `max_duration` en `stream_execution()`
- Ajusta timeout de Cloud Run/nginx

### Muchas conexiones activas
- Considera implementar Redis pub/sub
- Limita conexiones por usuario
