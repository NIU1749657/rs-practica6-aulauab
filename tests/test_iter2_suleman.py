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
    path = tmp_path / "test_aulauab_iter2.db"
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


def test_gs06_filtrar_sales_per_edifici_i_capacitat_minima_db(db_path):
    sales = db.filtrar_sales("Enginyeria", 6, db_path=db_path)
    assert len(sales) == 1
    assert sales[0]["nom"] == "Sala Reunions E1"
    assert sales[0]["edifici"] == "Enginyeria"
    assert sales[0]["capacitat"] >= 6


def test_gs06_filtrar_sales_per_edifici_i_capacitat_minima_web(client):
    resp = client.get("/?data=2026-12-10&edifici=Enginyeria&capacitat=6")
    assert resp.status_code == 200
    html = unescape(resp.get_data(as_text=True))
    assert "Filtrar Sales" in html
    # La taula ha de mostrar només les sales filtrades
    taula = html.split("Estat de sales i reserves", 1)[1]
    assert "Sala Reunions E1" in taula
    assert "Sala Estudi E2" not in taula
    assert "Sala Treball C1" not in taula
    assert "Sala Estudi B1" not in taula


def test_gs07_panell_estadistic_ocupacio_db(db_path):
    data = "2026-12-10"
    sales = db.obtenir_sales(db_path)
    # 6 reserves actives en 6 sales diferents (mateixa data, franges variades)
    franges = ["10:00-12:00", "12:00-14:00", "16:00-18:00", "18:00-20:00"]
    for i, sala in enumerate(sales):
        db.crear_reserva(f"niu{i}", sala["id"], data, franges[i % len(franges)], db_path=db_path)

    stats = db.obtenir_estadistiques(data, db_path=db_path)
    assert stats["total_sales"] == 6
    assert stats["reserves_avui"] == 6
    assert stats["ocupacio"] == 25


def test_gs07_panell_estadistic_ocupacio_web(client, db_path):
    data = "2026-12-10"
    sales = db.obtenir_sales(db_path)
    franges = ["10:00-12:00", "12:00-14:00", "16:00-18:00", "18:00-20:00"]
    for i, sala in enumerate(sales):
        db.crear_reserva(f"niu{i}", sala["id"], data, franges[i % len(franges)], db_path=db_path)

    resp = client.get(f"/?data={data}")
    assert resp.status_code == 200
    html = unescape(resp.get_data(as_text=True))
    assert ">6</strong> Sales" in html
    assert ">6</strong> Reserves Avui" in html
    assert "Ocupació: 25%" in html


def test_gs08_historial_reserves_per_niu_db(db_path):
    sala_b1 = _obtenir_sala_id(db_path, "Sala Estudi B1")
    sala_e1 = _obtenir_sala_id(db_path, "Sala Reunions E1")
    db.crear_reserva("1749657", sala_b1, "2026-12-10", "10:00-12:00", db_path=db_path)
    db.crear_reserva("1749657", sala_e1, "2026-12-11", "12:00-14:00", db_path=db_path)

    historial = db.obtenir_historial_usuari("1749657", db_path=db_path)
    assert len(historial) == 2
    assert {r["usuari_niu"] for r in historial} == {"1749657"}
    camps = {"sala_nom", "data", "franja_horaria", "estat"}
    assert camps.issubset(historial[0].keys())
    assert {r["sala_nom"] for r in historial} == {"Sala Estudi B1", "Sala Reunions E1"}
    assert all(r["estat"] in {"Activa", "Cancel·lada"} for r in historial)


def test_gs08_historial_reserves_per_niu_web(client, db_path):
    sala_b1 = _obtenir_sala_id(db_path, "Sala Estudi B1")
    sala_e1 = _obtenir_sala_id(db_path, "Sala Reunions E1")
    db.crear_reserva("1749657", sala_b1, "2026-12-10", "10:00-12:00", db_path=db_path)
    db.crear_reserva("1749657", sala_e1, "2026-12-11", "12:00-14:00", db_path=db_path)

    resp = client.get("/?data=2026-12-10&niu_historial=1749657")
    assert resp.status_code == 200
    html = unescape(resp.get_data(as_text=True))
    assert "Historial de reserves per NIU" in html
    assert "1749657" in html
    assert "Sala Estudi B1" in html
    assert "Sala Reunions E1" in html
    assert "10:00-12:00" in html
    assert "12:00-14:00" in html
    assert "Activa" in html


def test_gs09_modificacio_valida_reserva_db(db_path):
    sala_b1 = _obtenir_sala_id(db_path, "Sala Estudi B1")
    reserva = db.crear_reserva("1749657", sala_b1, "2026-12-10", "10:00-12:00", db_path=db_path)

    actualitzada = db.editar_reserva(reserva["id"], sala_b1, "2026-12-10", "12:00-14:00", db_path=db_path)

    assert actualitzada["id"] == reserva["id"]
    assert actualitzada["franja_horaria"] == "12:00-14:00"
    reserves = db.obtenir_reserves_per_data("2026-12-10", db_path=db_path)
    assert len(reserves) == 1
    assert reserves[0]["id"] == reserva["id"]
    assert reserves[0]["franja_horaria"] == "12:00-14:00"


def test_gs09_modificacio_rebutja_solapament_i_web(client, db_path):
    sala_b1 = _obtenir_sala_id(db_path, "Sala Estudi B1")
    r1 = db.crear_reserva("1749657", sala_b1, "2026-12-10", "10:00-12:00", db_path=db_path)
    db.crear_reserva("1601709", sala_b1, "2026-12-10", "12:00-14:00", db_path=db_path)

    # solapament al DB
    with pytest.raises(ValueError):
        db.editar_reserva(r1["id"], sala_b1, "2026-12-10", "12:00-14:00", db_path=db_path)

    # modificacio valida via web (canvia sala/franja a una lliure)
    sala_e2 = _obtenir_sala_id(db_path, "Sala Estudi E2")
    resp = client.post(
        f"/editar/{r1['id']}",
        data={
            "data_original": "2026-12-10",
            "sala_id": str(sala_e2),
            "data": "2026-12-10",
            "franja_horaria": "16:00-18:00",
            "niu_historial": "1749657",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    html = unescape(resp.get_data(as_text=True))
    assert "Reserva modificada correctament." in html
    historial = db.obtenir_historial_usuari("1749657", db_path=db_path)
    assert len(historial) == 1
    assert historial[0]["sala_nom"] == "Sala Estudi E2"
    assert historial[0]["franja_horaria"] == "16:00-18:00"
