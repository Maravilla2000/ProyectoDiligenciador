import streamlit as st

from diligenciador.interfaz.formularios import FormularioDiligencias
from diligenciador.servicios.captores import GestorCaptores
from diligenciador.servicios.expedientes import ServicioExpedientes


class AplicacionDiligenciador:
    def __init__(self):
        self.gestor_captores = GestorCaptores()
        self.formularios = FormularioDiligencias(self.gestor_captores)
        self.servicio_expedientes = ServicioExpedientes()

    def ejecutar(self) -> None:
        self.formularios.configurar_pagina()
        modo = self.formularios.render_tipo_procedimiento()
        try:
            captores = self.gestor_captores.cargar_captores()
        except (OSError, ValueError) as exc:
            st.error(f"No se pudo cargar el catálogo de captores: {exc}")
            st.stop()

        self.gestor_captores.render_gestion_captores(captores)
        configuracion = self.formularios.render_fechas_y_agentes(captores)

        if modo == "Procedimiento Individual (1 Imputado y 1 Víctima)":
            imputados_lista, victimas_lista = self.formularios.render_individual()
        else:
            imputados_lista, victimas_lista = self.formularios.render_multiple()

        st.divider()
        lugar_hecho, relato_hecho = self.formularios.render_relato()
        enviado = st.button("Generar Expediente Completo", type="primary")

        if not enviado:
            return

        errores = self.servicio_expedientes.validar_caso(imputados_lista, victimas_lista)
        if errores:
            st.error("⚠️ Corrige los siguientes errores antes de generar:\n\n- " + "\n- ".join(errores))
            return

        datos_caso = self.servicio_expedientes.construir_datos_caso(
            configuracion, imputados_lista, victimas_lista, lugar_hecho, relato_hecho
        )
        try:
            archivos = self.servicio_expedientes.generar(datos_caso)
            st.success(f"¡Expediente generado con éxito! Se crearon {len(archivos)} archivos.")
            self.formularios.descargar_expediente(archivos, configuracion["fecha_acta_input"])
        except Exception as exc:
            st.error(f"Error al generar el expediente: {exc}")
