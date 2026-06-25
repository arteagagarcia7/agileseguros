# Spec — AgileSeguros
 
## Cómo entendí el problema
 
María es asesora de seguros independiente con 280 clientes activos. Su flujo de trabajo actual depende de un Excel que filtra manualmente cada semana para identificar pólizas próximas a vencer. El sistema falla en tres puntos concretos:
 
1. **Corrupción y duplicación de datos** — el Excel es frágil y no tiene control de versiones
2. **Pérdida de contexto** — no hay registro estructurado de qué se le ofreció a cada cliente ni cuántas veces se intentó contactarlo
3. **Pérdida de clientes** — entre 5 y 10 clientes al mes se van con otro asesor porque María no detecta el vencimiento a tiempo
El factor regulatorio lo hace más crítico: en Colombia existe una ventana de 30 días posteriores al vencimiento de una póliza de auto durante la cual el mismo intermediario puede renovarla sin que se trate como nueva contratación. Pasado ese plazo, el cliente queda expuesto al mercado y el asesor pierde la ventaja competitiva del historial. Esto convierte cada día dentro de esa ventana en un recurso de negocio con valor decreciente.
 
El problema no es solo de organización — es de visibilidad y tiempo.
 
---
 
## Qué decidí construir
 
Un tablero de gestión de cartera inspirado en Kanban, con una única pantalla principal, que clasifica automáticamente cada póliza según su criticidad regulatoria y permite al asesor registrar acciones sin salir de esa pantalla.
 
**Construí:**
- Tablero con 6 columnas priorizadas por estado y días transcurridos desde el vencimiento
- Sistema de prioridad automática basado en la fecha de expiración vs. la fecha actual
- Bitácora de seguimiento por póliza (notas con fecha y hora)
- Contador de intentos de contacto por cliente
- Popovers para WhatsApp, teléfono y notas — sin cambio de pantalla
- Drag & drop de tarjetas respetando el flujo de trabajo
- API REST con 5 endpoints limpios y documentación Swagger
- Pruebas automatizadas sobre los casos más críticos del negocio
**No construí:**
- Autenticación — para un sistema local de un asesor individual no aporta valor en este alcance
- Soporte diferenciado por tipo de póliza — se asumió que la ventana de 30 días aplica a todos los tipos como simplificación
- Confirmación de pago / integración con aseguradoras — fuera del alcance técnico de esta prueba
- Docker — excluido por requerimiento explícito
---
 
## Supuestos
 
1. **La ventana de 30 días aplica a todos los tipos de póliza**, no solo a las de auto. El enunciado especifica el contexto regulatorio para autos, pero para simplificar el modelo se aplicó el mismo criterio a hogar, vida y otros tipos.
2. **El primer día hábil de la semana** (lunes, o martes si el lunes es festivo) es cuando el asesor revisa y prioriza los casos. El sistema muestra siempre el estado actualizado, pero el flujo de trabajo asume esa cadencia semanal.
3. **Un asesor por instalación** — no se contempla multiusuario. El sistema corre localmente para un único asesor.
4. **El estado manual tiene prioridad sobre el cálculo automático** — si el asesor marcó una póliza como "en seguimiento", el sistema no la reclasifica automáticamente aunque cambien los días transcurridos. El asesor tiene control total sobre el estado de su gestión.
5. **Las pólizas con más de 30 días vencidas aparecen en la columna gris automáticamente** si no tienen un estado manual asignado, para reflejar que la ventana regulatoria ya venció.
---
 
## Flujo principal del sistema
 
```
Póliza sin gestión
       │
       ▼
¿Días desde vencimiento?
       │
       ├── Aún vigente (días > 0 para vencer) ──────────► Columna Amarilla
       ├── 0–15 días vencida ───────────────────────────► Columna Naranja (alta prioridad)
       ├── 16–30 días vencida ──────────────────────────► Columna Roja (máxima prioridad)
       └── +30 días vencida ────────────────────────────► Columna Gris (ventana cerrada)
 
Asesor mueve tarjeta a "En seguimiento"
       │
       ▼
Columna Azul — el asesor registra notas, suma contactos, espera respuesta del cliente
       │
       ├── Cliente renueva ──────────────────────────────► Columna Verde
       └── No se llega a acuerdo ────────────────────────► Columna Gris 
```
 
