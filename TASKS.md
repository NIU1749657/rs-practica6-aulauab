# TASKS.md

## Increment 1:
- [x] **T1.1 (RF-01):** Crear `src/db.py` amb la connexió a SQLite (`data/aulauab.db`), creació de taules (`usuari`, `sala`, `reserva`) i inserció de 6 sales inicials.
- [x] **T1.2 (RF-02):** Implementar a `src/db.py` les funcions `obtenir_sales()` i `obtenir_reserves_per_data(data)`.
- [x] **T1.3 (RF-03, RF-04):** Implementar a `src/db.py` la funció `crear_reserva(niu, sala_id, data, franja_horaria)` amb registre automàtic d'usuari i bloqueig de solapaments.
- [x] **T1.4 (GS-01..GS-03):** Crear `tests/test_iter1_ali.py` validant inicialització, creació de reserva i bloqueig de solapaments amb `pytest`.
- [x] **T1.5 (RF-05):** Implementar a `src/db.py` la funció `cancelar_reserva(reserva_id)` i afegir tests a `tests/test_iter1_web_ali.py`.
- [x] **T1.6 (RF-06):** Crear `src/app.py` i `src/templates/index.html` amb la pàgina principal, formulari "Nova Reserva" i taula d'estat de sales/reserves.
- [x] **T1.7 (RF-07):** Implementar `POST /reservar` i `POST /cancelar/<reserva_id>` a `src/app.py`, estils a `src/static/style.css` i tests web a `tests/test_iter1_web_ali.py`.
- [ ] **T1.6 (RF-06, RF-07):** Crear `src/app.py`, `src/templates/index.html` i `src/static/style.css` amb les rutes `GET /`, `POST /reservar` i `POST /cancelar/<reserva_id>` i missatges flash en català.
- [ ] **T1.7 (GS-04, GS-05):** Crear `tests/test_iter1_web_ali.py` validant cancel·lació i rutes Flask amb `pytest`.

### Tasques d'Execució:

## Increment 2:

### Tasques d'Execució: