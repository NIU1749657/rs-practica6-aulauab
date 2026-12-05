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
## 4. Requisits
Increment 1:
(A completar per cada membre abans d'implementar la seva part)

Increment 2:
(A completar per cada membre abans d'implementar la seva part)

## 5. Criteris d’acceptació i proves (Gherkin scenarios)
Increment 1:
(A completar per cada membre abans d'implementar la seva part)

Increment 2:
(A completar per cada membre abans d'implementar la seva part)
