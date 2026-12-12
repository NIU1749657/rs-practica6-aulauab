# SPECIFICATIONS.md — Sistema AulaUAB (v1.0)

## 1. Visió General
**AulaUAB** és una aplicació web desenvolupada en Python amb Flask i base de dades relacional SQLite3 (Opció 1) que permet als estudiants de la UAB consultar la disponibilitat i reservar sales d'estudi o aules de treball en grup per franges horàries. El sistema gestiona tres entitats relacionades (`Usuari`, `Sala` i `Reserva`), garantint que no es produeixin solapaments horaris en una mateixa sala.

## 2. User Stories (Històries d'Usuari)
### Increment 1 (Producte Mínim Viable - MVP)
- **US-01:** Com a estudiant de la UAB, vull consultar el catàleg de sales d'estudi amb el seu edifici, capacitat i equipament per saber quins espais tinc disponibles.
- **US-02:** Com a estudiant de la UAB, vull identificar-me amb el meu NIU i reservar una sala per a una data i franja horària concretes.
- **US-03:** Com a sistema, vull impedir que es creï una reserva si la sala ja està ocupada en aquella mateixa data i franja horària per evitar conflictes entre estudiants.
- **US-04:** Com a estudiant de la UAB, vull poder cancel·lar una reserva activa perquè la sala torni a quedar disponible per a altres companys.

### Increment 2 (Funcionalitats Avançades)
- **US-05:** Com a estudiant de la UAB, vull filtrar les sales per edifici i capacitat mínima per trobar ràpidament una sala adequada al meu grup.
- **US-06:** Com a estudiant de la UAB, vull veure a la barra superior un resum estadístic (total de sales, reserves d'avui i percentatge d'ocupació) per conèixer l'estat global del campus.
- **US-07:** Com a estudiant de la UAB, vull consultar l'historial de les meves reserves introduint el meu NIU per revisar les meves reserves actives.
- **US-08:** Com a estudiant de la UAB, vull modificar la sala o la franja horària d'una reserva existent sense haver de cancel·lar-la manualment abans.

## 3. Models(Mermaid)
### 3.1 Model de Dades (Diagrama de Classes - Obligatori)
```mermaid
classDiagram
    class Usuari {
        +String niu PK
        +String nom
        +String email
    }

    class Sala {
        +int id PK
        +String nom
        +String edifici
        +int capacitat
        +String equipament
    }

    class Reserva {
        +int id PK
        +String usuari_niu FK
        +int sala_id FK
        +String data
        +String franja_horaria
        +String estat
    }

    Usuari "1" --> "0..*" Reserva : realitza
    Sala "1" --> "0..*" Reserva : te_assignada
```
```mermaid
sequenceDiagram
    actor Estudiant
    participant Web as Interfície Web
    participant App as Flask (app.py)
    participant DB as SQLite3 (db.py)

    Estudiant->>Web: Envia NIU, Sala, Data i Franja
    Web->>App: POST /reservar
    App->>DB: comprovar_solapament(sala_id, data, franja)
    DB-->>App: Resultat consulta
    alt Sala ocupada
        App-->>Web: Error: Franja ja reservada
    else Sala lliure
        App->>DB: inserir_reserva(niu, sala_id, data, franja)
        DB-->>App: Reserva confirmada
        App-->>Web: Actualitza llistat i mostra confirmació
    end
```

## 4. Requisits
### Increment 1:
- **RF-01 (Inicialització BD):** El sistema ha de crear automàticament una base de dades SQLite (`data/aulauab.db`) amb les taules `usuari` (`niu`, `nom`, `email`), `sala` (`id`, `nom`, `edifici`, `capacitat`, `equipament`) i `reserva` (`id`, `usuari_niu`, `sala_id`, `data`, `franja_horaria`, `estat`), poblant inicialment 6 sales d'estudi de diversos edificis si la taula està buida.
- **RF-02 (Consulta de Sales i Reserves):** El sistema ha de permetre obtenir el llistat complet de sales ordenades per edifici i nom, així com consultar les reserves actives associades a una data concreta.
- **RF-03 (Creació de Reserva):** Quan un estudiant introdueixi un NIU vàlid (no buit), una sala existent, una data (`YYYY-MM-DD`) i una franja horària (`10:00-12:00`, `12:00-14:00`, `16:00-18:00` o `18:00-20:00`), el sistema ha de registrar l'usuari si no existeix i desar la reserva amb estat `'Activa'`.
- **RF-04 (Validació de Solapaments):** El sistema ha de rebutjar qualsevol intent de reserva si ja existeix una reserva amb estat `'Activa'` per a la mateixa `sala_id`, `data` i `franja_horaria`, llançant un error controlat sense duplicar el registre.
- **RF-05 (Cancel·lació de Reserva):** El sistema ha de permetre cancel·lar una reserva activa a partir del seu identificador `reserva_id`, canviant el seu estat a `'Cancel·lada'` o eliminant-la perquè la franja torni a estar disponible.
- **RF-06 (Interfície Web Principal):** En accedir a `GET /`, el sistema ha de mostrar una pàgina HTML/CSS en català amb el títol "AulaUAB - Reserva de Sales d'Estudi", el formulari "Nova Reserva" (camps NIU, selector de Sala, Data, selector de Franja Horària i botó "Reservar") i la taula d'estat de sales/reserves per a la data seleccionada.
- **RF-07 (Accions Web de Reserva i Cancel·lació):** En enviar `POST /reservar`, el sistema ha de crear la reserva i mostrar un missatge verd de confirmació o un missatge vermell d'error si hi ha solapament; en enviar `POST /cancelar/<reserva_id>`, ha de cancel·lar la reserva i actualitzar la vista.

