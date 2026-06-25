# Primero se importa todas las librerías y todo lo que se requiere para las pruebas con pytest, para hacer simulaciones de peticiones HTTP
import pytest
from fastapi.testclient import TestClient
from app.main import app, get_session
from database.db import engine
from sqlmodel import Session, SQLModel, delete
from models.polizas import Poliza
from datetime import datetime, timedelta

# Ahora creamos todos los modelos de datos que se construyeron en models y se crean las tablas
SQLModel.metadata.create_all(engine)

# Se crea una sesión temporal del get session para proteger la base de datos real


def override_get_session():
    with Session(engine) as session:
        yield session


app.dependency_overrides[get_session] = override_get_session
client = TestClient(app)


# Con fixture se crea la limpieza de la base de datos de forma automatica y con yield se pausa mientras se ejecuta la prueba
# con el fin de borrar lo que se crea en la tabla de datos de poliza después de cada prueba.

@pytest.fixture(autouse=True)
def clean_database():
    yield
    with Session(engine) as session:
        session.exec(delete(Poliza))
        session.commit()

# Prueba uno, una solicitud get que ubique el caso en la columna de criticos.


def test_poliza_critica():

    # Creamos una póliza con fecha de hace 6 días con sus datos respectivos para su asignación
    poliza = Poliza(
        Id_Cliente=1, Aseguradora="Sura", Tipo_Seguro="Todo",
        Placa_Vehiculo="ABC123", Marca_Vehiculo="Mazda", Color_Vehiculo="Rojo",
        Fecha_Expiracion=(datetime.now() - timedelta(days=6)).date(),
        Estado_Poliza="sin_gestion"
    )

    # Se agregan los datos a la BD temporal
    with Session(engine) as session:
        session.add(poliza)
        session.commit()

    # Se realiza la consulta de tipo get que se encuentra en el main
    respuesta = client.get("/api/v1/tablero")
    datos = respuesta.json()

    # Se valida la respuesta, si es éxitosa muestra un código 200 y sino un 1
    assert respuesta.status_code == 200
    assert len(datos["casos_criticos"]) >= 1

# Prueba dos, una solicitud get que ubique el caso en la columna de urgentes.


def test_poliza_urgente():

    # Creamos una póliza con fecha de hace 22 días con sus datos respectivos para su asignación
    poliza = Poliza(
        Id_Cliente=1, Aseguradora="Sura", Tipo_Seguro="Todo",
        Placa_Vehiculo="XYZ987", Marca_Vehiculo="Kia", Color_Vehiculo="Azul",
        Fecha_Expiracion=(datetime.now() - timedelta(days=22)).date(),
        Estado_Poliza="sin_gestion"
    )

    # Se agregan los datos a la BD temporal
    with Session(engine) as session:
        session.add(poliza)
        session.commit()

    # Se realiza la consulta de tipo get que se encuentra en el main
    respuesta = client.get("/api/v1/tablero")
    datos = respuesta.json()

    # Se valida la respuesta, si es éxitosa muestra un código 200 y sino un 1
    assert respuesta.status_code == 200
    assert len(datos["casos_urgentes"]) >= 1
