# Ecosistema de Ciencia de Datos y Machine Learning (`t3_ml`)

Repositorio con cinco módulos: ingesta de datos, clasificación médica con Random Forest, estimador de precios de terrenos con regresión lineal (FastAPI + Django), chatbot de Telegram y visión por computadora.

## Autora

| | |
|---|---|
| **Nombre** | Alejandra Londoño Cantero |
| **Ficha** | 33494620 |
| **Tecnología** | Análisis y Desarrollo de Software |

## Demos desplegadas

| Módulo | Enlace |
|---|---|
| Random Forest (Streamlit) | https://t3mlenfermedad.streamlit.app/ |
| Regresión lineal: frontend | https://enthusiastic-abundance-production-797b3bb5.up.railway.app |
| Regresión lineal: backend | https://t3ml-production-fe3e2218.up.railway.app |
| Backend: estado del modelo (`GET /predict`) | https://t3ml-production-fe3e2218.up.railway.app/predict |
| Backend: documentación (`/docs`) | https://t3ml-production-fe3e2218.up.railway.app/docs |
| Visión por computadora (Vercel) | https://t3-ml-delta.vercel.app |

> La raíz del backend no tiene ruta y responde `{"detail":"Not Found"}`. Es normal: la API está en `/predict` y `/docs`.

## Estructura del proyecto

```text
t3_ml/
├── data_load/                     # Módulo 1: datasets y notebooks de ingesta
├── ml_models/
│   ├── random_forest/             # Módulo 2
│   │   ├── data/
│   │   │   └── dataset_medico_ampliado.csv
│   │   ├── models/
│   │   │   └── modelo_random_forest_ampliado.pkl
│   │   ├── 1.Crear_dataset.py
│   │   ├── 2.Entrenar_modelo.py
│   │   ├── 3.Predecir_enfermedad.py
│   │   └── requirements.txt
│   │
│   ├── linear_regression/         # Módulo 3
│   │   ├── backend/
│   │   │   ├── model/             # linear_model.joblib (lo genera train.py)
│   │   │   ├── Dockerfile
│   │   │   ├── main.py
│   │   │   ├── requirements.txt
│   │   │   └── train.py
│   │   └── frontend/
│   │       ├── config/            # settings.py, urls.py, views.py, wsgi.py...
│   │       ├── static/css/styles.css
│   │       ├── templates/index.html
│   │       ├── Dockerfile
│   │       ├── manage.py
│   │       └── requirements.txt
│   │
│   ├── chatbot/                   # Módulo 4
│   └── computer_vision/           # Módulo 5
│
├── .gitignore
└── README.md
```

## Tecnologías

Python 3.12 · Pandas · NumPy · Scikit-learn · Imbalanced-learn · Joblib · Streamlit · Plotly · FastAPI · Uvicorn · Pydantic · Django · WhiteNoise · Gunicorn · pyTelegramBotAPI · Docker · Railway · Vercel · Streamlit Community Cloud

## Instalación

Requiere Python 3.12 o superior (Django 6.1 lo exige).

```bash
git clone URL_DEL_REPOSITORIO
cd t3_ml
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows
# source .venv/bin/activate       # Linux / macOS
```

Dependencias por módulo:

```bash
pip install jupyter pandas openpyxl requests beautifulsoup4 imbalanced-learn   # Módulo 1
pip install -r ml_models/random_forest/requirements.txt                        # Módulo 2
pip install -r ml_models/linear_regression/backend/requirements.txt            # Módulo 3 (API)
pip install -r ml_models/linear_regression/frontend/requirements.txt           # Módulo 3 (web)
pip install pyTelegramBotAPI                                                   # Módulo 4
```

> Si Windows bloquea ejecutables como `uvicorn.exe` o `pip.exe`, usa `python -m uvicorn` y `python -m pip`.

## Módulo 1: Ingesta de datos

Cuatro notebooks sobre un dataset de ventas (1.000 registros: `fecha`, `ciudad`, `categoria`, `producto`, `cantidad`, `precio_unitario`, `total_venta`):

- `1.load_excel.ipynb`: lectura de Excel, nulos, duplicados, codificación, escalado y SMOTE.
- `2.load_csv.ipynb`: lectura de CSV, variable objetivo `venta_alta`, características de fecha, división 80/20 y SMOTE solo en entrenamiento.
- `3.load_api.ipynb`: estructuración de JSON con `pd.json_normalize()` (simula una API).
- `4.load_webscraping.ipynb`: extracción de una tabla HTML con BeautifulSoup4.

Los notebooks necesitan `dataset_ventas.csv`, `.xlsx`, `.json` y `.html` junto a ellos. Ejecuta con `jupyter notebook`.

## Módulo 2: Clasificación médica con Random Forest

Clasifica cinco diagnósticos (`infarto`, `neumonia`, `gripe`, `ansiedad`, `gastroenteritis`) con 34 variables sobre un dataset sintético de 5.000 registros.

| Script | Función |
|---|---|
| `1.Crear_dataset.py` | Genera el dataset en `data/`. |
| `2.Entrenar_modelo.py` | Entrena un `RandomForestClassifier` (200 árboles, división 70/30) y guarda el `.pkl` en `models/`. |
| `3.Predecir_enfermedad.py` | App Streamlit con predicción, urgencia y gráfico de probabilidades. |

