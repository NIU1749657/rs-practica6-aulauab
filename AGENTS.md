# AGENTS.md — Directives per a OpenCode

## Entorn i Stack Tècnic
- **Llenguatge:** Python 3.11+
- **Backend Web:** Flask (`Flask>=3.0.0`)
- **Persistència:** Base de dades relacional SQLite3 utilitzant el mòdul estàndard `sqlite3` de Python (fitxer ubicat a `data/aulauab.db`).
- **Frontend:** HTML5 i CSS3 pla en plantilles Jinja2 (`src/templates/` i `src/static/`), sense frameworks JS ni llibreries CSS externes.
- **Entorn de Proves:** `pytest` i `pytest-flask`.


## Comandes de Desenvolupament
- **Executar el servidor web:** `flask --app src/app run --host=0.0.0.0 --port=5000`
- **Executar els tests automatitzats:** `pytest`


## Convencions de Codi
- Organitzar la capa de dades i consultes SQLite a `src/db.py`.
- Organitzar les rutes web i la lògica de control de Flask a `src/app.py`.
- Escriure tots els textos visibles de la interfície web (títols, etiquetes, botons, taules i missatges d'alerta) en **català**.
- Ubicar els tests automatitzats a la carpeta `tests/` separats per iteració (`test_iter1_ali.py`, `test_iter1_suleman.py`, `test_iter2_ali.py`, `test_iter2_suleman.py`).


## Regles de Gestió de Tasques (`TASKS.md`)
- Implementar únicament les tasques demanades en cada instrucció, de manera incremental i respectant l'ordre de dependències.
- Executar `pytest` després de cada tasca i verificar que tots els tests passen abans de continuar.
- Marcar cada tasca completada canviant `[ ]` per `[x]` dins de `TASKS.md`.

## Restriccions de Desenvolupament
- No instal·lar paquets externs addicionals fora dels indicats a `requirements.txt`.
- No modificar ni esborrar funcionalitats ja implementades i validades d'increments anteriors.

