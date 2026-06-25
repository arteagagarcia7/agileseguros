# Se importa el de la libreria FastAPI para crear la aplicación web que luego se ejecutará. También se
# importa HTTPException para el manejo de errores, status para los codigos de estado HTTP, Depends
# para manejar las dependecias de la base de datos y CORSMiddleware para permitir el acceso a la API desde el frontend.
# Se importan las librerias de SQLModel, para el manejo de la base de datos, datetime y date para el manejo de fechas,
# List y Optional para el manejo de tipos de datos, y BaseModel para definir los modelos de datos que se reciben en las rutas.
# Se importan los modelos de las tablas para poder interactuar con la base de datos creada con engire y Session. Finalmente,
#  también se importa pydantic para definir los modelos de datos que se reciben en las rutas de la API.
from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from datetime import datetime, date
from typing import List, Optional
from database.db import create_db_and_tables, engine
from models.polizas import Poliza
from models.bitacoras import Bitacora
from models.clientes import Cliente
from pydantic import BaseModel


# Se crea la aplicación FastAPI con un título para la documentación de la API.
app = FastAPI(title="AgileSeguros API")


# Se definen las clases que representarán los modelos de datos que se recibirán en las rutas de las API
# las cuales heredan BaseModel de pydantic para validar los datos recibidos en las solicitudes HTTP.
# Estas clases definen los campos que se esperan recibir en las solicitudes.

# Esta clase de usa en el PUT para actualizar el estado de las polizas cuando cambian de columnas.
class EstadoActualizadoPoliza(BaseModel):
    Nuevo_Estado: str


class CrearBitacora(BaseModel):
    Id_Poliza: int
    Fecha_Creada: datetime
    Nota: str

# Esta clase se usa en el POST para crear clientes de cero y alimentar la base de datos.


class CrearCliente(BaseModel):
    Nombre: str
    Celular: str
    WhatsApp: str
    Correo: Optional[str] = None

# Esta clase se usa en el POST para crear una póliza de cero y alimentar la base de datos.


class CrearPoliza(BaseModel):
    Id_Cliente: int
    Aseguradora: str
    Tipo_Seguro: str
    Placa_Vehiculo: str
    Marca_Vehiculo: str
    Color_Vehiculo: str
    Fecha_Expiracion: date


class CrearNota(BaseModel):
    Nota: str


# Se agrega el middleware de CORS para permitir que el frontend pueda acceder sin problemas a la API,
# permitiendo solicitudes desde cualquier origen, credenciales, métodos y encabezados. Todo para el
# correcto funcionamiento de la aplicación web que se desarrollará en el frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Se definen las rutas de prueba de la API para verificar que funciona correctamente.

@app.get("/")
def inicio():
    return {"mensaje": "La API funciona "}


@app.get("/health")
def health_check():
    return {"status": "ok"}


# Se define un evento cuando arranca la app para crear la base de datos y las tablas.
@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# Se crea una conexión a la base de datos para que sea usada en los diferentes Endpoints.


def get_session():
    with Session(engine) as session:
        yield session


