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


def _obtenir_sala_id(db_path, nom):
    conn = db.get_connection(db_path)
    try:
        fila = conn.execute("SELECT id FROM sala WHERE nom = ?", (nom,)).fetchone()
        return fila["id"]
    finally:
        conn.close()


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


def test_gs02_creacio_reserva_en_franja_lliure(db_path):
    sala_id = _obtenir_sala_id(db_path, "Sala Estudi B1")

    reserva = db.crear_reserva("1749657", sala_id, "2026-12-10", "10:00-12:00", db_path=db_path)

    assert reserva["usuari_niu"] == "1749657"
    assert reserva["sala_id"] == sala_id
    assert reserva["data"] == "2026-12-10"
    assert reserva["franja_horaria"] == "10:00-12:00"
    assert reserva["estat"] == "Activa"

    conn = db.get_connection(db_path)
    try:
        usuari = conn.execute("SELECT niu, nom, email FROM usuari WHERE niu = ?", ("1749657",)).fetchone()
        reserves = conn.execute(
            "SELECT * FROM reserva WHERE sala_id = ? AND data = ? AND franja_horaria = ?",
            (sala_id, "2026-12-10", "10:00-12:00"),
        ).fetchall()
    finally:
        conn.close()

    assert usuari is not None
    assert usuari["niu"] == "1749657"
    assert len(reserves) == 1
    assert reserves[0]["estat"] == "Activa"


def test_gs03_bloqueig_reserva_per_solapament(db_path):
    sala_id = _obtenir_sala_id(db_path, "Sala Estudi B1")
    db.crear_reserva("1749657", sala_id, "2026-12-10", "10:00-12:00", db_path=db_path)

    with pytest.raises(ValueError) as exc:
        db.crear_reserva("1601709", sala_id, "2026-12-10", "10:00-12:00", db_path=db_path)

    assert "reservada" in str(exc.value).lower()

    conn = db.get_connection(db_path)
    try:
        reserves = conn.execute(
            """
            SELECT usuari_niu, estat FROM reserva
            WHERE sala_id = ? AND data = ? AND franja_horaria = ?
            """,
            (sala_id, "2026-12-10", "10:00-12:00"),
        ).fetchall()
    finally:
        conn.close()

    assert len(reserves) == 1
    assert reserves[0]["usuari_niu"] == "1749657"
    assert reserves[0]["estat"] == "Activa"


def test_obtenir_reserves_per_data_nomes_actives(db_path):
    sala_id = _obtenir_sala_id(db_path, "Sala Estudi B1")
    db.crear_reserva("1749657", sala_id, "2026-12-10", "10:00-12:00", db_path=db_path)
    conn = db.get_connection(db_path)
    try:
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
