import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=9)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(minute=45).isoformat()
    assert r.json()["profesional"] == "Dra. Lucía Ferrer"


def test_hora_ocupada_asigna_el_siguiente_profesional(cliente):
    inicio = dia_laborable(hora=10).isoformat()

    r1 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio))
    r2 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio))

    assert (r1.status_code, r2.status_code) == (201, 201)
    assert [r1.json()["profesional"], r2.json()["profesional"]] == [
        "Dra. Lucía Ferrer",
        "Dr. Andrés Molina",
    ]


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        ({"especialidad": "traumatologia"}, "Especialidad desconocida"),
        ({"paciente": ""}, "Faltan datos del paciente"),
        ({"telefono": "600 111"}, "Teléfono no válido"),
        ({"telefono": "600-111-222"}, "Teléfono no válido"),
        ({"inicio": "mañana"}, "Fecha no válida"),
        ({"inicio": "2020-01-06T10:00:00"}, "No se puede reservar en el pasado"),
    ],
)
def test_datos_no_validos_devuelven_422_sin_sms(cliente, buzon_sms, cambios, detalle):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []


def test_sin_profesionales_libres_devuelve_409(cliente, buzon_sms):
    inicio = dia_laborable(hora=11).isoformat()

    for _ in range(2):
        assert (
            cliente.post(
                "/citas", json=solicitud(especialidad="dermatologia", inicio=inicio)
            ).status_code
            == 201
        )
    buzon_sms.limpiar()

    r = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    assert r.status_code == 409
    assert r.json() == {"detail": "No hay profesionales libres"}
    assert buzon_sms.mensajes() == []


def test_cardiologia_1000_y_1015_que_profesional_recibe_cada_una(cliente):
    # Comportamiento actual (posible defecto, ver Issue #10):
    # la cita de las 10:15 se solapa con la de las 10:00 (45 min) y va a la misma profesional.
    r1 = cliente.post(
        "/citas",
        json=solicitud(especialidad="cardiologia", inicio=dia_laborable(hora=10).isoformat()),
    )
    r2 = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia", inicio=dia_laborable(hora=10, minuto=15).isoformat()
        ),
    )

    assert (r1.status_code, r2.status_code) == (201, 201)
    assert [r1.json()["profesional"], r2.json()["profesional"]] == [
        "Dra. Lucía Ferrer",
        "Dra. Lucía Ferrer",
    ]


def test_telefono_con_espacios_se_normaliza_en_el_sms(cliente, buzon_sms):
    cliente.post("/citas", json=solicitud(telefono="600 111 333"))

    assert buzon_sms.mensajes()[0]["para"] == "600111333@sms.reservasalud.test"


def test_texto_exacto_del_sms_de_confirmacion(cliente, buzon_sms):
    inicio = dia_laborable(hora=12)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    cita = r.json()
    assert buzon_sms.mensajes() == [
        {
            "para": "34600111222@sms.reservasalud.test",
            "asunto": "Cita confirmada",
            "texto": f"ReservaSalud: cita de dermatologia el {inicio:%d/%m/%Y} a las"
            f" {inicio:%H:%M} con {cita['profesional']}. Ref. {cita['id']}",
        }
    ]
