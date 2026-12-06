import sys
from html import unescape
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import db
from src.app import create_app


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test_aulauab_web.db"
    monkeypatch.setenv("AULAUAB_DB_PATH", str(path))
    db.init_db(str(path))
    return path


@pytest.fixture
def client(db_path):
    app = create_app(db_path=str(db_path))
    app.config.update(TESTING=True)
    return app.test_client()


def _obtenir_sala_id(db_path, nom):
    conn = db.get_connection(db_path)
    try:
        return conn.execute("SELECT id FROM sala WHERE nom = ?", (nom,)).fetchone()["id"]
    finally:
        conn.close()


def test_cancelar_reserva_allibera_franja(db_path):
    sala_id = _obtenir_sala_id(db_path, "Sala Estudi B1")
    reserva = db.crear_reserva("1749657", sala_id, "2026-12-10", "10:00-12:00", db_path=db_path)

    cancelada = db.cancelar_reserva(reserva["id"], db_path=db_path)

    assert cancelada["id"] == reserva["id"]
    assert cancelada["estat"] == "Cancel·lada"

    reserves = db.obtenir_reserves_per_data("2026-12-10", db_path)
    assert reserves == []

    # La franja torna a quedar disponible
    nova = db.crear_reserva("1601709", sala_id, "2026-12-10", "10:00-12:00", db_path=db_path)
    assert nova["estat"] == "Activa"


def test_cancelar_reserva_inexistent_o_no_activa(db_path):
    with pytest.raises(ValueError):
        db.cancelar_reserva(9999, db_path=db_path)

    sala_id = _obtenir_sala_id(db_path, "Sala Estudi B1")
    reserva = db.crear_reserva("1749657", sala_id, "2026-12-10", "10:00-12:00", db_path=db_path)
    db.cancelar_reserva(reserva["id"], db_path=db_path)

    with pytest.raises(ValueError):
        db.cancelar_reserva(reserva["id"], db_path=db_path)


def test_gs05_pagina_principal_mostra_formulari_i_taula(client):
    resp = client.get("/?data=2026-12-10")
    assert resp.status_code == 200
    html = unescape(resp.get_data(as_text=True))
    assert "AulaUAB - Reserva de Sales d'Estudi" in html
    assert "Nova Reserva" in html
    assert "NIU" in html
    assert "Reservar" in html
    assert "Estat de sales i reserves" in html
    assert "Sala Estudi B1" in html


def test_gs05_crear_reserva_via_web_i_mostrar_cancelar(client, db_path):
    sala_id = _obtenir_sala_id(db_path, "Sala Estudi B1")
    resp = client.post(
        "/reservar",
        data={
            "niu": "1749657",
            "sala_id": str(sala_id),
            "data": "2026-12-10",
            "franja_horaria": "10:00-12:00",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Reserva creada correctament." in html
    assert "Cancel·lar" in html
    assert "NIU: 1749657" in html

    reserves = db.obtenir_reserves_per_data("2026-12-10", db_path)
    assert len(reserves) == 1
    assert reserves[0]["usuari_niu"] == "1749657"


def test_post_cancelar_via_web_allibera_franja(client, db_path):
    sala_id = _obtenir_sala_id(db_path, "Sala Estudi B1")
    reserva = db.crear_reserva("1749657", sala_id, "2026-12-10", "10:00-12:00", db_path=db_path)

    resp = client.post(f"/cancelar/{reserva['id']}", data={"data": "2026-12-10"}, follow_redirects=True)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Reserva cancel·lada correctament." in html
    assert db.obtenir_reserves_per_data("2026-12-10", db_path) == []


def test_post_reservar_mostra_error_si_solapament(client, db_path):
    sala_id = _obtenir_sala_id(db_path, "Sala Estudi B1")
    db.crear_reserva("1749657", sala_id, "2026-12-10", "10:00-12:00", db_path=db_path)

    resp = client.post(
        "/reservar",
        data={
            "niu": "1601709",
            "sala_id": str(sala_id),
            "data": "2026-12-10",
            "franja_horaria": "10:00-12:00",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "ja està reservada" in html.lower()
    reserves = db.obtenir_reserves_per_data("2026-12-10", db_path)
    assert len(reserves) == 1
