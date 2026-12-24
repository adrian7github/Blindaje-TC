# Blindaje TC 1.0 RC9

## Inicio sin instalación

Abra Blindaje-TC-v1.0-RC9.html directamente con Chrome o Edge. También puede extraer el ZIP completo y ejecutar Iniciar-TC.cmd en Windows. Este acceso abre el HTML y termina. Es normal que desaparezca la consola si se abre el navegador. No necesita Python para editar, guardar proyectos ni imprimir memorias.

## Contraste opcional

Extraiga el ZIP en una carpeta con permisos de escritura. Contraste-Python.cmd busca Python 3.13 o 3.12, crea un entorno local y descarga Streamlit si hace falta. La primera instalación necesita internet. Si falla, consulte diagnostico-TC.txt y los mensajes de la ventana. La ejecución de Streamlit muestra los errores del servidor en consola. No se ha probado el lanzador en Windows. El entorno de prueba fue Python 3.12 en Linux.

La pestaña Calculadora y memoria integra el editor HTML. Pulse Enviar cálculo actual a Python y espere a que finalice la actualización antes de abrir Contraste Python. Con la carga al 100 % se comparan K, B, los espesores de Pb y concreto, el kerma ponderado y la evaluación de P. Cada envío sustituye la copia anterior. Mantenga marcada la casilla Usar el último envío. Para consultar otro archivo o ejemplo, desmárquela.

La comparación cubre el cálculo nominal. Los anexos se ejecutan en JavaScript. Si el navegador restringe la impresión integrada, abra el archivo HTML independiente e importe su proyecto JSON. El informe incluido corresponde a RC1 y describe el motor conservado en RC2. No se ha efectuado validación experimental.


Versión de prueba para estudiar el cálculo de barreras de tomografía. Requiere revisión independiente y contrastes con el equipo y la normativa aplicable antes de cualquier uso profesional.

## Calculadora sin conexión

Abra Blindaje-TC-v1.0-RC9.html en Chrome o Edge. El archivo funciona por sí solo. Las tres rutas incluyen ejemplos. Cambie los parámetros, revise las unidades y quite las filas que no correspondan al proyecto. El campo P se expresa en mGy de kerma en aire por semana. No introduzca una restricción anual en mSv directamente. El selector de kVp cambia la curva y no corrige los datos de carga.

Guarde el proyecto JSON antes de cerrar. Se conserva el formato TC09 y se admiten TC07 y TC08. Se guardan las lecturas del mapa, pero se debe volver a seleccionar la imagen. Evite incluir identificadores de pacientes. La opción Memoria imprime un borrador en A4. La comparación CTDI con DLP requiere el DLP por serie de las mismas adquisiciones. Para la ruta DLP por examen sume las fases una sola vez.

## Contraste local con Streamlit

Descomprima el paquete. En Windows, abra PowerShell dentro de la carpeta que contiene app.py. Se probó con Python 3.12 y Streamlit 1.69.0. La instalación inicial requiere acceso a los paquetes de Python.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Para macOS o Linux ejecute python3 -m venv .venv y use .venv/bin/python en los dos comandos posteriores. Detenga el servidor con Ctrl+C. La aplicación lee la ruta activa de cada proyecto y permite variar su carga. Deje el control en 100 % para contrastar los resultados del HTML. Los JSON de resultados de Streamlit no son archivos de proyecto. En el HTML se editan las entradas, se prepara el plano y se generan los anexos y el PDF.

## Reproducción

Ejecute los comandos dentro de la carpeta del proyecto usando el intérprete del entorno virtual.

```
python -m unittest -v test_motor
python -m pip install playwright
python -m playwright install chromium
python contraste.py
python interfaz.py
```

Los tres últimos comandos requieren Chromium. Para usar una instalación existente defina CHROMIUM con la ruta del ejecutable y omita la instalación del navegador. El contraste regenera los cuatro JSON de ejemplo, por lo que debe guardar con otro nombre los cambios personales. Las pruebas de interfaz crean sus propios archivos temporales.

- caso0.json reproduce el ejemplo de CTDI periférico del NCRP 147.
- caso1.json reproduce el ejemplo de DLP del NCRP 147.
- caso2.json usa un mapa ficticio para verificar unidades y normalización.
- caso3.json reproduce el kerma en B del ejemplo del OIEA. Los valores efectivos de DLP incorporan el factor de repetición del ejercicio. No aplique el factor de nuevo.

El informe de verificación se distribuye por separado. La concordancia numérica no evalúa incertidumbres experimentales, anisotropía real, huecos, juntas ni blindajes compuestos.
En RC9 el módulo de ladrillo se ejecuta en HTML y Python. La comparación de ladrillo es manual. No hay curva experimental precargada. Ejecute python -m unittest test_motor test_ladrillo.
Mortero baritado usa la misma interpolación local con datos propios. Comparación manual. Ejecutar también python -m unittest test_mortero.
Biblioteca de materiales. Introduzca la curva en Ladrillo o Mortero, complete la ficha en Biblioteca, pulse Registrar curva actual y guarde el proyecto JSON. El PDF incluye las fichas activas. El registro no certifica la calidad de los datos.
