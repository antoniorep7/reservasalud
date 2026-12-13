"""Horario de consulta: partición de equivalencia y valores límite (Parte E.3)."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud

FUERA = "Fuera del horario de consulta"


@pytest.mark.parametrize(
    ("hora", "minuto", "estado", "detalle"),
    [
        (7, 45, 422, FUERA),
        (8, 0, 201, None),
        (8, 15, 201, None),
        (12, 0, 201, None),
        (19, 15, 201, None),
        (19, 30, 201, None),
        (19, 45, 422, FUERA),
        (10, 10, 422, "Las citas empiezan cada 15 minutos"),
    ],
    ids=["07:45", "08:00", "08:15", "12:00", "19:15", "19:30", "19:45", "10:10"],
)
def test_horario_clases_y_limites(cliente, hora, minuto, estado, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == estado
    if detalle is not None:
        assert r.json() == {"detail": detalle}


def test_fin_de_semana_se_rechaza(cliente):
    lunes_o_mas = dia_laborable(dias_vista=14, hora=10)
    sabado = lunes_o_mas + timedelta(days=5 - lunes_o_mas.weekday())

    r = cliente.post("/citas", json=solicitud(inicio=sabado.isoformat()))

    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}


def test_cardiologia_a_las_1930_termina_a_las_2015_y_se_acepta(cliente):
    inicio = dia_laborable(hora=19, minuto=30)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == (inicio + timedelta(minutes=45)).isoformat()