# Se define la ruta para obtener el tablero de casos, donde se consulta la BD para obtener todas las pólizas.
@app.get("/api/v1/tablero")
def get_tablero(session: Session = Depends(get_session)):
    # Obtener el total de pólizas
    polizas_db = session.exec(select(Poliza)).all()

    # Se inicializa el tablero con las categorias vacias para luego llenarlos con los casos que corresponde a cada una.
    tablero = {
        "casos_urgentes": [],
        "casos_criticos": [],
        "siguientes_casos": [],
        "casos_en_seguimiento": [],
        "casos_renovados": [],
        "casos_perdidos": []
    }

    # Se obtiene la fecha actual para luego calcular los días vencidos y días de gracia restantes para cada póliza.
    hoy = datetime.now().date()

    # Se itera con for cada póliza obtenida de la base de datos para obtener la información del cliente asociada a cada póliza.
    for poliza in polizas_db:

        # Se obtiene la información del cliente que esta asociado a la póliza actual.
        cliente = session.get(Cliente, poliza.Id_Cliente)

        # Se obtienen las últimas 3 notas de la bitácora asociadas a la póliza actual, las ordena por fecha de creación descendente.
        notas_db = session.exec(
            select(Bitacora)
            .where(Bitacora.Id_Poliza == poliza.Id)
            .order_by(Bitacora.Id.desc())
            .limit(3)
        ).all()

        # Se crea una lista de diccionarios con la información de cada nota obtenida, en la que se incluye el id, la fecha de creación y el texto de la nota.
        notas_json = [{"id_nota": nota.Id, "fecha": nota.Fecha_Creada,
                       "texto": nota.Nota} for nota in notas_db]

        # Se calcula la difrenecia en días entre la fecha actual y la fecha de expiración de la póliza para determinar los días vencidos y de gracia restantes.
        fecha_exp = poliza.Fecha_Expiracion
        dias_diferencia = (hoy - fecha_exp).days

        dias_vencidos = max(0, dias_diferencia)
        dias_gracia_restantes = max(
            0, 30 - dias_diferencia) if dias_diferencia > 0 else 30

        # Se crea un diccionario con toda la información relevante de la póliza, el cliente y las notas de la bitácora asociadas para ser usado en el front.
        tarjeta_data = {
            "id": poliza.Id,
            "id_cliente": poliza.Id_Cliente,
            "nombre_cliente": cliente.Nombre if cliente else "Desconocido",
            "celular_cliente": cliente.Celular if cliente else "Desconocido",
            "whatsapp_cliente": cliente.WhatsApp if cliente else "Desconocido",
            "correo_cliente": cliente.Correo if cliente else "Desconocido",
            "aseguradora": poliza.Aseguradora,
            "tipo_seguro": poliza.Tipo_Seguro,
            "placa_vehiculo": poliza.Placa_Vehiculo,
            "marca_vehiculo": poliza.Marca_Vehiculo,
            "color_vehiculo": poliza.Color_Vehiculo,
            "fecha_expiracion": poliza.Fecha_Expiracion,
            "estado_poliza": poliza.Estado_Poliza,
            "numero_contactos": poliza.Numero_Contactos,
            "dias_vencidos": dias_vencidos,
            "dias_gracia_restantes": dias_gracia_restantes,
            "notas_bitacora": notas_json
        }

        # Se crea un ciclo condicional con if para determinar la categoría a la que corresponde cada caso dependiendo el estado de la póliza y los
        # días vencidos o de gracia restantes, para ubicarlos en el tablero.
        if poliza.Estado_Poliza == "en_seguimiento":
            tablero["casos_en_seguimiento"].append(tarjeta_data)
        elif poliza.Estado_Poliza == "renovada":
            tablero["casos_renovados"].append(tarjeta_data)
        elif poliza.Estado_Poliza == "perdida":
            tablero["casos_perdidos"].append(tarjeta_data)
        else:
            if dias_diferencia > 30:
                tablero["casos_perdidos"].append(tarjeta_data)
            elif 16 <= dias_diferencia <= 30:
                tablero["casos_urgentes"].append(tarjeta_data)
            elif 0 <= dias_diferencia <= 15:
                tablero["casos_criticos"].append(tarjeta_data)
            else:
                tablero["siguientes_casos"].append(tarjeta_data)

    # Con lambda se ordenan las listas de los casos a mostrar en el tablero tomando en cuenta los días vencidos.
    tablero["casos_urgentes"].sort(
        key=lambda x: x["dias_vencidos"], reverse=True)
    tablero["casos_criticos"].sort(
        key=lambda x: x["dias_vencidos"], reverse=True)
    tablero["siguientes_casos"].sort(key=lambda x: x["fecha_expiracion"])

    # Se retorna el tablero con los casos organizados en las categorías correspondientes para ser mostrados en el tablero del frontend.
    return tablero