Desde la raíz del repositorio:

```bash
python ml_models/random_forest/1.Crear_dataset.py
python ml_models/random_forest/2.Entrenar_modelo.py
streamlit run ml_models/random_forest/3.Predecir_enfermedad.py
```

## Módulo 3: Estimador de precios de terrenos

Estima el valor de un terreno en pesos colombianos (COP) a partir de sus m². Una API FastAPI sirve el modelo y una aplicación Django (sin JavaScript) la consume.

**Backend.** `train.py` entrena un `LinearRegression` con 9 puntos (70 a 150 m²) y guarda `model/linear_model.joblib`. El `Dockerfile` entrena el modelo durante el build.

| Método | Endpoint | Función |
|---|---|---|
| GET | `/predict` | Devuelve el modelo cargado (`{"modelo": "LinearRegression"}`). |
| POST | `/predict` | Recibe el área y devuelve el precio estimado. |
| GET | `/docs` | Documentación interactiva. |

```json
// Solicitud
{ "terreno_m2": 80.0 }

// Respuesta
{ "terreno_m2": 80.0, "precio_estimado_cop": 754555555.56 }
```

**Frontend.** `config/views.py` valida el área (1 a 10.000 m²), llama a la API, formatea el resultado en COP y dibuja un SVG con una vista aérea del lote. Muestra mensajes claros si la API falla. Diseño responsivo con buenas prácticas de accesibilidad y SEO para Lighthouse.

**Ejecución local** (dos terminales):

```bash
# Terminal 1: API
cd ml_models/linear_regression/backend
python train.py
python -m uvicorn main:app --reload --port 8000

# Terminal 2: web
cd ml_models/linear_regression/frontend
python manage.py runserver 8001
```

Abre `http://127.0.0.1:8001`. Con Docker (`docker build -t terrain-price-api .` y `docker run -p 8080:8080 terrain-price-api`), define antes `API_URL=http://127.0.0.1:8080/predict`.

**Despliegue en Railway.** Dos servicios del mismo repositorio, cada uno con su `Dockerfile`:

| Servicio | Root Directory | Variables |
|---|---|---|
| `backend` | `/ml_models/linear_regression/backend` | Ninguna (Railway define `PORT`). |
| `frontend` | `/ml_models/linear_regression/frontend` | `API_URL`, `SECRET_KEY`, `DEBUG` |

Despliega primero el backend, genera su dominio y luego configura el frontend (ver variables abajo).

## Módulo 4: Chatbot en Telegram

Bot con `pyTelegramBotAPI` y *long polling*: comandos `/start`, `/menu`, `/hora` y `/help`, menú con botones en línea y respuestas automáticas por palabras clave.

```powershell
$env:TELEGRAM_TOKEN="tu_token_de_botfather"      # Linux/macOS: export TELEGRAM_TOKEN=...
python ml_models/chatbot/bot.py
```

## Módulo 5: Visión por computadora

Aplicación ubicada en `ml_models/computer_vision/` y desplegada en Vercel: https://t3-ml-delta.vercel.app

## Variables de entorno

| Servicio | Variable | Valor |
|---|---|---|
| Frontend Django | `API_URL` | URL completa terminada en `/predict`. En Railway: `https://${{backend.RAILWAY_PUBLIC_DOMAIN}}/predict` (`backend` es el nombre del servicio). Por defecto: `http://127.0.0.1:8000/predict`. |
| Frontend Django | `SECRET_KEY` | Cadena aleatoria: `python -c "import secrets; print(secrets.token_urlsafe(50))"`. |
| Frontend Django | `DEBUG` | `False` en producción (en local es `True` por defecto). |
| Chatbot | `TELEGRAM_TOKEN` | Token de BotFather. |

No subas tokens, claves ni archivos `.env` al repositorio.

## Problemas comunes

| Problema | Solución |
|---|---|
| «No se pudo conectar con la API» | Revisa que la API esté activa y que `API_URL` tenga `https://`, el dominio correcto y `/predict`. Tras cambiar variables, vuelve a desplegar. |
| `WSGI application could not be loaded` | Instala las dependencias del frontend (falta `whitenoise`). |
| Página sin estilos en producción | Revisa WhiteNoise en `MIDDLEWARE` y `STATIC_ROOT` en `settings.py`. |
| Error 400 o 403 en Railway | Revisa `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` en `settings.py`. |
| `FileNotFoundError` con datasets o modelos | Ejecuta desde la raíz y genera el dataset o entrena el modelo si no existe. |

## Limitaciones

- **Clasificación médica:** usa datos sintéticos; no demuestra rendimiento clínico real y no sirve para diagnosticar ni decidir tratamientos.
- **Precio de terrenos:** el modelo se entrenó con solo 9 datos (70 a 150 m²). Fuera de ese rango es poco confiable y por debajo de unos 57 m² el precio sale negativo (el frontend lo avisa). No es un avalúo oficial.
- **Chatbot:** responde solo a los comandos y palabras clave definidos en el código.

---

**Autora:** Alejandra Londoño Cantero · **Ficha:** 33494620 · **Tecnología:** Análisis y Desarrollo de Software