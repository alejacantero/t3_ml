import joblib
from pathlib import Path
import numpy as np
from sklearn.linear_model import LinearRegression
# Para graficar en tu PC, descomenta el bloque de abajo e instala matplotlib:
# import matplotlib.pyplot as plt

# Predecir precios de viviendas segun la superficie en m2

# Datos de entrenamiento X y Y
x = np.array([[70], [80], [90], [100], [110], [120], [130], [140], [150]])  # metros cuadrados de superficie
y = np.array([420000000, 800000000, 900000000, 1500000000, 1800000000, 2100000000, 2400000000, 2700000000, 3000000000])  # precios en pesos

# Entrenar el modelo de regresion lineal
model = LinearRegression()
model.fit(x, y)

# #predicciones de prueba
# y_pred = model.predict(x)

# #imprimir los coeficientes del modelo
# print("El coeficiente de regrecion: ", model.coef_[0])
# print("El término independiente: ", model.intercept_)

# # Graficar datos reales
# plt.scatter(x,y, color = 'red', label ='Datos reales')

# #graficar la linea de regresion
# plt.plot(x,y_pred, color ='blue', label = 'Linea de regresion ')

# #agregar etiquetas y titulo
# plt.xlabel('Superficie (m2)')
# plt.ylabel('Precio (cop)')
# plt.title('Regresion lineal: precio de viviendas segun la superficie (m2)')
# plt.legend()
# plt.grid(True)
# #mostrar la grafica
# plt.show()

# Guardar (serializar) el modelo entrenado en el archivo
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "linear_model.joblib"
MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)  # crea la carpeta si no existe

joblib.dump(model, MODEL_PATH)
print(f"Modelo guardado en {MODEL_PATH}")