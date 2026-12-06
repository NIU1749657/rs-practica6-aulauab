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
