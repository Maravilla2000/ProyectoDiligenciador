from datetime import date, time

from openpyxl import load_workbook

from excel_generator import generar_cuadros_excel


def test_genera_un_cuadro_limpio_por_cada_imputado(tmp_path):
    datos_caso = {
        "codigo_expediente": "123-2026",
        "fecha_acta_excel": date(2026, 10, 20),
        "fecha_generacion_excel": date(2026, 11, 4),
        "hora_acta_excel": time(14, 5),
        "nombre_agente_1": "AGENTE DE PRUEBA",
        "grado_agente_1": "CABO",
        "oni_agente_1_numeros": "12345",
        "unidad_policial": "UNIDAD DE PRUEBA",
        "lugar_resguardo": "BARTOLINAS DE PRUEBA",
        "lugar_hecho": "LUGAR DEL HECHO DE PRUEBA",
        "lista_imputados": [
            {
                "Nombre": "PERSONA DETENIDA UNO",
                "Fecha_Nac": "01/01/1990",
                "Edad": "36",
                "Género": "Masculino",
                "Identidad": "texto convertido",
                "Identidad_Original": "01010101-1",
                "Profesion": "OFICIO DE PRUEBA",
                "Residencia": "RESIDENCIA DE PRUEBA",
                "Padre": "PADRE DE PRUEBA",
                "Madre": "MADRE DE PRUEBA",
                "Delito": "DELITO DE PRUEBA",
            },
            {
                "Nombre": "PERSONA DETENIDA DOS",
                "Edad": "40",
                "Género": "Femenino",
                "Identidad": "",
                "Delito": "OTRO DELITO DE PRUEBA",
            },
        ],
        "lista_victimas": [
            {"Nombre": "VICTIMA DE PRUEBA", "Edad": "25", "Género": "Femenino"},
            {"Nombre": "SEGUNDA VICTIMA DE PRUEBA", "Edad": "26", "Género": "Masculino"},
            {"Nombre": "TERCERA VICTIMA DE PRUEBA", "Edad": "27", "Género": "Femenino"},
        ],
    }

    rutas = generar_cuadros_excel(datos_caso, str(tmp_path))

    assert len(rutas) == 2
    assert len(set(rutas)) == 2
    for ruta in rutas:
        libro = load_workbook(ruta)
        hoja = libro.active
        assert hoja["D7"].value == "CANTÓN PUNTA REMEDIOS, 04/11/2026"
        assert hoja["A9"].value == "PNC.SO.112.3.4/123-2026"
        assert hoja["E28"].value.date() == date(2026, 10, 20)
        assert hoja["H28"].value == time(14, 5)
        assert hoja["B32"].value == "12345"
        assert hoja["D32"].value == "AGENTE DE PRUEBA"
        assert hoja["B29"].value == "LUGAR DEL HECHO DE PRUEBA"
        assert hoja["B38"].value == "VICTIMA DE PRUEBA"
        assert hoja["B40"].value == "SEGUNDA VICTIMA DE PRUEBA"
        assert hoja["B21"].value is None
        assert hoja["B28"].value is None
        assert len(hoja._images) == 1
        assert hoja["B19"].value in {"PERSONA DETENIDA UNO", "PERSONA DETENIDA DOS"}
        assert libro["Víctimas adicionales"]["B2"].value == "TERCERA VICTIMA DE PRUEBA"
        libro.close()

    primero = load_workbook(rutas[0])
    assert primero.active["D22"].value == "01010101-1"
    assert primero.active["B19"].value == "PERSONA DETENIDA UNO"
    primero.close()
