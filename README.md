# Predicción de precios de viviendas
Argenis Del Orbe — Programación IV

## Ejecución en Windows (PowerShell, desde la carpeta del proyecto)
Instala Python 3.13, VS Code con extensiones Python y Jupyter, Git y Docker Desktop (con WSL2 si lo solicita). Abre la carpeta completa en VS Code.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/main.py
.\.venv\Scripts\python.exe src/train_model.py
.\.venv\Scripts\python.exe -m ipykernel install --user --name viviendas --display-name "Python (viviendas)"
```
Abre notebooks/analisis_viviendas.ipynb, selecciona el kernel Python (viviendas) y Run All. El HTML interactivo se abre también directamente en el navegador. Los PNG y el HTML están en visualizations.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe src/app.py
```
En otra terminal:
```powershell
Invoke-RestMethod http://localhost:5000/health
Invoke-RestMethod http://localhost:5000/summary
Invoke-RestMethod -Method Post -Uri http://localhost:5000/predict -ContentType 'application/json' -InFile ejemplo.json
```
Detén Flask con Ctrl+C antes de iniciar Docker. Abre Docker Desktop y espera que arranque.
```powershell
docker build -t viviendas-api .
docker run --rm -p 5000:5000 viviendas-api
```
Repite las tres consultas anteriores en otra terminal. Alternativamente, detén el contenedor y ejecuta `docker compose up --build`; para detenerlo usa Ctrl+C y `docker compose down`.

## Diseño y resultados
CSV → extract.py → transform.py → load.py → SQLite → notebook y train_model.py → Flask → Docker. El DAG de Airflow 2.x representa las tres tareas; no es necesario para ejecutar main.py. 

Se eliminaron un duplicado exacto y una fila sin precio. Se imputó una habitación con la moda (1) y un área con la mediana (179). Quedaron 279 filas. La imputación de predictores del modelo se ajusta dentro de cada partición de entrenamiento. No se usa precio_por_m2 como predictor. Se seleccionó Regresión Lineal por menor MAE de validación cruzada, aunque Random Forest obtuvo mejores métricas en prueba. Los precios estimados no son tasaciones profesionales.

