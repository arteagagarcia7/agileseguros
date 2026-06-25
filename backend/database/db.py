# Se importan las librerias para manejar la base de datos con SQLModel y crear la conexión con SQLite.
# Se importan los modelos de las tablas para que puedan ser creadas en la base de datos.
from sqlmodel import create_engine, SQLModel, Session, select
from datetime import datetime, timedelta
from models.polizas import Poliza
from models.bitacoras import Bitacora
from models.clientes import Cliente


# Se define la URL de la base de datos SQLite y se crea el motor de conexión.
DATABASE_URL = "sqlite:///./agileseguros.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# Se define una función para crear la base de datos y tablas a partir de los modelos definidos.
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
