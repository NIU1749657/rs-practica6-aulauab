import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import db


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test_aulauab_web.db"
    monkeypatch.setenv("AULAUAB_DB_PATH", str(path))
    db.init_db(str(path))
    return path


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
