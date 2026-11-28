import json
from pathlib import Path

import pytest

from diligenciador.servicios.captores import GestorCaptores


def test_ruta_captores_sigue_junto_al_proyecto():
    gestor = GestorCaptores()

    assert Path(gestor.ruta_archivo_captores()).parent == Path(__file__).parents[1]


def test_cargar_captores_usa_catalogo_inicial_si_no_hay_archivo(monkeypatch, tmp_path):
    gestor = GestorCaptores()
    ruta = tmp_path / "captores.json"
    monkeypatch.setattr(gestor, "ruta_archivo_captores", lambda: str(ruta))

    captores = gestor.cargar_captores()

    assert captores
    assert all(captor["nombre"] != "OTRO / INGRESAR MANUALMENTE" for captor in captores)


def test_guardar_y_cargar_captores_persiste_los_cambios(monkeypatch, tmp_path):
    gestor = GestorCaptores()
    ruta = tmp_path / "captores.json"
    monkeypatch.setattr(gestor, "ruta_archivo_captores", lambda: str(ruta))
    captores = [{
        "grado": "AGTE.",
        "nombre": "AGENTE DE PRUEBA",
        "oni_letras": "uno dos tres",
        "oni_numeros": "123",
    }]

    gestor.guardar_captores(captores)

    assert gestor.cargar_captores() == captores


def test_cargar_captores_rechaza_nombres_duplicados(monkeypatch, tmp_path):
    gestor = GestorCaptores()
    ruta = tmp_path / "captores.json"
    captor = {
        "grado": "AGTE.",
        "nombre": "AGENTE DE PRUEBA",
        "oni_letras": "",
        "oni_numeros": "",
    }
    ruta.write_text(json.dumps([captor, {**captor, "nombre": " agente de prueba "}]), encoding="utf-8")
    monkeypatch.setattr(gestor, "ruta_archivo_captores", lambda: str(ruta))

    with pytest.raises(ValueError, match="duplicados"):
        gestor.cargar_captores()


def test_validar_datos_captor_exige_nombre_y_grado():
    gestor = GestorCaptores()
    with pytest.raises(ValueError, match="obligatorios"):
        gestor.validar_datos_captor(" ", "AGENTE DE PRUEBA", "", "")
