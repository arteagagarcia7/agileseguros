# Se importan las librerias para manejar la base de datos y optional para indicar que un campo de
# la tabla puede ser nulo, y se se importa date para el manejo de fechas.
from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import date

# Se define el modelo de la tabla Polizas con los respectivos campos y tipo de datos.


class Poliza(SQLModel, table=True):
    __tablename__ = "polizas"

    Id: Optional[int] = Field(default=None, primary_key=True)
    Id_Cliente: int = Field(foreign_key="clientes.Id")
    Aseguradora: str
    Tipo_Seguro: str
    Placa_Vehiculo: str
    Marca_Vehiculo: str
    Color_Vehiculo: str
    Fecha_Expiracion: date
    Estado_Poliza: str = Field(default="sin_gestion")
    Numero_Contactos: int = Field(default=0)
