import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import db


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test_aulauab.db"
    monkeypatch.setenv("AULAUAB_DB_PATH", str(path))
    db.init_db(str(path))
    return path


def test_gs01_inicialitzacio_bd_i_cataleg_sales(db_path):
    conn = db.get_connection(db_path)
    try:
        taules = {
            fila["name"]
            for fila in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
    finally:
        conn.close()

    assert {"usuari", "sala", "reserva"}.issubset(taules)

    sales = db.obtenir_sales(db_path)
    assert len(sales) == 6
    camps = {"id", "nom", "edifici", "capacitat", "equipament"}
    assert camps.issubset(sales[0].keys())
    assert [s["edifici"] for s in sales] == sorted(s["edifici"] for s in sales)


def test_gs02_obtenir_reserves_per_data_nomes_actives(db_path):
    conn = db.get_connection(db_path)
    try:
        conn.execute(
            "INSERT INTO usuari (niu, nom, email) VALUES (?, ?, ?)",
            ("1749657", "Estudiant Prova", "1749657@uab.cat"),
        )
        sala_id = conn.execute("SELECT id FROM sala WHERE nom = ?", ("Sala Estudi B1",)).fetchone()["id"]
        conn.execute(
            """
            INSERT INTO reserva (usuari_niu, sala_id, data, franja_horaria, estat)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("1749657", sala_id, "2026-12-10", "10:00-12:00", "Activa"),
        )
        conn.execute(
            """
            INSERT INTO reserva (usuari_niu, sala_id, data, franja_horaria, estat)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("1749657", sala_id, "2026-12-10", "12:00-14:00", "Cancel·lada"),
        )
        conn.execute(
            """
            INSERT INTO reserva (usuari_niu, sala_id, data, franja_horaria, estat)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("1749657", sala_id, "2026-12-11", "10:00-12:00", "Activa"),
        )
        conn.commit()
    finally:
        conn.close()

    reserves = db.obtenir_reserves_per_data("2026-12-10", db_path)
    assert len(reserves) == 1
    assert reserves[0]["sala_nom"] == "Sala Estudi B1"
    assert reserves[0]["franja_horaria"] == "10:00-12:00"
    assert reserves[0]["estat"] == "Activa"