### Increment 2:
- **RF-08 (Filtres de Cerca de Sales):** El sistema ha de permetre filtrar el llistat de sales per edifici (o "Tots") i per capacitat_minima (enter >= 1) mitjançant parametres de consulta a la vista principal (GET /?edifici=...&capacitat=...&data=...).
- **RF-09 (Calcul d'Estadistiques d'Ocupacio):** El sistema ha de calcular dinamicament per a la data seleccionada el nombre total de sales disponibles al cataleg, el total de reserves actives d'aquell dia i el percentatge d'ocupacio respecte al total de franges diaries (4 franges per sala).
- **RF-10 (Panell Superior Estadistic):** La interficie web ha de mostrar a la capçalera tres indicadors actualitzats en temps real: X Sales, Y Reserves Avui i Ocupacio: Z%.
- **RF-11 (Historial de Reserves per NIU):** El sistema ha de permetre cercar i visualitzar totes les reserves (actives i cancel·lades) associades a un niu d'estudiant concret mitjançant el parametre GET /?niu_historial=....
- **RF-12 (Modificacio de Reserva Existent):** El sistema ha de permetre editar la sala_id, la data o la franja_horaria d'una reserva activa mitjançant POST /editar/<reserva_id>.
- **RF-13 (Validacio en Edicio):** Abans de desar la modificacio d'una reserva, el sistema ha de verificar que la nova combinacio de sala, data i franja no estigui ocupada per una altra reserva activa diferent de la que s'esta editant.


## 5. Criteris d’acceptació i proves (Gherkin scenarios)
### Increment 1:
Feature: Gestió de dades i creació de reserves sense solapaments (Iteració 1 - Part A)

  Scenario: GS-01 Inicialització de la base de dades amb catàleg de sales
    Given la base de dades SQLite s'inicialitza per primera vegada
    When es consulta el catàleg de sales disponibles
    Then el sistema retorna 6 sales d'estudi amb nom, edifici, capacitat i equipament

  Scenario: GS-02 Creació correcta d'una reserva en franja lliure
    Given existeix la "Sala Estudi B1" i està lliure el "2026-12-10" a la franja "10:00-12:00"
    When l'estudiant amb NIU "1749657" crea una reserva per a aquesta sala, data i franja
    Then la reserva es desa a la base de dades amb estat "Activa"

  Scenario: GS-03 Bloqueig de reserva per solapament horari
    Given la "Sala Estudi B1" ja té una reserva "Activa" el "2026-12-10" de "10:00-12:00"
    When l'estudiant amb NIU "1601709" intenta reservar la mateixa sala, data i franja
    Then el sistema rebutja la reserva i manté únicament la reserva original
    
  Scenario: GS-04 Cancel·lació d'una reserva activa
    Given existeix una reserva activa amb ID 1 per a la "Sala Estudi B1"
    When l'estudiant prem "Cancel·lar" (POST /cancelar/1)
    Then la reserva deixa d'estar activa i la sala torna a figurar com a "Disponible"

  Scenario: GS-05 Visualització de la pàgina principal i creació via formulari web
    Given l'aplicació web Flask està en execució
    When l'estudiant envia el formulari POST /reservar amb NIU "1749657" i una sala lliure
    Then la resposta mostra la pàgina principal amb la reserva confirmada i el botó "Cancel·lar"

### Increment 2:
Feature: Filtres de cerca, panell estadistic, historial i edicio (Iteracio 2)

  Scenario: GS-06 Filtrat de sales per edifici i capacitat minima
    Given el cataleg conte sales als edificis "Enginyeria", "Biblioteca" i "Ciencies"
    When l'estudiant filtra per edifici "Enginyeria" i capacitat minima 6
    Then la taula mostra unicament les sales d'Enginyeria amb capacitat igual o superior a 6

  Scenario: GS-07 Actualitzacio del panell estadistic d'ocupacio
    Given hi ha 6 sales al sistema (24 franges diaries) i 6 reserves actives per al "2026-12-10"
    When es carrega la pagina principal per a aquesta data
    Then la barra superior mostra "6 Sales", "6 Reserves Avui" i "Ocupacio: 25%"

  Scenario: GS-08 Consulta d'historial de reserves per NIU
    Given l'estudiant "1749657" ha realitzat dues reserves al sistema
    When consulta el seu historial introduint el NIU "1749657"
    Then es llisten les seves reserves amb sala, data, franja horaria i estat

  Scenario: GS-09 Modificacio valida d'una reserva existent
    Given existeix una reserva activa amb ID 1 per a "10:00-12:00" i la franja "12:00-14:00" es lliure
    When l'estudiant modifica la reserva 1 a la franja "12:00-14:00"
    Then la reserva s'actualitza correctament sense duplicar registres

