import json
import math
import socket
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.shortcuts import render

# --- Configuración de la API (FastAPI) ---
API_URL = "http://127.0.0.1:8000/predict"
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
        return None, f"El área debe estar entre {AREA_MIN} y {formato_numero(AREA_MAX)} m²."
    return area, None


def consultar_api(area: float) -> float:
    """Envía el área a FastAPI y devuelve el precio estimado."""
    cuerpo = json.dumps({"terreno_m2": area}).encode("utf-8")
    peticion = Request(
        API_URL,
        data=cuerpo,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(peticion, timeout=TIMEOUT_SEGUNDOS) as respuesta:
        datos = json.load(respuesta)
    return float(datos["precio_estimado_cop"])


def home(request):
    contexto = {"area_texto": "80", "lado": 40}

    if request.method == "POST":
        texto = request.POST.get("terreno_m2", "")
        contexto["area_texto"] = texto
        area, error = validar_area(texto)

        if not error:
            try:
                precio = consultar_api(area)
                if precio <= 0:
                    error = "El modelo no da un valor válido para esta área. Prueba con un terreno más grande."
                else:
                    contexto["resultado"] = {
                        "area": formato_numero(area),
                        "precio": formato_cop(precio),
                    }
                    # El cuadro del plano crece con los m² (40 a 110 px)
                    contexto["lado"] = min(110, round(40 + math.sqrt(area) * 4))
            except HTTPError:
                error = "La API devolvió un error. Revisa los datos e intenta de nuevo."
            except (socket.timeout, TimeoutError):
                error = "La API tardó demasiado. Intenta de nuevo."
            except URLError:
                error = "No se pudo conectar con la API. Verifica que esté encendida."
            except (KeyError, ValueError, TypeError):
                error = "La API respondió con un formato inesperado."

        contexto["error"] = error

    return render(request, "index.html", contexto)