# Se define la ruta para crear un cliente nuevo, en donde payload es el modelo de datos que espera recibir en la solicitud HTTP y session
# que es la sesión de la BD por medio de la que se a crear el nuevo cliente en la misma.
@app.post("/api/v1/clientes", status_code=status.HTTP_201_CREATED)
def crear_cliente(payload: CrearCliente, session: Session = Depends(get_session)):
    nuevo_cliente = Cliente(
        Nombre=payload.Nombre,
        Celular=payload.Celular,
        WhatsApp=payload.WhatsApp,
        Correo=payload.Correo
    )
    session.add(nuevo_cliente)
    session.commit()
    session.refresh(nuevo_cliente)
    return {"mensaje": f"Cliente '{nuevo_cliente.Nombre}' creado con éxito.", "id_cliente": nuevo_cliente.Id}

# Se define la ruta para crear una poliza nueva, en donde payload es el modelo de datos que espera recibir en la solicitud HTTP y session
# que es la sesión de la BD por medio de la que se a crear la nueva póliza en la misma. También arroja un error si la poliza no identifica
# un cliente al cual asociarse. Si se crea con exito retornará un msj.


@app.post("/api/v1/polizas", status_code=status.HTTP_201_CREATED)
def crear_poliza(payload: CrearPoliza, session: Session = Depends(get_session)):
    cliente = session.get(Cliente, payload.Id_Cliente)
    if not cliente:
        raise HTTPException(
            status_code=404, detail="Error: el cliente no existe en el sistema")

    nueva_poliza = Poliza(
        Id_Cliente=payload.Id_Cliente,
        Aseguradora=payload.Aseguradora,
        Tipo_Seguro=payload.Tipo_Seguro,
        Placa_Vehiculo=payload.Placa_Vehiculo,
        Marca_Vehiculo=payload.Marca_Vehiculo,
        Color_Vehiculo=payload.Color_Vehiculo,
        Fecha_Expiracion=payload.Fecha_Expiracion,
        Estado_Poliza="sin_gestion",
        Numero_Contactos=0
    )
    session.add(nueva_poliza)
    session.commit()
    session.refresh(nueva_poliza)
    return {"mensaje": f"Póliza para el cliente '{cliente.Nombre}' creada con éxito.", "id_poliza": nueva_poliza.Id}


# Este post permite crear una bitacora con una nota de cero con el fin de almacenar datos en la BD igual que el cliente y pólizas.
@app.post("/api/v1/bitacoras", status_code=status.HTTP_201_CREATED)
def crear_bitacora(payload: CrearBitacora, session: Session = Depends(get_session)):

    # Primero se verifica que la póliza exista, si no existe msotrara un msj de error. Luego se valida que la nota de esa nueva
    # bitácora tenga información, si no tiene o si excede de caracteres también mostrará un error.
    poliza = session.get(Poliza, payload.Id_Poliza)

    if not poliza:
        raise HTTPException(
            status_code=404, detail="La poliza especificada no existe en el sistema")

    if not payload.Nota.strip():
        raise HTTPException(status_code=400, detail="La nota está vacía")

    if len(payload.Nota) > 180:
        raise HTTPException(400, "La nota supera el límite de 180 caracteres")

    # Se construye el nuevo registro de la nueva bitácora.
    nueva_bitacora = Bitacora(
        Id_Poliza=payload.Id_Poliza,
        Fecha_Creada=datetime.now(),
        Nota=payload.Nota
    )

    # Se agrega el nuevo registro, se guarda y se actualiza. Luego se muestra un msj de confirmación.
    session.add(nueva_bitacora)
    session.commit()
    session.refresh(nueva_bitacora)
    return {"mensaje": f"Bitácora agregada a la póliza {payload.Id_Poliza} con éxito.", "id_bitacora": nueva_bitacora.Id}


