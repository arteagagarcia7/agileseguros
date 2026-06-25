# AgileSeguros 
 
**Sistema de gestión de cartera de pólizas de seguros para asesores independientes**
 
> Reemplaza el Excel manual con un tablero Kanban inteligente que prioriza automáticamente las pólizas según su criticidad regulatoria, evitando la pérdida de clientes por vencimientos no gestionados a tiempo.
 
---
 
## Demo
 
**[Ver video demo del proyecto](https://www.youtube.com/watch?v=9eT0JOUCrMY)**
 
> El video cubre el flujo principal del sistema, el diseño del tablero y la decisión técnica más relevante del proyecto.
 
![AgileSeguros Board](./screenshots/board.png)

---
 
## El problema que resuelve
 
María es asesora de seguros con 280 clientes activos. Cada semana filtra manualmente un Excel para detectar pólizas próximas a vencer, llama cliente por cliente y registra el resultado en columnas. El Excel se corrompe, se duplica y pierde contexto — lo que le cuesta entre 5 y 10 clientes al mes que se van con otro asesor antes de que ella pueda renovar su póliza.
 
**El factor crítico:** En Colombia, una póliza de auto vencida puede renovarse por el mismo intermediario dentro de los **30 días siguientes al vencimiento** sin perder historial del cliente. Pasado ese plazo, la operación se trata como nueva contratación y el asesor compite con el mercado abierto. AgileSeguros hace visible esa ventana de tiempo en todo momento.
 
---
 
## Funcionalidades principales
 
- **Tablero Kanban con 6 columnas** priorizadas por criticidad regulatoria y estado de gestión
- **Priorización automática** basada en días transcurridos desde el vencimiento de la póliza
- **Bitácora de seguimiento** por póliza con historial de las últimas 3 notas visible sin salir de la pantalla
- **Contador de intentos de contacto** por cliente
- **Acceso rápido** a WhatsApp y teléfono del cliente mediante popovers sin cambio de pantalla
- **Drag & drop** de tarjetas respetando el flujo de trabajo definido
- **Una sola pantalla** — toda la gestión centralizada sin navegación adicional
---
 
## Diseño del tablero
 
| Columna | Color | Criterio |
|--------|-------|----------|
| Máxima prioridad | Rojo | Póliza vencida entre 16 y 30 días — ventana de gracia crítica |
| Alta prioridad | Naranja | Póliza vencida entre 0 y 15 días |
| Próximas a vencer | Amarillo | Pólizas vigentes próximas al vencimiento |
| En seguimiento | zul | Casos que el asesor está gestionando activamente |
| Renovadas | Verde | Pólizas renovadas con éxito |
| Perdidas / +30 días | Gris | Casos no gestionados o con más de 30 días vencidos |
 
---
 
## 🛠 Stack técnico
 
**Backend**
- Python · FastAPI · SQLModel · SQLite · Pydantic · Pytest · HTTPX
**Frontend**
- JavaScript · Vue.js · Tailwind CSS · Axios
---
 
## Cómo correrlo
 
Requisitos previos: Python 3.10+, Node.js 18+
 
```bash
# 1. Backend
cd backend; .\venv\Scripts\activate; pip install -r requirements.txt; uvicorn app.main:app --reload
 
# 2. Frontend (nueva terminal)
cd frontend; npm install; npm run dev
```
 
La aplicación queda disponible en `http://localhost:5173`
La documentación de la API (Swagger UI) en `http://localhost:8000/docs`
 
```bash
# 3. Tests (opcional, desde /backend con venv activo)
cd backend; .\venv\Scripts\activate; $env:PYTHONPATH='.'; python -m pytest tests/test_tablero.py
```
 
---
 
## Arquitectura y decisiones técnicas
 
### API REST con FastAPI
Se eligió FastAPI sobre Flask o Django REST por su validación automática con Pydantic, generación de documentación Swagger sin configuración adicional y soporte nativo para tipos de datos modernos de Python. Para el alcance de este proyecto, su curva de aprendizaje es justificada por la productividad que ofrece.
 
### Una sola pantalla
Todos los popovers (notas, teléfono, WhatsApp) se despliegan sobre la pantalla principal sin navegación. Esto responde directamente al flujo de trabajo de María: durante una llamada con un cliente necesita acceder a su información y registrar una nota sin perder el contexto del tablero completo.
 
### SQLite como persistencia
Permite correr el sistema completamente en local sin dependencias externas, sin Docker y sin credenciales. Para el caso de uso de un asesor individual es suficiente. En un escenario multiusuario se migraría a PostgreSQL con cambios mínimos gracias al ORM SQLModel.
 
### Estado de póliza con prioridad sobre cálculo automático
Cuando una póliza tiene un estado asignado manualmente por el asesor (`en_seguimiento`, `renovada`, `perdida`), ese estado tiene prioridad sobre el cálculo derivado de la fecha de vencimiento. Esto evita que el sistema mueva automáticamente una tarjeta que el asesor ya está gestionando activamente.
 
### 5 endpoints REST limpios
Se diseñó la API para evitar reprocesos. Cada endpoint tiene una responsabilidad única y hace uso correcto de los verbos HTTP (GET, POST, PUT, PATCH, DELETE). El endpoint principal `/api/v1/tablero` resuelve toda la lógica de clasificación en una sola consulta JOIN para minimizar las peticiones al servidor.
 
---
 
## Qué se dejó fuera y por qué
 
**Autenticación:** Para el alcance de un sistema local de un asesor individual, la autenticación agrega complejidad sin aportar valor inmediato. En producción sería el primer componente a agregar.
 
**Soporte para pólizas no-auto:** El modelo de datos está preparado para múltiples tipos de seguro, pero la lógica de los 30 días de gracia regulatoria se aplicó a todos los tipos como supuesto simplificador. En producción cada tipo tendría su propia regla.
 
**Pasarela de pagos / confirmación de renovación:** Fuera del alcance. El sistema registra la renovación como acción del asesor, no como confirmación del pago.
 
**Docker:** Explícitamente excluido por requerimiento del proyecto para mantener el setup simple y local.
 
---
 
## Si esto fuera a producción
 
1. **Autenticación y multiusuario** — JWT + roles (asesor / administrador de agencia)
2. **Base de datos PostgreSQL** — para soportar múltiples asesores con carteras grandes
3. **Notificaciones automáticas** — alertas por email o WhatsApp cuando una póliza entra en zona crítica
4. **Integración con aseguradoras** — confirmación automática de renovación vía API
5. **Módulo de reportes** — tasa de retención, pólizas perdidas por período, efectividad del asesor
---
 
## Tiempo invertido
 
Aproximadamente *30 horas** distribuidas entre el sábado 30 de mayo y el jueves 4 de junio:
análisis del problema y escritura del spec, diseño en papel y mockups en Figma, investigación de la documentación del stack, implementación del backend y frontend, corrección de errores, implementación y corrección de pruebas automatizadas.
 
---
 
## Autor
 
**Carlos Andrés Arteaga**
[LinkedIn](https://www.linkedin.com/in/carlos-andres-arteaga) · [GitHub](https://github.com/arteagagarcia7)