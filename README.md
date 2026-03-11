# API sencilla para generar thumbnails de video

Esta API recibe un video y devuelve una imagen JPEG (thumbnail) extraida de un segundo especifico del video.

## 1) Instalar dependencias

```bash
pip install -r requirements.txt
```

## 2) Ejecutar la API

```bash
uvicorn main:app --reload
```

La API quedara disponible en:

- `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## 3) Endpoint

- `POST /thumbnail`

### Parametros

- `video` (archivo, requerido): el video a procesar
- `second` (query, opcional): segundo desde donde capturar el frame (default `1.0`)

### Ejemplo con cURL

```bash
curl -X POST "http://127.0.0.1:8000/thumbnail?second=2.5" \
  -H "accept: image/jpeg" \
  -H "Content-Type: multipart/form-data" \
  -F "video=@mi_video.mp4" \
  --output thumbnail.jpg
```

## Health check en Render

1. En tu servicio de Render, ve a `Settings`.
2. En `Health Check Path`, configura: `/health`.
3. Guarda cambios y redeploy.

Puedes probar localmente:

```bash
curl http://127.0.0.1:8000/health
```
