"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    DatosNoValidos,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"
INICIO = datetime(2026, 11, 30, 10, 0)


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def cancelar_a(repo, espia, momento):
    return CancelarCita(repo, espia, RelojFijo(momento))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)

    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_error_y_no_envia_sms(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)
    espia.enviados.clear()

    with pytest.raises(SinDisponibilidad):
        reservar("C", "600111444", "dermatologia", LUNES_10)

    assert espia.enviados == []


def test_reserva_en_el_pasado_segun_el_reloj(reservar):
    with pytest.raises(DatosNoValidos, match="pasado"):
        reservar("A", "600111222", "dermatologia", "2026-11-20T10:00:00")


def test_cancelar_cita_inexistente(repo, espia):
    with pytest.raises(CitaNoEncontrada):
        cancelar_a(repo, espia, AHORA)(99)


def test_cancelar_cita_pasada(reservar, repo, espia):
    cita = reservar("A", "600111222", "dermatologia", LUNES_10)

    with pytest.raises(OperacionNoPermitida, match="ya ha pasado"):
        cancelar_a(repo, espia, INICIO + timedelta(minutes=1))(cita.id)


@pytest.mark.parametrize(
    ("antelacion", "permitida"),
    [
        (timedelta(hours=24, minutes=1), True),
        (timedelta(hours=24), True),
        (timedelta(hours=23, minutes=59), False),
    ],
    ids=["24h01", "24h00", "23h59"],
)
def test_regla_de_24_horas_valores_limite(reservar, repo, espia, antelacion, permitida):
    cita = reservar("A", "600111222", "dermatologia", LUNES_10)
    espia.enviados.clear()
    cancelar = cancelar_a(repo, espia, INICIO - antelacion)

    if permitida:
        cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "cancelada"
        assert [asunto for _, asunto, _ in espia.enviados] == ["Cita cancelada"]
    else:
        with pytest.raises(OperacionNoPermitida, match="24 horas"):
            cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "activa"
        assert espia.enviados == []


def test_historial_normaliza_espacios(reservar, repo):
    reservar("A", "600 111 222", "dermatologia", LUNES_10)

    assert [c.id for c in ConsultarHistorial(repo)("600 111 222")] == [1]
