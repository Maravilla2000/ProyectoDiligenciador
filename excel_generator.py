import os
import re

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill


NOMBRE_PLANTILLA_EXCEL = "plantilla_cuadro_personas_detenidas.xlsx"
CAMPOS_EXCEL = (
    "D7",
    "A9",
    "B19",
    "G19",
    "B20",
    "D20",
    "E20",
    "G20",
    "B21",
    "F21",
    "D22",
    "G22",
    "B23",
    "B24",
    "F24",
    "B25",
    "B26",
    "B28",
    "E28",
    "H28",
    "B29",
    "B30",
    "B31",
    "B32",
    "D32",
    "B34",
    "G34",
    "B35",
    "B36",
    "F36",
    "B38",
    "F38",
    "D39",
    "F39",
    "H39",
    "B40",
    "F40",
    "D41",
    "F41",
    "H41",
    "A43",
    "A48",
)


def _buscar_plantilla() -> str:
    ruta = os.path.join(os.path.dirname(__file__), NOMBRE_PLANTILLA_EXCEL)
    if not os.path.isfile(ruta):
        raise FileNotFoundError(f"No se encontró la plantilla de Excel: {ruta}")
    return ruta


def _valor_texto(datos: dict, campo: str) -> str:
    valor = datos.get(campo, "")
    return "" if valor is None else str(valor).strip()


def _nombre_archivo(indice: int, codigo_expediente: str) -> str:
    codigo = re.sub(r"[^A-Za-z0-9_-]+", "_", codigo_expediente).strip("_")
    sufijo = f"_{codigo}" if codigo else ""
    return f"Cuadro_Personas_Detenidas_{indice:02d}{sufijo}.xlsx"


def _rellenar_victima(hoja, victima: dict, fila: int) -> None:
    hoja[f"B{fila}"] = _valor_texto(victima, "Nombre")
    hoja[f"D{fila + 1}"] = _valor_texto(victima, "Edad")
    genero = _valor_texto(victima, "Género")
    hoja[f"F{fila + 1}"] = genero.upper() if genero else ""


def _crear_cuadro(
    plantilla: str,
    ruta_salida: str,
    datos_caso: dict,
    imputado: dict,
) -> None:
    libro = load_workbook(plantilla)
    try:
        hoja = libro.active
        for celda in CAMPOS_EXCEL:
            hoja[celda] = None

        fecha = datos_caso.get("fecha_acta_excel")
        fecha_generacion = datos_caso.get("fecha_generacion_excel")
        hora = datos_caso.get("hora_acta_excel")
        nombre_agente = _valor_texto(datos_caso, "nombre_agente_1")
        grado_agente = _valor_texto(datos_caso, "grado_agente_1")
        oni_agente = _valor_texto(datos_caso, "oni_agente_1_numeros")
        unidad = _valor_texto(datos_caso, "unidad_policial")
        lugar_resguardo = _valor_texto(datos_caso, "lugar_resguardo")

        hoja["D7"] = ", ".join(
            parte
            for parte in (
                "CANTÓN PUNTA REMEDIOS",
                fecha_generacion.strftime("%d/%m/%Y") if fecha_generacion else "",
            )
            if parte
        )
        prefijo_expediente = "PNC.SO.112.3.4/"
        codigo_expediente = _valor_texto(datos_caso, "codigo_expediente")
        if codigo_expediente.startswith(prefijo_expediente):
            codigo_expediente = codigo_expediente[len(prefijo_expediente):]
        hoja["A9"] = f"{prefijo_expediente}{codigo_expediente}"
        hoja["B19"] = _valor_texto(imputado, "Nombre")
        hoja["B20"] = _valor_texto(imputado, "Fecha_Nac")
        hoja["D20"] = _valor_texto(imputado, "Edad")
        genero = _valor_texto(imputado, "Género")
        hoja["E20"] = f"SEXO: {genero.upper()}" if genero else "SEXO:"
        hoja["G20"] = _valor_texto(imputado, "Alias")
        identidad = _valor_texto(imputado, "Identidad_Original") or _valor_texto(imputado, "Identidad")
        hoja["D22"] = identidad
        hoja["G22"] = _valor_texto(imputado, "Profesion")
        hoja["B23"] = _valor_texto(imputado, "Residencia")
        hoja["B25"] = _valor_texto(imputado, "Padre")
        hoja["B26"] = _valor_texto(imputado, "Madre")
        hoja["E28"] = fecha
        hoja["H28"] = hora
        hoja["B29"] = _valor_texto(datos_caso, "lugar_hecho")
        hoja["B31"] = unidad
        hoja["B32"] = oni_agente
        hoja["D32"] = nombre_agente
        hoja["B34"] = _valor_texto(imputado, "Delito")
        hoja["G34"] = fecha
        hoja["B35"] = _valor_texto(datos_caso, "lugar_hecho")
        hoja["A43"] = (
            f"DICHO IMPUTADO QUEDA EN RESGUARDO EN LAS {lugar_resguardo.upper()}."
            if lugar_resguardo
            else ""
        )
        pie_firma = " ".join(parte for parte in (grado_agente, f"ONI {oni_agente}" if oni_agente else "", nombre_agente) if parte)
        hoja["A48"] = "\n".join(parte for parte in (pie_firma, unidad) if parte)

        victimas = datos_caso.get("lista_victimas", [])
        if victimas:
            _rellenar_victima(hoja, victimas[0], 38)
        if len(victimas) > 1:
            _rellenar_victima(hoja, victimas[1], 40)
        if len(victimas) > 2:
            hoja_adicional = libro.create_sheet("Víctimas adicionales")
            encabezados = ("No.", "Nombre y apellidos", "Edad", "Género")
            for columna, encabezado in enumerate(encabezados, start=1):
                celda = hoja_adicional.cell(row=1, column=columna, value=encabezado)
                celda.font = Font(bold=True, color="FFFFFF")
                celda.fill = PatternFill(fill_type="solid", fgColor="1F4E78")
            hoja_adicional.column_dimensions["A"].width = 8
            hoja_adicional.column_dimensions["B"].width = 45
            hoja_adicional.column_dimensions["C"].width = 12
            hoja_adicional.column_dimensions["D"].width = 16
            for indice, victima in enumerate(victimas[2:], start=1):
                hoja_adicional.append((
                    indice,
                    _valor_texto(victima, "Nombre"),
                    _valor_texto(victima, "Edad"),
                    _valor_texto(victima, "Género"),
                ))
            hoja_adicional.freeze_panes = "A2"
            hoja_adicional.auto_filter.ref = hoja_adicional.dimensions

        if fecha:
            hoja["E28"].number_format = "dd/mm/yyyy"
            hoja["G34"].number_format = "dd/mm/yyyy"
        if hora:
            hoja["H28"].number_format = "hh:mm"

        libro.save(ruta_salida)
    finally:
        libro.close()


def generar_cuadros_excel(datos_caso: dict, carpeta_salida: str) -> list[str]:
    imputados = datos_caso.get("lista_imputados", [])
    if not imputados:
        return []

    plantilla = _buscar_plantilla()
    os.makedirs(carpeta_salida, exist_ok=True)
    codigo = _valor_texto(datos_caso, "codigo_expediente")
    archivos = []
    for indice, imputado in enumerate(imputados, start=1):
        nombre = _nombre_archivo(indice, codigo)
        ruta = os.path.join(carpeta_salida, nombre)
        _crear_cuadro(plantilla, ruta, datos_caso, imputado)
        archivos.append(ruta)
    return archivos
