import json
import os
import sys

import streamlit as st

from catalogo import CATALOGO_AGENTES


class GestorCaptores:
    def ruta_archivo_captores(self) -> str:
        carpeta_aplicacion = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(carpeta_aplicacion, "captores.json")


    def cargar_captores(self) -> list[dict]:
        ruta = self.ruta_archivo_captores()
        if not os.path.exists(ruta):
            return [
                dict(captor)
                for captor in CATALOGO_AGENTES
                if captor["nombre"] != "OTRO / INGRESAR MANUALMENTE"
            ]
    
        with open(ruta, encoding="utf-8") as archivo:
            captores = json.load(archivo)
        if not isinstance(captores, list):
            raise ValueError("El archivo captores.json debe contener una lista de captores.")
    
        campos = ("grado", "nombre", "oni_letras", "oni_numeros")
        nombres_vistos = set()
        for indice, captor in enumerate(captores, start=1):
            if not isinstance(captor, dict) or any(not isinstance(captor.get(campo), str) for campo in campos):
                raise ValueError(f"El captor #{indice} en captores.json tiene datos incompletos o inválidos.")
            if not captor["nombre"].strip() or not captor["grado"].strip():
                raise ValueError(f"El captor #{indice} en captores.json debe tener nombre y grado.")
            nombre_normalizado = captor["nombre"].strip().casefold()
            if nombre_normalizado in nombres_vistos:
                raise ValueError("El archivo captores.json contiene nombres de captores duplicados.")
            nombres_vistos.add(nombre_normalizado)
        if not captores:
            raise ValueError("El archivo captores.json debe contener al menos un captor.")
    
        return [{campo: captor[campo] for campo in campos} for captor in captores]


    def guardar_captores(self, captores: list[dict]) -> None:
        with open(self.ruta_archivo_captores(), "w", encoding="utf-8") as archivo:
            json.dump(captores, archivo, ensure_ascii=False, indent=2)


    def obtener_nombres_agentes(self, captores: list[dict]) -> list[str]:
        return [captor["nombre"] for captor in captores]


    def buscar_agente_por_nombre(self, nombre: str, captores: list[dict]) -> dict:
        return next(captor for captor in captores if captor["nombre"] == nombre)


    def validar_datos_captor(self, grado: str, nombre: str, oni_letras: str, oni_numeros: str) -> dict:
        captor = {
            "grado": grado.strip(),
            "nombre": nombre.strip(),
            "oni_letras": oni_letras.strip(),
            "oni_numeros": oni_numeros.strip(),
        }
        if not captor["nombre"] or not captor["grado"]:
            raise ValueError("El nombre y el grado del captor son obligatorios.")
        return captor


    def render_gestion_captores(self, captores: list[dict]) -> None:
        with st.expander("Administrar captores (agregar, modificar o eliminar)"):
            st.caption(f"Los cambios se guardan en `{os.path.basename(self.ruta_archivo_captores())}` y estarán disponibles la próxima vez que abra la aplicación.")
            mensaje = st.session_state.pop("mensaje_captores", None)
            if mensaje:
                st.success(mensaje)
            tab_agregar, tab_modificar, tab_eliminar = st.tabs(["Agregar", "Modificar", "Eliminar"])
    
            with tab_agregar:
                with st.form("form_agregar_captor"):
                    grado_nuevo = st.text_input("Grado", key="nuevo_captor_grado")
                    nombre_nuevo = st.text_input("Nombre completo", key="nuevo_captor_nombre")
                    oni_letras_nuevo = st.text_input("ONI en letras", key="nuevo_captor_oni_letras")
                    oni_numeros_nuevo = st.text_input("ONI en números", key="nuevo_captor_oni_numeros")
                    agregar = st.form_submit_button("Agregar captor")
                if agregar:
                    try:
                        captor_nuevo = self.validar_datos_captor(grado_nuevo, nombre_nuevo, oni_letras_nuevo, oni_numeros_nuevo)
                        if any(captor["nombre"].casefold() == captor_nuevo["nombre"].casefold() for captor in captores):
                            raise ValueError("Ya existe un captor con ese nombre.")
                        self.guardar_captores([*captores, captor_nuevo])
                    except (OSError, ValueError) as exc:
                        st.error(f"No se pudo agregar el captor: {exc}")
                    else:
                        st.session_state["mensaje_captores"] = "Captor agregado y guardado."
                        st.rerun()
    
            nombres_captores = self.obtener_nombres_agentes(captores)
            with tab_modificar:
                nombre_seleccionado = st.selectbox("Captor que desea modificar", nombres_captores, key="captor_a_modificar")
                captor_seleccionado = self.buscar_agente_por_nombre(nombre_seleccionado, captores)
                with st.form("form_modificar_captor"):
                    grado_editado = st.text_input("Grado", value=captor_seleccionado["grado"], key=f"editar_grado_{nombre_seleccionado}")
                    nombre_editado = st.text_input("Nombre completo", value=captor_seleccionado["nombre"], key=f"editar_nombre_{nombre_seleccionado}")
                    oni_letras_editado = st.text_input("ONI en letras", value=captor_seleccionado["oni_letras"], key=f"editar_oni_letras_{nombre_seleccionado}")
                    oni_numeros_editado = st.text_input("ONI en números", value=captor_seleccionado["oni_numeros"], key=f"editar_oni_numeros_{nombre_seleccionado}")
                    modificar = st.form_submit_button("Guardar cambios")
                if modificar:
                    try:
                        captor_editado = self.validar_datos_captor(grado_editado, nombre_editado, oni_letras_editado, oni_numeros_editado)
                        if any(
                            captor["nombre"].casefold() == captor_editado["nombre"].casefold()
                            for captor in captores
                            if captor["nombre"] != nombre_seleccionado
                        ):
                            raise ValueError("Ya existe otro captor con ese nombre.")
                        captores_actualizados = [
                            captor_editado if captor["nombre"] == nombre_seleccionado else captor
                            for captor in captores
                        ]
                        self.guardar_captores(captores_actualizados)
                    except (OSError, ValueError) as exc:
                        st.error(f"No se pudieron guardar los cambios: {exc}")
                    else:
                        st.session_state["mensaje_captores"] = "Captor modificado y guardado."
                        st.rerun()
    
            with tab_eliminar:
                with st.form("form_eliminar_captor"):
                    nombre_a_eliminar = st.selectbox("Captor que desea eliminar", nombres_captores, key="captor_a_eliminar")
                    confirmar_eliminacion = st.checkbox("Confirmo que deseo eliminar este captor.")
                    eliminar = st.form_submit_button("Eliminar captor")
                if eliminar:
                    if not confirmar_eliminacion:
                        st.warning("Marque la confirmación antes de eliminar.")
                    elif len(captores) == 1:
                        st.error("Debe conservar al menos un captor en el catálogo.")
                    else:
                        try:
                            self.guardar_captores([captor for captor in captores if captor["nombre"] != nombre_a_eliminar])
                        except OSError as exc:
                            st.error(f"No se pudo eliminar el captor: {exc}")
                        else:
                            st.session_state["mensaje_captores"] = "Captor eliminado."
                            st.rerun()
