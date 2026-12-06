import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "aulauab.db"


def get_db_path(db_path=None):
    if db_path:
        return Path(db_path)
    env_path = os.environ.get("AULAUAB_DB_PATH")
    if env_path:
        return Path(env_path)
    return DEFAULT_DB_PATH


def get_connection(db_path=None):
    path = get_db_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path=None):
    conn = get_connection(db_path)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS usuari (
                niu TEXT PRIMARY KEY,
                nom TEXT,
                email TEXT
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS sala (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                edifici TEXT NOT NULL,
                capacitat INTEGER NOT NULL,
                equipament TEXT
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS reserva (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuari_niu TEXT NOT NULL,
                sala_id INTEGER NOT NULL,
                data TEXT NOT NULL,
                franja_horaria TEXT NOT NULL,
                estat TEXT NOT NULL,
                FOREIGN KEY (usuari_niu) REFERENCES usuari(niu),
                FOREIGN KEY (sala_id) REFERENCES sala(id)
            )
            """
        )

        cur.execute("SELECT COUNT(*) AS total FROM sala")
        total = cur.fetchone()["total"]
        if total == 0:
            sales = [
                ("Sala Estudi B1", "Biblioteca Central", 4, "Pissarra, Endoll"),
                ("Sala Estudi B2", "Biblioteca Central", 6, "Pissarra, Pantalla"),
                ("Sala Reunions E1", "Enginyeria", 8, "Projector, Videoconferència"),
                ("Sala Estudi E2", "Enginyeria", 4, "Pissarra"),
                ("Sala Treball C1", "Ciències", 6, "Pantalla, Endoll"),
                ("Sala Silenci L1", "Lletres", 2, "Endoll"),
            ]
            cur.executemany(
                """
                INSERT INTO sala (nom, edifici, capacitat, equipament)
                VALUES (?, ?, ?, ?)
                """,
                sales,
            )
        conn.commit()
    finally:
        conn.close()


def obtenir_sales(db_path=None):
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            """
            SELECT id, nom, edifici, capacitat, equipament
            FROM sala
            ORDER BY edifici, nom
            """
        )
        return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def obtenir_reserves_per_data(data, db_path=None):
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            """
            SELECT r.id, r.usuari_niu, r.sala_id, s.nom AS sala_nom,
                   r.data, r.franja_horaria, r.estat
            FROM reserva r
            JOIN sala s ON s.id = r.sala_id
            WHERE r.data = ? AND r.estat = 'Activa'
            ORDER BY r.franja_horaria, s.nom
            """,
            (data,),
        )
        return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


FRANGES_VALIDES = {"10:00-12:00", "12:00-14:00", "16:00-18:00", "18:00-20:00"}


def _validar_data(data):
    if not isinstance(data, str) or len(data) != 10:
        raise ValueError("La data ha de tenir format YYYY-MM-DD.")
    parts = data.split("-")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        raise ValueError("La data ha de tenir format YYYY-MM-DD.")
    any_, mes, dia = (int(p) for p in parts)
    if not (1 <= mes <= 12 and 1 <= dia <= 31 and any_ >= 2000):
        raise ValueError("La data ha de tenir format YYYY-MM-DD.")


def crear_reserva(niu, sala_id, data, franja_horaria, db_path=None):
    init_db(db_path)
    niu = (niu or "").strip()
    if not niu:
        raise ValueError("El NIU és obligatori.")
    _validar_data(data)
    if franja_horaria not in FRANGES_VALIDES:
        raise ValueError("La franja horària no és vàlida.")

    conn = get_connection(db_path)
    try:
        cur = conn.cursor()
        sala = cur.execute("SELECT id FROM sala WHERE id = ?", (sala_id,)).fetchone()
        if not sala:
            raise ValueError("La sala no existeix.")

        usuari = cur.execute("SELECT niu FROM usuari WHERE niu = ?", (niu,)).fetchone()
        if not usuari:
            cur.execute(
                "INSERT INTO usuari (niu, nom, email) VALUES (?, ?, ?)",
                (niu, f"Usuari {niu}", f"{niu}@uab.cat"),
            )

        solapament = cur.execute(
            """
            SELECT id FROM reserva
            WHERE sala_id = ? AND data = ? AND franja_horaria = ? AND estat = 'Activa'
            """,
            (sala_id, data, franja_horaria),
        ).fetchone()
        if solapament:
            raise ValueError("La sala ja està reservada en aquesta franja horària.")

        cur.execute(
            """
            INSERT INTO reserva (usuari_niu, sala_id, data, franja_horaria, estat)
            VALUES (?, ?, ?, ?, 'Activa')
            """,
            (niu, sala_id, data, franja_horaria),
        )
        conn.commit()
        reserva_id = cur.lastrowid
        row = cur.execute(
            """
            SELECT id, usuari_niu, sala_id, data, franja_horaria, estat
            FROM reserva WHERE id = ?
            """,
            (reserva_id,),
        ).fetchone()
        return dict(row)
    finally:
        conn.close()


def cancelar_reserva(reserva_id, db_path=None):
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        cur = conn.cursor()
        reserva = cur.execute(
            "SELECT id, usuari_niu, sala_id, data, franja_horaria, estat FROM reserva WHERE id = ?",
            (reserva_id,),
        ).fetchone()
        if not reserva:
            raise ValueError("La reserva no existeix.")
        if reserva["estat"] != "Activa":
            raise ValueError("La reserva no està activa.")

        cur.execute("UPDATE reserva SET estat = 'Cancel·lada' WHERE id = ?", (reserva_id,))
        conn.commit()
        fila = cur.execute(
            "SELECT id, usuari_niu, sala_id, data, franja_horaria, estat FROM reserva WHERE id = ?",
            (reserva_id,),
        ).fetchone()
        return dict(fila)
    finally:
        conn.close()


def filtrar_sales(edifici=None, capacitat_minima=None, db_path=None):
    init_db(db_path)
    condicions = []
    params = []

    if edifici and edifici != "Tots":
        condicions.append("edifici = ?")
        params.append(edifici)

    if capacitat_minima not in (None, ""):
        try:
            capacitat_minima = int(capacitat_minima)
        except (TypeError, ValueError):
            raise ValueError("La capacitat mínima ha de ser un enter positiu.")
        if capacitat_minima < 1:
            raise ValueError("La capacitat mínima ha de ser un enter positiu.")
        condicions.append("capacitat >= ?")
        params.append(capacitat_minima)

    where = f"WHERE {' AND '.join(condicions)}" if condicions else ""
    query = f"""
        SELECT id, nom, edifici, capacitat, equipament
        FROM sala
        {where}
        ORDER BY edifici, nom
    """

    conn = get_connection(db_path)
    try:
        cur = conn.execute(query, params)
        return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def obtenir_estadistiques(data, db_path=None):
    init_db(db_path)
    _validar_data(data)
    conn = get_connection(db_path)
    try:
        total_sales = conn.execute("SELECT COUNT(*) AS total FROM sala").fetchone()["total"]
        reserves_avui = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM reserva
            WHERE data = ? AND estat = 'Activa'
            """,
            (data,),
        ).fetchone()["total"]
        total_franges = total_sales * len(FRANGES_VALIDES)
        ocupacio = 0
        if total_franges > 0:
            ocupacio = round((reserves_avui / total_franges) * 100)
        return {
            "total_sales": total_sales,
            "reserves_avui": reserves_avui,
            "ocupacio": ocupacio,
        }
    finally:
        conn.close()


def obtenir_historial_usuari(niu, db_path=None):
    init_db(db_path)
    niu = (niu or "").strip()
    if not niu:
        return []
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            """
            SELECT r.id, r.usuari_niu, r.sala_id, s.nom AS sala_nom,
                   r.data, r.franja_horaria, r.estat
            FROM reserva r
            JOIN sala s ON s.id = r.sala_id
            WHERE r.usuari_niu = ?
            ORDER BY r.data DESC, r.franja_horaria DESC, r.id DESC
            """,
            (niu,),
        )
        return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def editar_reserva(reserva_id, nova_sala_id, nova_data, nova_franja, db_path=None):
    init_db(db_path)
    _validar_data(nova_data)
    if nova_franja not in FRANGES_VALIDES:
        raise ValueError("La franja horària no és vàlida.")
    try:
        nova_sala_id = int(nova_sala_id)
    except (TypeError, ValueError):
        raise ValueError("La sala no existeix.")

    conn = get_connection(db_path)
    try:
        cur = conn.cursor()
        reserva = cur.execute(
            "SELECT id, usuari_niu, sala_id, data, franja_horaria, estat FROM reserva WHERE id = ?",
            (reserva_id,),
        ).fetchone()
        if not reserva:
            raise ValueError("La reserva no existeix.")
        if reserva["estat"] != "Activa":
            raise ValueError("Només es poden modificar reserves actives.")

        sala = cur.execute("SELECT id FROM sala WHERE id = ?", (nova_sala_id,)).fetchone()
        if not sala:
            raise ValueError("La sala no existeix.")

        solapament = cur.execute(
            """
            SELECT id FROM reserva
            WHERE sala_id = ? AND data = ? AND franja_horaria = ? AND estat = 'Activa' AND id != ?
            """,
            (nova_sala_id, nova_data, nova_franja, reserva_id),
        ).fetchone()
        if solapament:
            raise ValueError("La sala ja està reservada en aquesta franja horària.")

        cur.execute(
            """
            UPDATE reserva
            SET sala_id = ?, data = ?, franja_horaria = ?
            WHERE id = ?
            """,
            (nova_sala_id, nova_data, nova_franja, reserva_id),
        )
        conn.commit()
        fila = cur.execute(
            """
            SELECT id, usuari_niu, sala_id, data, franja_horaria, estat
            FROM reserva WHERE id = ?
            """,
            (reserva_id,),
        ).fetchone()
        return dict(fila)
    finally:
        conn.close()