---
 
## Modelo de datos
 
### Clientes
| Campo | Tipo | Restricción |
|-------|------|-------------|
| id | INTEGER | PK, autoincrement |
| nombre | TEXT | NOT NULL |
| celular | TEXT | NOT NULL |
| whatsapp | TEXT | NOT NULL |
| correo | TEXT | opcional |
 
### Pólizas
| Campo | Tipo | Restricción |
|-------|------|-------------|
| id | INTEGER | PK, autoincrement |
| id_cliente | INTEGER | FK → Clientes |
| aseguradora | TEXT | NOT NULL |
| tipo_seguro | TEXT | NOT NULL |
| placa_vehiculo | TEXT | NOT NULL |
| marca_vehiculo | TEXT | NOT NULL |
| color_vehiculo | TEXT | NOT NULL |
| fecha_expiracion | DATE | NOT NULL |
| estado_poliza | TEXT | DEFAULT 'sin_gestion' |
| numero_contactos | INTEGER | DEFAULT 0 |
 
**Estados válidos:** `sin_gestion` · `en_seguimiento` · `renovada` · `perdida`
 
Cuando `estado_poliza = 'sin_gestion'`, la columna del tablero se determina por cálculo sobre `fecha_expiracion`. Cualquier otro estado tiene prioridad sobre ese cálculo.
 
### Bitácora
| Campo | Tipo | Restricción |
|-------|------|-------------|
| id | INTEGER | PK, autoincrement |
| id_poliza | INTEGER | FK → Pólizas |
| fecha_creada | DATETIME | NOT NULL |
| nota | TEXT | NOT NULL |
 
**Relaciones:** Clientes 1:N Pólizas · Pólizas 1:N Bitácora
 
---
 
## Endpoints
 
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/v1/tablero` | Retorna todas las pólizas clasificadas por columna con JOIN de cliente |
| PUT | `/api/v1/polizas/{id}/Estado_Poliza` | Actualiza el estado de una póliza (movimiento de columna) |
| POST | `/api/v1/polizas/{id}/bitacoras` | Agrega una nota a la bitácora de la póliza |
| DELETE | `/api/v1/bitacoras/{id}` | Elimina una nota de la bitácora |
| PATCH | `/api/v1/polizas/{id}/Numero_contactos` | Suma 1 al contador de intentos de contacto |
 
El endpoint `/api/v1/tablero` resuelve toda la lógica de clasificación en una sola consulta JOIN. Se priorizó hacer una sola petición con el paquete completo sobre múltiples peticiones ligeras, sacrificando algo de granularidad a cambio de simplicidad en el frontend.
 
---
 
## Trade-offs considerados
 
**Persistencia local vs. cloud:** Se eligió SQLite para cumplir el requerimiento de no usar Docker ni credenciales externas. El ORM SQLModel permite migrar a PostgreSQL con cambios mínimos si el sistema escala a multiusuario.
 
**Una petición pesada vs. múltiples peticiones ligeras:** El endpoint del tablero hace un JOIN y devuelve todo en una sola llamada. Esto hace el paquete más grande pero elimina waterfall de peticiones en el frontend y simplifica el estado del cliente.
 
**Estado manual vs. cálculo automático:** Dar prioridad al estado manual sobre el cálculo de fechas protege el trabajo del asesor — si está gestionando un caso activamente, el sistema no lo reclasifica sin su intervención. El trade-off es que una póliza puede quedar en "en seguimiento" indefinidamente si el asesor no la cierra.
 
**Sin autenticación:** Reduce la complejidad de setup y permite correr el sistema con 2 comandos. El trade-off es que cualquier persona con acceso a la máquina puede ver y modificar la cartera. Aceptable para uso local individual, inaceptable en producción multiusuario.
 
**Datos de clientes no se eliminan:** Al mover una tarjeta a la columna gris (perdida), el cliente y su póliza permanecen en la base de datos con estado actualizado. Esto protege el historial y permite futuras propuestas comerciales. El trade-off es que la base de datos crece con registros inactivos que requieren limpieza periódica en el largo plazo.