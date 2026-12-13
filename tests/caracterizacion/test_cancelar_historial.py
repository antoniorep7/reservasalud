"""Cancelación, historial y especialidades (Parte E.4)."""

from tests.caracterizacion.conftest import dia_laborable, solicitud


def _reservar(cliente, **cambios):
    r = cliente.post("/citas", json=solicitud(**cambios))
    assert r.status_code == 201
    return r.json()


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    cita = _reservar(cliente)
    buzon_sms.limpiar()

    r = cliente.delete(f"/citas/{cita['id']}")

    assert r.status_code == 204
    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["para"] == "34600111222@sms.reservasalud.test"
    assert sms[0]["asunto"] == "Cita cancelada"


def test_cancelar_dos_veces_devuelve_409(cliente):
    cita = _reservar(cliente)
    cliente.delete(f"/citas/{cita['id']}")

    r = cliente.delete(f"/citas/{cita['id']}")

    assert r.status_code == 409
    assert r.json() == {"detail": "La cita ya estaba cancelada"}


def test_cancelar_cita_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/9999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_cita_cancelada_libera_el_hueco(cliente):
    inicio = dia_laborable(hora=11).isoformat()
    primera = _reservar(cliente, inicio=inicio)
    _reservar(cliente, inicio=inicio)
    cliente.delete(f"/citas/{primera['id']}")

    tercera = _reservar(cliente, inicio=inicio)

    assert tercera["profesional"] == primera["profesional"]


def test_historial_ordenado_por_fecha_y_con_estado(cliente):
    tarde = dia_laborable(hora=16)
    pronto = dia_laborable(hora=9)
    c1 = _reservar(cliente, telefono="600 111 333", inicio=tarde.isoformat())
    c2 = _reservar(cliente, telefono="600 111 333", inicio=pronto.isoformat())
    cliente.delete(f"/citas/{c1['id']}")

    r = cliente.get("/pacientes/600111333/citas")

    assert r.status_code == 200
    assert [(c["id"], c["estado"]) for c in r.json()] == [
        (c2["id"], "activa"),
        (c1["id"], "cancelada"),
    ]


def test_paciente_sin_citas_recibe_lista_vacia(cliente):
    r = cliente.get("/pacientes/699999999/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_con_su_duracion(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
