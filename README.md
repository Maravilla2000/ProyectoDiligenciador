# Generador de diligencias

## Crear el ejecutable para Windows

En una computadora Windows con Python instalado:

1. Abra una terminal en esta carpeta.
2. Instale los requisitos de compilación:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Ejecute `build_windows.bat`.
4. Comparta `dist\GeneradorDiligencias.exe`.

La computadora de destino no necesita tener Python instalado. Al abrir el
ejecutable se inicia la aplicación y se abre en el navegador. Para generar
documentos, las plantillas Word y Excel ya están incluidas dentro del ejecutable.
Cada persona detenida también genera su propio cuadro Excel; los cuadros se
incluyen en el expediente ZIP junto con los documentos Word. Si hay más de dos
víctimas, las adicionales se listan en una hoja complementaria del mismo Excel.
Mantenga abierta la ventana de consola mientras use la aplicación; al cerrarla,
se detiene el servidor local.

## Administrar captores

En la sección **Administrar captores** de la aplicación puede agregar, modificar
o eliminar agentes. El nombre y el grado son obligatorios; los datos ONI pueden
completarse o actualizarse al editar. Los cambios se guardan automáticamente en
`captores.json`, junto a la aplicación (o al ejecutable), y se conservan para
próximos usos. No elimine ese archivo si desea conservar el catálogo actualizado.

## Estructura del proyecto

La aplicación está organizada en el paquete `diligenciador/`: `interfaz/`
contiene los formularios, `servicios/` administra los captores y prepara los
expedientes, y `aplicacion.py` coordina el flujo. `app.py` es únicamente el
punto de entrada de Streamlit. Los módulos del paquete están incluidos en la
configuración de PyInstaller.
