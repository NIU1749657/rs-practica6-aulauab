from datetime import date

from flask import Flask, flash, redirect, render_template, request, url_for

try:
    from src import db
except ImportError:  # pragma: no cover
    import db

FRANGES_HORARIES = ["10:00-12:00", "12:00-14:00", "16:00-18:00", "18:00-20:00"]


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "aulauab-dev"
    app.config["DB_PATH"] = db_path
    db.init_db(app.config["DB_PATH"])

    def _db_path():
        return app.config.get("DB_PATH")

    @app.route("/")
    def index():
        data_seleccionada = request.args.get("data", "").strip() or date.today().isoformat()
        edifici = request.args.get("edifici", "Tots").strip() or "Tots"
        capacitat = request.args.get("capacitat", "").strip()
        try:
            estadistiques = db.obtenir_estadistiques(data_seleccionada, _db_path())
        except ValueError:
            data_seleccionada = date.today().isoformat()
            estadistiques = db.obtenir_estadistiques(data_seleccionada, _db_path())
        sales_totes = db.obtenir_sales(_db_path())
        edificis = ["Tots"] + sorted({s["edifici"] for s in sales_totes})
        try:
            sales = db.filtrar_sales(edifici, capacitat, _db_path())
        except ValueError as exc:
            flash(str(exc), "error")
            sales = sales_totes
        reserves = db.obtenir_reserves_per_data(data_seleccionada, _db_path())
        reserves_map = {}
        for r in reserves:
            reserves_map.setdefault(r["sala_id"], {})[r["franja_horaria"]] = r
        return render_template(
            "index.html",
            titol="AulaUAB - Reserva de Sales d'Estudi",
            sales=sales,
            sales_totes=sales_totes,
            reserves_map=reserves_map,
            franges=FRANGES_HORARIES,
            data_seleccionada=data_seleccionada,
            edificis=edificis,
            edifici_seleccionat=edifici,
            capacitat_seleccionada=capacitat,
            estadistiques=estadistiques,
        )

    @app.post("/reservar")
    def reservar():
        niu = request.form.get("niu", "").strip()
        sala_id = request.form.get("sala_id", "").strip()
        data_reserva = request.form.get("data", "").strip()
        franja = request.form.get("franja_horaria", "").strip()
        try:
            sala_id_int = int(sala_id)
        except ValueError:
            sala_id_int = -1

        try:
            db.crear_reserva(niu, sala_id_int, data_reserva, franja, db_path=_db_path())
            flash("Reserva creada correctament.", "success")
        except ValueError as exc:
            flash(str(exc), "error")
        except Exception:
            flash("No s'ha pogut crear la reserva.", "error")

        return redirect(url_for("index", data=data_reserva or date.today().isoformat()))

    @app.post("/cancelar/<int:reserva_id>")
    def cancelar(reserva_id):
        data_reserva = request.form.get("data", "").strip() or request.args.get("data", "").strip() or date.today().isoformat()
        try:
            db.cancelar_reserva(reserva_id, db_path=_db_path())
            flash("Reserva cancel·lada correctament.", "success")
        except ValueError as exc:
            flash(str(exc), "error")
        except Exception:
            flash("No s'ha pogut cancel·lar la reserva.", "error")
        return redirect(url_for("index", data=data_reserva))

    return app


app = create_app()
