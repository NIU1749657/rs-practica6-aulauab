# TASKS.md

## Increment 1:

### Tasques d'Execució:

- [x] **T1.1 (RF-01):** Crear `src/db.py` amb la connexió a SQLite (`data/aulauab.db`), creació de taules (`usuari`, `sala`, `reserva`) i inserció de 6 sales inicials.
- [x] **T1.2 (RF-02):** Implementar a `src/db.py` les funcions `obtenir_sales()` i `obtenir_reserves_per_data(data)`.
- [x] **T1.3 (RF-03, RF-04):** Implementar a `src/db.py` la funció `crear_reserva(niu, sala_id, data, franja_horaria)` amb registre automàtic d'usuari i bloqueig de solapaments.
- [x] **T1.4 (GS-01..GS-03):** Crear `tests/test_iter1_ali.py` validant inicialització, creació de reserva i bloqueig de solapaments amb `pytest`.
- [x] **T1.5 (RF-05):** Implementar a `src/db.py` la funció `cancelar_reserva(reserva_id)` i afegir tests a `tests/test_iter1_web_ali.py`.
- [x] **T1.6 (RF-06):** Crear `src/app.py` i `src/templates/index.html` amb la pàgina principal, formulari "Nova Reserva" i taula d'estat de sales/reserves.
- [x] **T1.7 (RF-07):** Implementar `POST /reservar` i `POST /cancelar/<reserva_id>` a `src/app.py`, estils a `src/static/style.css` i tests web a `tests/test_iter1_web_ali.py`.

## Increment 2:

### Tasques d'Execució:
- [x] **T2.1 (RF-08):** Afegir a src/db.py la funcio filtrar_sales(edifici, capacitat_minima) i integrar el bloc "Filtrar Sales" a src/app.py i src/templates/index.html.
- [x] **T2.2 (RF-09, RF-10):** Implementar obtenir_estadistiques(data) a src/db.py i mostrar els 3 indicadors a la capçalera de src/templates/index.html.
- [x] **T2.3 (GS-06, GS-07):** Afegir proves de filtres i estadistiques a tests/test_iter2_suleman.py validades amb pytest.
- [ ] **T2.4 (RF-11):** Implementar obtenir_historial_usuari(niu) a src/db.py i la seccio de consulta d'historial per NIU a src/app.py i src/templates/index.html.
- [ ] **T2.5 (RF-12, RF-13):** Implementar editar_reserva(reserva_id, nova_sala_id, nova_data, nova_franja) validant solapaments i la ruta POST /editar/<reserva_id>.
- [ ] **T2.6 (GS-08, GS-09):** Afegir proves d'historial i edicio a tests/test_iter2_suleman.py validades amb pytest.
