# Se importan las librerias para manejar la base de datos y optional para indicar que un campo de
# la tabla puede ser nulo, y se se importa datetime para el manejo de fechas.
from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime

# Se define el modelo de la tabla Bitacoras con los respectivos campos y tipo de datos.


class Bitacora(SQLModel, table=True):
    __tablename__ = "bitacoras"

    Id: Optional[int] = Field(default=None, primary_key=True)
    Id_Poliza: int = Field(foreign_key="polizas.Id")
    Fecha_Creada: datetime = Field(default_factory=datetime.now)
    Nota: str = Field(max_length=180)
