from datetime import datetime
from zoneinfo import ZoneInfo

from generador import generar_paquete_diligencias, numero_a_letras


class ServicioExpedientes:
    def hora_a_letras(self, h: int) -> str:
        horas_dict = {
            0: "CERO",
            1: "UNA",
            2: "DOS",
            3: "TRES",
            4: "CUATRO",
            5: "CINCO",
            6: "SEIS",
            7: "SIETE",
            8: "OCHO",
            9: "NUEVE",
            10: "DIEZ",
            11: "ONCE",
            12: "DOCE",
            13: "TRECE",
            14: "CATORCE",
            15: "QUINCE",
            16: "DIECISEIS",
            17: "DIECISIETE",
            18: "DIECIOCHO",
            19: "DIECINUEVE",
            20: "VEINTE",
            21: "VEINTIUNO",
            22: "VEINTIDÓS",
            23: "VEINTITRÉS",
        }
        return horas_dict.get(h, str(h))


    def anio_a_letras(self, a: int) -> str:
        anios = {
            2024: "DOS MIL VEINTICUATRO",
            2025: "DOS MIL VEINTICINCO",
            2026: "DOS MIL VEINTISEIS",
        }
        return anios.get(a, f"DOS MIL {a % 100}")


    def validar_caso(self, imputados_lista: list[dict], victimas_lista: list[dict]) -> list[str]:
        errores = []
        if not imputados_lista:
            errores.append("Debe haber al menos un imputado.")
        for indice, imputado in enumerate(imputados_lista, start=1):
            if not imputado.get("Nombre", "").strip():
                errores.append(f"Imputado #{indice}: falta el Nombre.")
            if not imputado.get("Delito", "").strip():
                errores.append(f"Imputado #{indice}: falta el Delito.")
            if not imputado.get("Articulo_CP", "").strip():
                errores.append(f"Imputado #{indice}: falta el Artículo C.P.")
    
        if not victimas_lista:
            errores.append("Debe haber al menos una víctima.")
        for indice, victima in enumerate(victimas_lista, start=1):
            if not victima.get("Nombre", "").strip():
                errores.append(f"Víctima #{indice}: falta el Nombre.")
    
        return errores


    def construir_datos_caso(self, configuracion: dict, imputados_lista: list[dict], victimas_lista: list[dict], lugar_hecho: str, relato_hecho: str) -> dict:
        meses_lista = [
            "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO",
            "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE",
        ]
        fecha_acta = configuracion["fecha_acta_input"]
        hora_acta = configuracion["hora_acta_input"]
        fecha_generacion = datetime.now(ZoneInfo("America/El_Salvador")).date()
    
        return {
            "codigo_expediente": configuracion["codigo_expediente"],
            "lugar_acta": configuracion["lugar_acta"],
            "fecha_acta_excel": fecha_acta,
            "fecha_generacion_excel": fecha_generacion,
            "hora_acta_excel": hora_acta,
            "hora_acta_texto": self.hora_a_letras(hora_acta.hour),
            "minutos_acta_texto": numero_a_letras(hora_acta.minute),
            "dia_acta_texto": numero_a_letras(fecha_acta.day),
            "mes_acta_texto": meses_lista[fecha_acta.month - 1],
            "anio_acta_texto": self.anio_a_letras(fecha_acta.year),
            "nombre_agente_1": configuracion["nombre_agente_1"],
            "oni_agente_1": configuracion["oni_agente_1"],
            "oni_agente_1_numeros": configuracion["oni_agente_1_numeros"],
            "grado_agente_1": configuracion["grado_agente_1"],
            "nombre_agente_2": configuracion["nombre_agente_2"],
            "oni_agente_2": configuracion["oni_agente_2"],
            "cargo_nombre_agente_1": configuracion["cargo_nombre_agente_1"],
            "cargo_nombre_agente_2": configuracion["cargo_nombre_agente_2"],
            "relato_hecho": relato_hecho,
            "lugar_resguardo": configuracion["lugar_resguardo"],
            "unidad_policial": configuracion["unidad_policial"],
            "emisor_grado_nombre": configuracion["emisor_grado_nombre"],
            "numero_oficio": "S/N",
            "lugar_hecho": lugar_hecho,
            "fecha_oficio": f"{fecha_acta.day:02d} de {meses_lista[fecha_acta.month - 1].lower()} del {fecha_acta.year}",
            "fecha_hecho": f"{fecha_acta.day:02d}/{fecha_acta.month:02d}/{fecha_acta.year}",
            "hora_hecho": f"{hora_acta.hour:02d}:{hora_acta.minute:02d}",
            "nombre_investigador": configuracion["nombre_investigador"],
            "codigo_sati": configuracion["codigo_sati"],
            "lista_imputados": imputados_lista,
            "lista_victimas": victimas_lista,
        }

    def generar(self, datos_caso: dict) -> list[str]:
        return generar_paquete_diligencias(datos_caso)
