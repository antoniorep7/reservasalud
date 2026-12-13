"""La capa api traduce los errores de dominio a HTTP. Se monta con dobles: sin Docker."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria


@pytest.fixture
def cliente():
    deps = Dependencias(
        RepositorioEnMemoria(), NotificadorEspia(), RelojFijo(datetime(2026, 11, 23, 9, 0))
    )
    return TestClient(crear_app(deps))


def test_cancelar_inexistente_responde_404(cliente):
    r = cliente.delete("/citas/99")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_especialidad_desconocida_responde_422(cliente):
    r = cliente.post(
        "/citas",
        json={
            "paciente": "A",
            "telefono": "600111222",
            "especialidad": "traumatologia",
            "inicio": "2026-11-30T10:00:00",
        },
    )

    assert r.status_code == 422
    assert r.json() == {"detail": "Especialidad desconocida"}


def test_reserva_correcta_responde_201(cliente):
    r = cliente.post(
        "/citas",
        json={
            "paciente": "A",
            "telefono": "600111222",
            "especialidad": "dermatologia",
            "inicio": "2026-11-30T10:00:00",
        },
    )

    assert r.status_code == 201
    assert r.json()["profesional"] == "Dr. Pablo Santos"
