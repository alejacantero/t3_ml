import cv2
import numpy as np
import base64
import json

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST


# Cargar clasificador de rostros
cascade = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

face_cascade = cv2.CascadeClassifier(cascade)


def inicio(request):
    return render(request, "camara/index.html")


@require_POST
def detectar(request):

    try:
        datos = json.loads(request.body)

        imagen_base64 = datos.get("imagen", "")

        if not imagen_base64.startswith("data:image/"):
            return JsonResponse(
                {"error": "Imagen no válida"},
                status=400
            )

        contenido = imagen_base64.split(",", 1)[1]

        if len(contenido) > 4 * 1024 * 1024:
            return JsonResponse(
                {"error": "Imagen demasiado grande"},
                status=413
            )

        imagen_bytes = base64.b64decode(
            contenido,
            validate=True
        )

        imagen_array = np.frombuffer(
            imagen_bytes,
            dtype=np.uint8
        )

        image = cv2.imdecode(
            imagen_array,
            cv2.IMREAD_COLOR
        )

        if image is None:
            return JsonResponse(
                {"error": "No se pudo leer la imagen"},
                status=400
            )

        # Convertir de BGR a escala de grises
        gray_img = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY
        )

        # Detectar rostros
        faces = face_cascade.detectMultiScale(
            gray_img,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(40, 40)
        )

        # Dibujar rectángulos sobre los rostros
        for (x, y, w, h) in faces:

            cv2.rectangle(
                image,
                (x, y),
                (x + w, y + h),
                (255, 0, 0),
                2
            )

        # Convertir imagen procesada a JPEG
        resultado, buffer = cv2.imencode(
            ".jpg",
            image
        )

        if not resultado:
            return JsonResponse(
                {"error": "Error al procesar la imagen"},
                status=500
            )

        imagen_resultado = base64.b64encode(
            buffer
        ).decode("utf-8")

        return JsonResponse({
            "rostros": len(faces),
            "imagen": imagen_resultado
        })

    except (ValueError, TypeError, KeyError, json.JSONDecodeError):
        return JsonResponse(
            {"error": "Datos de imagen incorrectos"},
            status=400
        )

    except Exception:
        return JsonResponse(
            {"error": "No se pudo procesar la imagen"},
            status=500
        )