# Se define la ruta para crear una nota nueva en la bitácora, en donde payload es el modelo de datos que espera recibir en la solicitud HTTP y session
# que es la sesión de la BD por medio de la que se a crear una nota nueva en la bitácora.
@app.post("/api/v1/polizas/{id}/nota", status_code=status.HTTP_201_CREATED)
def crear_nota_bitacora(id: int, payload: CrearNota, session: Session = Depends(get_session)):

    # Primero se busca la poliza con el ID y si no la encuentra va a allojar un error 404, o si la nota va vacia o excede de caracteres muestra error 400.
    poliza = session.get(Poliza, id)

    if not poliza:
        raise HTTPException(status_code=404, detail="Póliza no encontrada")

    if not payload.Nota.strip():
        raise HTTPException(status_code=400, detail="La nota está vacía")

    if len(payload.Nota) > 180:
        raise HTTPException(400, "La nota supera el límite de 180 caracteres")

    # Se crea un registro nuevo de nota dentro de la bitácora
    nueva_nota = Bitacora(
        Id_Poliza=id,
        Fecha_Creada=datetime.now(),
        Nota=payload.Nota
    )

    # Se actualiza en la BD y muestra un msj de que se hizo correctamente.
    session.add(nueva_nota)
    session.commit()
    return {"mensaje": f"Nota agregada a la póliza {id} con éxito.", "id_nota": nueva_nota.Id}


# Se crea el Endpoint o ruta que se encarga de actualizar el estado de la póliza cuando un caso se mueve en el tablero Kanban.
@app.put("/api/v1/polizas/{id}/Estado_Poliza")
def actualizar_estado_poliza(id: int, payload: EstadoActualizadoPoliza, session: Session = Depends(get_session)):

    # Primero se identifica la póliza asociada, si no se encuentra se mostrará un error.
    poliza = session.get(Poliza, id)

    if not poliza:
        raise HTTPException(status_code=404, detail="Póliza no encontrada")

    # Se actualiza el estado a uno nuevo capturado por el payload, este estado va a tener prioridad sobre el cálculo que tiene como base la fecha de expiración
    # Se guarda el cambio y retorna un mensaje de confirmación.
    poliza.Estado_Poliza = payload.Nuevo_Estado
    session.add(poliza)
    session.commit()

    return {"mensaje": f"Póliza {id} fue movida '{payload.Nuevo_Estado}' con éxito."}


# Esta ruta permitirá al asesor eliminar una nota cuando esta quede mal documentada.
@app.delete("/api/v1/bitacoras/{id}")
def eliminar_nota_bitacora(id: int, session: Session = Depends(get_session)):

    # Primero se identifica la bitácora, si no se encuentra se mostrará un error 404 de no encontrada
    nota = session.get(Bitacora, id)

    if not nota:
        raise HTTPException(
            status_code=404, detail="Nota de la bitácora no encontrada")

    # Si se encuentra, se marca para eliminarla, se elimina y se guarda permanentemente en la BD, luego se muestra un msj de confirmación.
    session.delete(nota)
    session.commit()
    return {"mensaje": f"Nota {id} eliminada con éxito."}


# Esta ruta permitirá actualizar el contador de los contactos que se hicieron al cliente de la póliza, este solo se hará en la columna azul de seguimiento.
@app.patch("/api/v1/polizas/{id}/numero_contactos")
def incrementar_contactos_poliza(id: int, session: Session = Depends(get_session)):

    # Primero se identifica la poliza, si no se encuentra se mostrará un error. Luego se evalua el estado, si no está en_seguimiento mostrará un error.
    poliza = session.get(Poliza, id)

    if not poliza:
        raise HTTPException(status_code=404, detail="Póliza no encontrada")

    if poliza.Estado_Poliza != "en_seguimiento":
        raise HTTPException(
            status_code=400, detail="Solo se pueden incrementar contactos para pólizas en seguimiento")

    # Este va a incrementar de a 1 el contador, lo confirmará y lo guardará permanentemente. Finalmente, mostrará un msj de confirmación.
    poliza.Numero_Contactos += 1
    session.add(poliza)
    session.commit()
    return {"mensaje": f"El contador para la póliza {id} fue incrementado a {poliza.Numero_Contactos}."}
