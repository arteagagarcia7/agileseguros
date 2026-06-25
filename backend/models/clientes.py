# Se importan las librerias para manejar la base de datos y optional para indicar que un campo de
# la tabla puede ser nulo.
from typing import Optional
from sqlmodel import SQLModel, Field


# Se define el modelo de la tabla Clientes con los respectivos campos y tipo de datos.
class Cliente(SQLModel, table=True):
    __tablename__ = "clientes"

    Id: Optional[int] = Field(default=None, primary_key=True)
    Nombre: str = Field(max_length=100)
    Celular: str = Field(max_length=20)
    WhatsApp: str = Field(max_length=20)
    Correo: Optional[str] = Field(default=None, index=True)
