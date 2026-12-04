
import json
import math
import os
import socket
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.shortcuts import render


# --- Configuración de la API (FastAPI) ---
API_URL = os.getenv(
    "API_URL",
    "https://t3ml-production-fe3e2218.up.railway.app/predict"
)

AREA_MIN = 1
AREA_MAX = 10000
TIMEOUT_SEGUNDOS = 10


def formato_numero(valor: float) -> str:
    """80.5 -> '80,5' | 1234 -> '1.234' (formato colombiano)."""
    texto = f"{valor:,.2f}".rstrip("0").rstrip(".")
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def formato_cop(valor: float) -> str:
    """1234567.8 -> '$ 1.234.568'."""
    return "$ " + f"{valor:,.0f}".replace(",", ".")


def validar_area(texto: str):
    """Devuelve (area, error). Si hay error, area es None."""
    texto = texto.strip().replace(",", ".")

    if not texto:
        return None, "Escribe los metros cuadrados."

    try:
        area = float(texto)
    except ValueError:
        return None, "Escribe un número válido."

    if not math.isfinite(area):
        return None, "Escribe un número válido."

    if not AREA_MIN <= area <= AREA_MAX:
        return None, (
            f"El área debe estar entre {AREA_MIN} "
            f"y {formato_numero(AREA_MAX)} m²."
        )

    return area, None


def consultar_api(area: float) -> float:
    """Envía el área a FastAPI y devuelve el precio estimado."""

    cuerpo = json.dumps({
        "terreno_m2": area
    }).encode("utf-8")

    peticion = Request(
        API_URL,
        data=cuerpo,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json"
        },
        method="POST",
    )

    with urlopen(
        peticion,
        timeout=TIMEOUT_SEGUNDOS
    ) as respuesta:
        datos = json.load(respuesta)

    return float(datos["precio_estimado_cop"])


def construir_lote(area=None) -> dict:
    """
    Calcula las coordenadas del dibujo (vista aérea de un lote
    cuadrado equivalente). Se dibuja centrado en un lienzo de 320 x 240.
    """

    cx, cy = 160, 124

    if area is None:
        lado_px, lado_m, etiqueta = 70, None, "—"
    else:
        lado_m = math.sqrt(area)

        # Escala logarítmica
        lado_px = round(
            min(150, 55 + 24 * math.log10(max(area, 1)))
        )

        etiqueta = formato_numero(area)

    x = cx - lado_px // 2
    y = cy - lado_px // 2

    return {
        "x": x,
        "y": y,
        "lado": lado_px,
        "x2": x + lado_px,
        "y2": y + lado_px,
        "cx": cx,
        "cy": cy,
        "cota_arriba": y - 14,
        "cota_izq": x - 14,
        "texto_arriba": y - 20,
        "texto_izq": x - 20,
        "medida": (
            f"{formato_numero(round(lado_m, 2))} m"
            if lado_m else ""
        ),
        "etiqueta": etiqueta,
    }


def home(request):
    contexto = {
        "area_texto": "80",
        "lote": construir_lote(80)
    }

    if request.method == "POST":

        texto = request.POST.get("terreno_m2", "")
        contexto["area_texto"] = texto

        area, error = validar_area(texto)

        contexto["lote"] = construir_lote(area)

        if not error:
            try:
                precio = consultar_api(area)

                if not math.isfinite(precio) or precio <= 0:
                    error = (
                        "El modelo no da un valor válido para esta área. "
                        "Prueba con un terreno más grande."
                    )

                else:
                    contexto["resultado"] = {
                        "area": formato_numero(area),
                        "precio": formato_cop(precio),
                    }

            except HTTPError as e:
                error = (
                    f"La API devolvió un error HTTP ({e.code}). "
                    "Revisa el backend."
                )

            except (socket.timeout, TimeoutError):
                error = (
                    "La API tardó demasiado. "
                    "Intenta de nuevo."
                )

            except URLError as e:
                error = (
                    "No se pudo conectar con la API. "
                    "Verifica que el backend esté funcionando. "
                    f"Detalle: {e.reason}"
                )

            except (KeyError, ValueError, TypeError, json.JSONDecodeError):
                error = (
                    "La API respondió con un formato inesperado."
                )

        contexto["error"] = error

    return render(request, "index.html", contexto)
