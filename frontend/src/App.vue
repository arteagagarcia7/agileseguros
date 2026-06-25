<script setup>

  // Se van a importar las dependencias que se necesitan para que el diseño del tablero Kanban funcione.
  import { ref, onMounted } from 'vue'
  import draggable from 'vuedraggable'
  import axios from 'axios'

  // La constante que tiene la URL del backend
  const API_URL = 'http://127.0.0.1:8000/api/v1'

  // Esta constante una un objeto reactivo que va a almacenar la información en forma de las 6 columnas que se pensaron para el
  // tablero kanban y que se trae con el get del main.
  const tablero = ref({
    casos_urgentes: [],
    casos_criticos: [],
    siguientes_casos: [],
    casos_en_seguimiento: [],
    casos_renovados: [],
    casos_perdidos: []
  })

  //Este se va a encargar de controlar la ventana en la que se van a agregar las notas.
  const modalNota = ref({
  abierto: false,
  polizaId: null,
  polizaNombre: '',
  polizaPlaca: '',
  texto: ''
  })

  // Este es el controlador del modal que permite abrir recuadro de la nota, dicionalmente trae el id de la póliza,
  // la información del cliente y de la placa del carro.
  const abrirModalNota = (poliza) => {
    modalNota.value.polizaId = poliza.id
    modalNota.value.polizaNombre = poliza.nombre_cliente
    modalNota.value.polizaPlaca = poliza.placa_vehiculo
    modalNota.value.texto = ''
    modalNota.value.abierto = true
  }

  //Este sirve para poder cerrar la ventana de la nota.
  const cerrarModalNota = () => {
    modalNota.value.abierto = false
  }

  // Este sirve para poder guardar la nota y que recarga automáticamente la nota para ver la nueva nota en tiempo real.
  const guardarNotaManual = async () => {
    const notaLimpia = modalNota.value.texto.trim()
    if(!notaLimpia){
      alert("La nota se encuentra vacía")
    }

    try {
      await axios.post(`${API_URL}/polizas/${modalNota.value.polizaId}/nota`, {
        Nota: modalNota.value.texto
      })
      modalNota.value.abierto =false
      await cargarTablero()
    } catch (error){
      console.error(error)
      alert("Hubo un error al guardar la nota")
    }
  }

  // Leer la base de datos por medio del endpoint get y va a traer todas las información de las tarjetas y llevarlas al tablero
  // con forme a lo que se establecio en ese endpoint
  const cargarTablero = async () => {
    try {
      const respuesta = await axios.get(`${API_URL}/tablero`)
      tablero.value = respuesta.data
    } catch (error) {
      console.error('Error al conectar con el backend:', error)
    }
  }
  // es función se ejecuta tan pronto se ejecuta el software para tarear la información y la renderiza para que sea visible en pantalla.
  onMounted(() => {
    cargarTablero()
  })

  // En este se va a controlar el movimiento, se verifica cual es la columna de origen y la de destino
  const verificarMovimiento = (evt) => {
    const columnaOrigen = evt.from.dataset.columna
    const columnaDestino = evt.to.dataset.columna

    // Con este ciclo if se busca que se respete el flujo, en el que se asigna como columna origen cada caso urgente, critico o siguiente
    // y la columna de destino debe ser en seguimiento
    if (['casos_urgentes', 'casos_criticos', 'siguientes_casos'].includes(columnaOrigen)) {
      return columnaDestino === 'casos_en_seguimiento'
    }
    // Aquí que los que estan en seguimiento ahora renuevan su columna de origen y la de destino será o renovados o perdidos
    if (columnaOrigen === 'casos_en_seguimiento') {
      return ['casos_renovados', 'casos_perdidos'].includes(columnaDestino)
    }
    // Con este return se bloquea otro tipo de movimiento que no se a los que ya se especificaron en el if
    return false
  }

  // Aquí permite que el endpoint Put se ejecute al sincronizarlo con el movimiento el cual se dispara cuando hay el verificarMovimiento se
  // ejecuta bien y si no se ejecuta bien no guarda el cambio de estado.
  const registrarCambioEstado = async (evt, nuevoEstadoBD) => {
    if (evt.added) {
      const poliza = evt.added.element
      try {
        await axios.put(`${API_URL}/polizas/${poliza.id}/Estado_Poliza`, {
          Nuevo_Estado: nuevoEstadoBD
        })
        poliza.estado_poliza = nuevoEstadoBD
      } catch (error) {
        console.error('Error al actualizar el estado:', error)
        alert('Error al guardar el movimiento en la base de datos.')
        cargarTablero()
      }
    }
  }

  // Aquí se permite que al sincronizar con el backend se pueda ejecutar el Patch haciendo una petición directa al mismo. En el 
  // Patch se verifica el estado y si es correcto se va a activar el contador, si no es correcto se va a mostrar el error.
  const incrementarContacto = async (poliza) => {
    try {
      const respuesta = await axios.patch(`${API_URL}/polizas/${poliza.id}/numero_contactos`)
      poliza.numero_contactos++
      console.log(respuesta.data.mensaje)
    } catch (error) {
      if (error.response && error.response.data && error.response.data.detail) {
        alert(`Error: ${error.response.data.detail}`)
      } else {
        alert('Operación no permitida en esta columna.')
      }
    }
  }

  // Este se conecta con el back para ejecutar el endpoint de delete el cual primero arroja un msj para confirmar. Con el try se ejecuta
  // se refresca la página, en caso de que no se pueda arrojará un error.
  const eliminarNota = async (idNota) => {
    const confirmacion = confirm('¿Estás seguro de que deseas eliminar permanentemente esta nota de la bitácora?')
    if (!confirmacion) return

    try {
      await axios.delete(`${API_URL}/bitacoras/${idNota}`)
      await cargarTablero() // Recargamos para que desaparezca del popover de inmediato
    } catch (error) {
      alert('No se pudo eliminar la nota seleccionada.')
    }
  }

  // Con este se hará uso de los botones y se conectará con el back para ejecutar de nuevo el PUT para el cambio de estado del caso.
  const ejecutarAccionDirecta = async (polizaId, nuevoEstado) => {
    const txtAlerta = nuevoEstado === 'renovada' ? 'RENOVADA' : 'PERDIDA'
    const confirmacion = confirm(`¿Deseas clasificar esta póliza directamente como ${txtAlerta}?`)
    if (!confirmacion) return

    try {
      await axios.put(`${API_URL}/polizas/${polizaId}/Estado_Poliza`, {
        Nuevo_Estado: nuevoEstado
      })
      await cargarTablero()
    } catch (error) {
      alert('Error al actualizar el estado del caso.')
    }
  }

</script>

<template>
  <div class="min-h-screen bg-gray-100 p-6">
    <!-- En este bloque se encuentra el nombre del software y lo que hace -->
    <header class="text-center mb-8"> 
      <h1 class="text-3xl font-extrabold text-slate-800 tracking-tight">AgileSeguros</h1> 
      <p class="text-slate-500 mt-1 text-sm">Tablero para la gestión de cartera de pólizas de autos</p> 
    </header>

    <!-- Este gran bloque contiene todas las 6 columnas en las que se van a estar moviento las tarjetas con un grid 6 para el ajuste de las mismas -->
    <div class="grid grid-cols-1 md:grid-cols-3 xl:grid-cols-6 gap-4 items-start">

      <!-- Este bloque contiene la primera columna que son los casos urgentes -->
      <div class="bg-red-50 border-t-4 border-red-500 rounded-xl p-3 shadow-xs min-h-[600px]">
        <h3 class="text-red-700 font-bold text-xs text-center mb-3 tracking-wider uppercase">
          Urgentes ({{ tablero.casos_urgentes.length }})
        </h3>
        <!-- Este también contiene el componente para que se puedan mover las tarjetas de una columna a otra conforme al flujo y se registre el cambio de estado -->
        <draggable 
          v-model="tablero.casos_urgentes" 
          group="polizas" 
          item-key="id"
          data-columna="casos_urgentes" 
          :move="verificarMovimiento"
          @change="registrarCambioEstado($event, 'sin_gestion')" 
          class="space-y-3 min-h-[500px]"
        >
          <!-- Este contiene todo lo que se va a mostrar en la tarjeta con sus respectivas interacciones -->
          <template #item="{ element }">
            
            <div class="bg-white p-4 rounded-xl shadow-xs border border-gray-100 hover:shadow-md transition-all space-y-3 relative group/card">
              <div class="flex justify-between items-start">
                <!-- Aquí se puede ver reflejada la información como el nombre del cliente y la placa del carro -->
                <div>
                  <h4 class="font-bold text-gray-800 text-sm leading-tight">{{ element.nombre_cliente }}</h4>
                  <span class="text-xs font-mono text-gray-400 bg-gray-50 px-1.5 py-0.5 rounded">{{ element.placa_vehiculo }}</span>
                </div>
                
                <!-- Aquí está la funcionalidad del botón para poder abrir y llenar una nota, también el popover para ver las ultimas 3 notas junto con su respectiva fecha y la función para borrarlas -->
                <div class="flex items-center space-x-1">
                  <button @click.stop="abrirModalNota(element)" title="Agregar Nota de Gestión" class="text-gray-400 hover:text-amber-600 transition-colors cursor-pointer p-1 rounded-sm hover:bg-gray-50">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                      <path stroke-linecap="round" stroke-linejoin="round" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L10.582 16.07a4.5 4.5 0 0 1-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 0 1 1.13-1.897l8.932-8.931Zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0 1 15.75 21H5.25A2.25 2.25 0 0 1 3 18.75V8.25A2.25 2.25 0 0 1 5.25 6H10" />
                    </svg>
                  </button>

                  <div class="relative group/popover">
                    <button class="text-gray-400 hover:text-blue-600 transition-colors cursor-pointer p-1 rounded-sm hover:bg-gray-50">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-4 h-4">
                        <path stroke-linecap="round" stroke-linejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.603 10.603Z" />
                      </svg>
                    </button>
                    <div class="absolute right-0 top-6 w-64 bg-gray-900 text-white text-xs rounded-xl p-3 shadow-xl hidden group-hover/popover:block z-50 space-y-2 border border-gray-700">
                      <p class="font-bold border-b border-gray-700 pb-1 text-blue-400">Últimas 3 Anotaciones:</p>
                      <ul v-if="element.notas_bitacora && element.notas_bitacora.length > 0" class="space-y-2 max-h-40 overflow-y-auto">
                        <li v-for="nota in element.notas_bitacora" :key="nota.id_nota" class="border-b border-gray-800 pb-1.5 last:border-0 flex justify-between items-start space-x-2">
                          <div class="flex-1">
                            <span class="text-[9px] text-gray-400 block font-mono">{{ nota.fecha.replace('T', ' ').substring(0, 16) }}</span>
                            <p class="text-gray-200">{{ nota.texto }}</p>
                          </div>
                          <button @click.stop="eliminarNota(nota.id_nota)" title="Eliminar Comentario" class="text-gray-500 hover:text-red-400 transition-colors p-0.5 rounded cursor-pointer mt-2">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3 h-3">
                              <path stroke-linecap="round" stroke-linejoin="round" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0" />
                            </svg>
                          </button>
                        </li>
                      </ul>
                      <p v-else class="text-gray-400 italic text-[11px]">No hay historial registrado.</p>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Este contiene la información de la aseguradora, el tipo de seguro, la marca y el color del auto  -->
              <div class="text-xs text-gray-500 space-y-0.5 bg-gray-50 p-2 rounded-lg">
                <p><span class="font-medium text-gray-700">Aseguradora:</span> {{ element.aseguradora }}</p>
                <p><span class="font-medium text-gray-700">Seguro:</span> {{ element.tipo_seguro }}</p>
                <p><span class="font-medium text-gray-700">Vehículo:</span> {{ element.marca_vehiculo }} ({{ element.color_vehiculo }})</p>
              </div>

              <!-- Aquí se ve la última nota que se registro en la bitácora -->
              <div class="text-xs border-l-2 border-amber-400 pl-2 py-0.5 my-1 bg-amber-50/50 rounded-r-md">
                <span class="text-[9px] font-bold text-amber-700 uppercase block tracking-wider">Último comentario:</span>
                <p class="text-gray-600 italic line-clamp-2 leading-snug">
                  {{ element.notas_bitacora && element.notas_bitacora.length > 0 ? element.notas_bitacora[0].texto : 'Sin comentarios de gestión registrados.' }}
                </p>
              </div>

              <!-- Aquí se verán el número de contactos que se hicieron junto con el botón de contador, los días de vencida y de gracia que tiene la póliza -->
              <div class="flex justify-between items-center text-[11px] pt-1">
                <div class="flex items-center space-x-1 bg-blue-50 text-blue-700 px-2 py-1 rounded-full font-medium">
                  <span>Contactos:</span>
                  <span class="font-bold">{{ element.numero_contactos }}</span>
                  <button @click.stop="incrementarContacto(element)" class="ml-1 bg-blue-600 text-white rounded-full w-3.5 h-3.5 flex items-center justify-center hover:bg-blue-700 transition-colors cursor-pointer font-bold text-xs">+</button>
                </div>
                <div class="text-right space-y-0.5 text-gray-400">
                  <p v-if="element.dias_vencidos > 0" class="text-red-600 font-medium">Vencido: {{ element.dias_vencidos }} días</p>
                  <p v-else class="text-green-600">Gracia: {{ element.dias_gracia_restantes }} d</p>
                </div>
              </div>

              <hr class="border-gray-100 my-1">

              <!-- Aquí se verá la información del celular y whatsapp del cliente, junto con los botones para mover directamente a la columna de renovados o perdidos, pero su función solo está disponible en la columna de en seguimiento -->
              <div class="flex justify-between items-center pt-0.5">
                <div class="flex space-x-1.5">
                  <div class="relative group/contact">
                    <button class="p-1.5 rounded-lg bg-gray-100 text-gray-600 hover:bg-blue-50 hover:text-blue-600 transition-all cursor-pointer">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M10.5 1.5H8.25A2.25 2.25 0 0 0 6 3.75v16.5a2.25 2.25 0 0 0 2.25 2.25h7.5A2.25 2.25 0 0 0 18 20.25V3.75a2.25 2.25 0 0 0-2.25-2.25H13.5m-3 0V3h3V1.5m-3 0h3m-3 18.75h3" />
                      </svg>
                    </button>
                    <div class="absolute bottom-7 left-0 bg-gray-800 text-white text-[11px] rounded-md py-1 px-2.5 shadow-md hidden group-hover/contact:block whitespace-nowrap z-50">
                      {{ element.celular_cliente }}
                    </div>
                  </div>

                  <div class="relative group/contact">
                    <button class="p-1.5 rounded-lg bg-gray-100 text-gray-600 hover:bg-green-50 hover:text-green-600 transition-all cursor-pointer">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M8.625 12a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H8.25m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H12m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 0 1-2.555-.337A5.972 5.972 0 0 1 5.41 20.97a.598.598 0 0 1-.655-.077.598.598 0 0 1-.165-.63l.81-2.596A7.948 7.948 0 0 1 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25Z" />
                      </svg>
                    </button>
                    <div class="absolute bottom-7 left-0 bg-gray-800 text-white text-[11px] rounded-md py-1 px-2.5 shadow-md hidden group-hover/contact:block whitespace-nowrap z-50">
                      {{ element.whatsapp_cliente }}
                    </div>
                  </div>
                </div>

                <div class="flex space-x-1">
                  <button @click.stop="ejecutarAccionDirecta(element.id, 'perdida')" title="Mover a Perdida" class="p-1.5 rounded-lg bg-red-50 text-red-600 hover:bg-red-600 hover:text-white transition-all cursor-pointer">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" class="w-3 h-3">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M6 18 18 6M6 6l12 12" />
                    </svg>
                  </button>
                  <button @click.stop="ejecutarAccionDirecta(element.id, 'renovada')" title="Mover a Renovada" class="p-1.5 rounded-lg bg-green-50 text-green-600 hover:bg-green-600 hover:text-white transition-all cursor-pointer">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" class="w-3.5 h-3.5">
                      <path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          </template>
        </draggable>
      </div>

      <!-- Este código es en su mayoría copia del codigo anterior solo que orientado a la columna de casos Criticos -->
      <div class="bg-orange-50 border-t-4 border-orange-500 rounded-xl p-3 shadow-xs min-h-[600px]">
        <h3 class="text-orange-700 font-bold text-xs text-center mb-3 tracking-wider uppercase">
          Críticos ({{ tablero.casos_criticos.length }})
        </h3>
        <draggable v-model="tablero.casos_criticos" group="polizas" item-key="id" data-columna="casos_criticos" :move="verificarMovimiento" @change="registrarCambioEstado($event, 'sin_gestion')" class="space-y-3 min-h-[500px]">
          <template #item="{ element }">
            <div class="bg-white p-4 rounded-xl shadow-xs border border-gray-100 hover:shadow-md transition-all space-y-3 relative">
              <div class="flex justify-between items-start">
                <div>
                  <h4 class="font-bold text-gray-800 text-sm">{{ element.nombre_cliente }}</h4>
                  <span class="text-xs font-mono text-gray-400 bg-gray-50 px-1.5 py-0.5 rounded">{{ element.placa_vehiculo }}</span>
                </div>
                <div class="flex items-center space-x-1">
                  <button @click.stop="abrirModalNota(element)" class="text-gray-400 hover:text-amber-600 p-1 rounded-sm">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                      <path stroke-linecap="round" stroke-linejoin="round" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L10.582 16.07a4.5 4.5 0 0 1-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 0 1 1.13-1.897l8.932-8.931Zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0 1 15.75 21H5.25A2.25 2.25 0 0 1 3 18.75V8.25A2.25 2.25 0 0 1 5.25 6H10" />
                    </svg>
                  </button>
                  <div class="relative group/popover">
                    <button class="text-gray-400 hover:text-blue-600 p-1">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-4 h-4">
                        <path stroke-linecap="round" stroke-linejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.603 10.603Z" />
                      </svg>
                    </button>
                    <div class="absolute right-0 top-6 w-64 bg-gray-900 text-white text-xs rounded-xl p-3 shadow-xl hidden group-hover/popover:block z-50 space-y-2">
                      <p class="font-bold border-b border-gray-700 pb-1 text-blue-400">Últimas 3 Anotaciones:</p>
                      <ul v-if="element.notas_bitacora && element.notas_bitacora.length > 0" class="space-y-2">
                        <li v-for="nota in element.notas_bitacora" :key="nota.id_nota" class="border-b border-gray-800 pb-1.5 flex justify-between items-start">
                          <div class="flex-1">
                            <span class="text-[9px] text-gray-400 block font-mono">{{ nota.fecha.split('T')[0] }}</span>
                            <p class="text-gray-200">{{ nota.texto }}</p>
                          </div>
                          <button @click.stop="eliminarNota(nota.id_nota)" class="text-gray-500 hover:text-red-400 p-0.5">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3 h-3">
                              <path stroke-linecap="round" stroke-linejoin="round" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0" />
                            </svg>
                          </button>
                        </li>
                      </ul>
                      <p v-else class="text-gray-400 italic text-[11px]">No hay historial registrado.</p>
                    </div>
                  </div>
                </div>
              </div>
              <div class="text-xs text-gray-500 bg-gray-50 p-2 rounded-lg"><p>Aseguradora: {{ element.aseguradora }}</p><p>Seguro: {{ element.tipo_seguro }}</p></div>
              <div class="text-xs border-l-2 border-amber-400 pl-2 py-0.5 bg-amber-50/50 rounded-r-md">
                <p class="text-gray-600 italic line-clamp-2">{{ element.notas_bitacora && element.notas_bitacora.length > 0 ? element.notas_bitacora[0].texto : 'Sin comentarios registrados.' }}</p>
              </div>
              <div class="flex justify-between items-center text-[11px]">
                <div class="flex items-center space-x-1 bg-blue-50 text-blue-700 px-2 py-1 rounded-full">
                  <span class="font-bold">Contactos: {{ element.numero_contactos }}</span>
                  <button @click.stop="incrementarContacto(element)" class="ml-1 bg-blue-600 text-white rounded-full w-3.5 h-3.5 flex items-center justify-center font-bold text-xs">+</button>
                </div>
                <p class="text-red-600 font-medium">Vencido: {{ element.dias_vencidos }} d</p>
              </div>
              <div class="flex justify-between items-center pt-1 border-t border-gray-100">
                <div class="flex space-x-1.5">
                  <div class="relative group/contact">
                    <button class="p-1 rounded bg-gray-100 text-gray-600">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M10.5 1.5H8.25A2.25 2.25 0 0 0 6 3.75v16.5a2.25 2.25 0 0 0 2.25 2.25h7.5A2.25 2.25 0 0 0 18 20.25V3.75a2.25 2.25 0 0 0-2.25-2.25H13.5m-3 0V3h3V1.5m-3 0h3m-3 18.75h3" />
                      </svg>
                    </button>
                    <div class="absolute bottom-6 left-0 bg-gray-800 text-white text-[11px] rounded py-0.5 px-2 hidden group-hover/contact:block whitespace-nowrap z-50">{{ element.celular_cliente }}</div>
                  </div>
                  <div class="relative group/contact">
                    <button class="p-1 rounded bg-gray-100 text-gray-600">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M8.625 12a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H8.25m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H12m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 0 1-2.555-.337A5.972 5.972 0 0 1 5.41 20.97a.598.598 0 0 1-.655-.077.598.598 0 0 1-.165-.63l.81-2.596A7.948 7.948 0 0 1 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25Z" />
                      </svg>
                    </button>
                    <div class="absolute bottom-6 left-0 bg-gray-800 text-white text-[11px] rounded py-0.5 px-2 hidden group-hover/contact:block whitespace-nowrap z-50">{{ element.whatsapp_cliente }}</div></div>
                </div>
                <div class="flex space-x-1">
                  <button @click.stop="ejecutarAccionDirecta(element.id, 'perdida')" class="p-1 rounded bg-red-50 text-red-600">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" class="w-3 h-3">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M6 18 18 6M6 6l12 12" />
                    </svg>
                  </button>
                  <button @click.stop="ejecutarAccionDirecta(element.id, 'renovada')" class="p-1 rounded bg-green-50 text-green-600">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" class="w-3.5 h-3.5">
                      <path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          </template>
        </draggable>
      </div>

      <!-- Este código es en su mayoría copia del codigo anterior solo que orientado a la columna de casos por vencer -->
      <div class="bg-yellow-50 border-t-4 border-yellow-400 rounded-xl p-3 shadow-xs min-h-[600px]">
        <h3 class="text-yellow-800 font-bold text-xs text-center mb-3 tracking-wider uppercase">
          Por Vencer ({{ tablero.siguientes_casos.length }})
        </h3>
        <draggable v-model="tablero.siguientes_casos" group="polizas" item-key="id" data-columna="siguientes_casos" :move="verificarMovimiento" @change="registrarCambioEstado($event, 'sin_gestion')" class="space-y-3 min-h-[500px]">
          <template #item="{ element }">
            <div class="bg-white p-4 rounded-xl shadow-xs border border-gray-100 hover:shadow-md transition-all space-y-3 relative">
              <div class="flex justify-between items-start">
                <div><h4 class="font-bold text-gray-800 text-sm">{{ element.nombre_cliente }}</h4><span class="text-xs font-mono text-gray-400 bg-gray-50 px-1.5 py-0.5 rounded">{{ element.placa_vehiculo }}</span></div>
                <div class="flex items-center space-x-1">
                  <button @click.stop="abrirModalNota(element)" class="text-gray-400 hover:text-amber-600 p-1 rounded-sm">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                      <path stroke-linecap="round" stroke-linejoin="round" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L10.582 16.07a4.5 4.5 0 0 1-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 0 1 1.13-1.897l8.932-8.931Zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0 1 15.75 21H5.25A2.25 2.25 0 0 1 3 18.75V8.25A2.25 2.25 0 0 1 5.25 6H10" />
                    </svg>
                  </button>
                  <div class="relative group/popover">
                    <button class="text-gray-400 hover:text-blue-600 p-1">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-4 h-4">
                        <path stroke-linecap="round" stroke-linejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.603 10.603Z" />
                      </svg>
                    </button>
                    <div class="absolute right-0 top-6 w-64 bg-gray-900 text-white text-xs rounded-xl p-3 shadow-xl hidden group-hover/popover:block z-50 space-y-2">
                      <p class="font-bold border-b border-gray-700 pb-1 text-blue-400">Últimas 3 Anotaciones:</p>
                      <ul v-if="element.notas_bitacora && element.notas_bitacora.length > 0" class="space-y-2">
                        <li v-for="nota in element.notas_bitacora" :key="nota.id_nota" class="border-b border-gray-800 pb-1.5 flex justify-between items-start">
                          <div class="flex-1">
                            <span class="text-[9px] text-gray-400 block font-mono">{{ nota.fecha.split('T')[0] }}</span>
                            <p class="text-gray-200">{{ nota.texto }}</p>
                          </div>
                          <button @click.stop="eliminarNota(nota.id_nota)" class="text-gray-500 hover:text-red-400 p-0.5">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3 h-3">
                              <path stroke-linecap="round" stroke-linejoin="round" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0" />
                            </svg>
                          </button>
                        </li>
                      </ul>
                      <p v-else class="text-gray-400 italic text-[11px]">No hay historial registrado.</p>
                    </div>
                  </div>
                </div>
              </div>
              <div class="text-xs text-gray-500 bg-gray-50 p-2 rounded-lg"><p>Aseguradora: {{ element.aseguradora }}</p><p>Seguro: {{ element.tipo_seguro }}</p></div>
              <div class="text-xs border-l-2 border-amber-400 pl-2 py-0.5 bg-amber-50/50 rounded-r-md"><p class="text-gray-600 italic line-clamp-2">{{ element.notas_bitacora && element.notas_bitacora.length > 0 ? element.notas_bitacora[0].texto : 'Sin comentarios registrados.' }}</p></div>
              <div class="flex justify-between items-center text-[11px]">
                <div class="flex items-center space-x-1 bg-blue-50 text-blue-700 px-2 py-1 rounded-full">
                  <span>Contactos: {{ element.numero_contactos }}</span>
                  <button @click.stop="incrementarContacto(element)" class="ml-1 bg-blue-600 text-white rounded-full w-3.5 h-3.5 flex items-center justify-center font-bold text-xs">+</button>
                </div>
                <p class="text-green-600 font-medium">Gracia: {{ element.dias_gracia_restantes }} d</p>
              </div>
              <div class="flex justify-between items-center pt-1 border-t border-gray-100">
                <div class="flex space-x-1.5">
                  <div class="relative group/contact">
                    <button class="p-1 rounded bg-gray-100 text-gray-600">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M10.5 1.5H8.25A2.25 2.25 0 0 0 6 3.75v16.5a2.25 2.25 0 0 0 2.25 2.25h7.5A2.25 2.25 0 0 0 18 20.25V3.75a2.25 2.25 0 0 0-2.25-2.25H13.5m-3 0V3h3V1.5m-3 0h3m-3 18.75h3" />
                      </svg>
                    </button>
                    <div class="absolute bottom-6 left-0 bg-gray-800 text-white text-[11px] rounded py-0.5 px-2 hidden group-hover/contact:block whitespace-nowrap z-50">{{ element.celular_cliente }}</div>
                  </div>
                  <div class="relative group/contact">
                    <button class="p-1 rounded bg-gray-100 text-gray-600">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M8.625 12a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H8.25m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H12m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 0 1-2.555-.337A5.972 5.972 0 0 1 5.41 20.97a.598.598 0 0 1-.655-.077.598.598 0 0 1-.165-.63l.81-2.596A7.948 7.948 0 0 1 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25Z" />
                      </svg>
                    </button>
                    <div class="absolute bottom-6 left-0 bg-gray-800 text-white text-[11px] rounded py-0.5 px-2 hidden group-hover/contact:block whitespace-nowrap z-50">{{ element.whatsapp_cliente }}</div>
                  </div>
                </div>
                <div class="flex space-x-1">
                  <button @click.stop="ejecutarAccionDirecta(element.id, 'perdida')" class="p-1 rounded bg-red-50 text-red-600">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" class="w-3 h-3">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M6 18 18 6M6 6l12 12" />
                    </svg>
                  </button>
                  <button @click.stop="ejecutarAccionDirecta(element.id, 'renovada')" class="p-1 rounded bg-green-50 text-green-600">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" class="w-3.5 h-3.5">
                      <path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          </template>
        </draggable>
      </div>

      <!-- Este código es en su mayoría copia del codigo anterior solo que orientado a la columna de casos En seguimiento -->
      <div class="bg-blue-50 border-t-4 border-blue-500 rounded-xl p-3 shadow-xs min-h-[600px]">
        <h3 class="text-blue-700 font-bold text-xs text-center mb-3 tracking-wider uppercase">
          En Seguimiento ({{ tablero.casos_en_seguimiento.length }})
        </h3>
        <draggable v-model="tablero.casos_en_seguimiento" group="polizas" item-key="id" data-columna="casos_en_seguimiento" :move="verificarMovimiento" @change="registrarCambioEstado($event, 'en_seguimiento')" class="space-y-3 min-h-[500px]">
          <template #item="{ element }">
            <div class="bg-white p-4 rounded-xl shadow-xs border border-gray-100 hover:shadow-md transition-all space-y-3 relative">
              <div class="flex justify-between items-start">
                <div><h4 class="font-bold text-gray-800 text-sm">{{ element.nombre_cliente }}</h4><span class="text-xs font-mono text-gray-400 bg-gray-50 px-1.5 py-0.5 rounded">{{ element.placa_vehiculo }}</span></div>
                <div class="flex items-center space-x-1">
                  <button @click.stop="abrirModalNota(element)" class="text-gray-400 hover:text-amber-600 p-1 rounded-sm">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                      <path stroke-linecap="round" stroke-linejoin="round" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L10.582 16.07a4.5 4.5 0 0 1-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 0 1 1.13-1.897l8.932-8.931Zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0 1 15.75 21H5.25A2.25 2.25 0 0 1 3 18.75V8.25A2.25 2.25 0 0 1 5.25 6H10" />
                    </svg>
                  </button>
                  <div class="relative group/popover">
                    <button class="text-gray-400 hover:text-blue-600 p-1">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-4 h-4">
                        <path stroke-linecap="round" stroke-linejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.603 10.603Z" />
                      </svg>
                    </button>
                    <div class="absolute right-0 top-6 w-64 bg-gray-900 text-white text-xs rounded-xl p-3 shadow-xl hidden group-hover/popover:block z-50 space-y-2">
                      <p class="font-bold border-b border-gray-700 pb-1 text-blue-400">Últimas 3 Anotaciones:</p>
                      <ul v-if="element.notas_bitacora && element.notas_bitacora.length > 0" class="space-y-2">
                        <li v-for="nota in element.notas_bitacora" :key="nota.id_nota" class="border-b border-gray-800 pb-1.5 flex justify-between items-start">
                          <div class="flex-1">
                            <span class="text-[9px] text-gray-400 block font-mono">{{ nota.fecha.split('T')[0] }}</span>
                            <p class="text-gray-200">{{ nota.texto }}</p>
                          </div>
                          <button @click.stop="eliminarNota(nota.id_nota)" class="text-gray-500 hover:text-red-400 p-0.5">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3 h-3">
                              <path stroke-linecap="round" stroke-linejoin="round" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0" />
                            </svg>
                          </button>
                        </li>
                      </ul>
                      <p v-else class="text-gray-400 italic text-[11px]">No hay historial registrado.</p>
                    </div>
                  </div>
                </div>
              </div>
              <div class="text-xs text-gray-500 bg-gray-50 p-2 rounded-lg">
                <p>Aseguradora: {{ element.aseguradora }}</p><p>Seguro: {{ element.tipo_seguro }}</p>
              </div>
              <div class="text-xs border-l-2 border-amber-400 pl-2 py-0.5 bg-amber-50/50 rounded-r-md">
                <p class="text-gray-600 italic line-clamp-2">{{ element.notas_bitacora && element.notas_bitacora.length > 0 ? element.notas_bitacora[0].texto : 'Sin comentarios registrados.' }}</p>
              </div>
              <div class="flex justify-between items-center text-[11px]">
                <div class="flex items-center space-x-1 bg-blue-50 text-blue-700 px-2 py-1 rounded-full">
                  <span>Contactos: {{ element.numero_contactos }}</span>
                  <button @click.stop="incrementarContacto(element)" class="ml-1 bg-blue-600 text-white rounded-full w-3.5 h-3.5 flex items-center justify-center font-bold text-xs">+</button>
                </div>
              </div>
              <div class="flex justify-between items-center pt-1 border-t border-gray-100">
                <div class="flex space-x-1.5">
                  <div class="relative group/contact">
                    <button class="p-1 rounded bg-gray-100 text-gray-600">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M10.5 1.5H8.25A2.25 2.25 0 0 0 6 3.75v16.5a2.25 2.25 0 0 0 2.25 2.25h7.5A2.25 2.25 0 0 0 18 20.25V3.75a2.25 2.25 0 0 0-2.25-2.25H13.5m-3 0V3h3V1.5m-3 0h3m-3 18.75h3" />
                      </svg>
                    </button>
                    <div class="absolute bottom-6 left-0 bg-gray-800 text-white text-[11px] rounded py-0.5 px-2 hidden group-hover/contact:block whitespace-nowrap z-50">{{ element.celular_cliente }}</div>
                  </div>
                  <div class="relative group/contact">
                    <button class="p-1 rounded bg-gray-100 text-gray-600">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3.5 h-3.5">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M8.625 12a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H8.25m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H12m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 0 1-2.555-.337A5.972 5.972 0 0 1 5.41 20.97a.598.598 0 0 1-.655-.077.598.598 0 0 1-.165-.63l.81-2.596A7.948 7.948 0 0 1 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25Z" />
                      </svg>
                    </button>
                    <div class="absolute bottom-6 left-0 bg-gray-800 text-white text-[11px] rounded py-0.5 px-2 hidden group-hover/contact:block whitespace-nowrap z-50">{{ element.whatsapp_cliente }}</div>
                  </div>
                </div>
                <div class="flex space-x-1">
                  <button @click.stop="ejecutarAccionDirecta(element.id, 'perdida')" class="p-1 rounded bg-red-50 text-red-600">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" class="w-3 h-3">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M6 18 18 6M6 6l12 12" />
                    </svg></button>
                    <button @click.stop="ejecutarAccionDirecta(element.id, 'renovada')" class="p-1 rounded bg-green-50 text-green-600">
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" class="w-3.5 h-3.5">
                        <path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                      </svg>
                    </button>
                  </div>
              </div>
            </div>
          </template>
        </draggable>
      </div>

      <!-- Este código contiene lo que va a mostrarse en la columna de Renovadas que en su mayoria tiene solo los datos del cliente y que fue renovada -->
      <div class="bg-green-50 border-t-4 border-green-500 rounded-xl p-3 shadow-xs min-h-[600px]">
        <h3 class="text-green-700 font-bold text-xs text-center mb-3 tracking-wider uppercase">
          Renovadas ({{ tablero.casos_renovados.length }})
        </h3>
        <draggable v-model="tablero.casos_renovados" group="polizas" item-key="id" data-columna="casos_renovados" :move="verificarMovimiento" @change="registrarCambioEstado($event, 'renovada')" class="space-y-3 min-h-[500px]">
          <template #item="{ element }">
            <div class="bg-white p-3 rounded-xl border border-gray-100 opacity-85">
              <h4 class="font-bold text-gray-800 text-sm">{{ element.nombre_cliente }}</h4>
              <p class="text-xs text-gray-500 font-mono">{{ element.placa_vehiculo }}</p>
              <span class="text-[10px] bg-green-100 text-green-800 px-2 py-0.5 rounded-md font-bold mt-2 inline-block">Póliza Renovada</span>
            </div>
          </template>
        </draggable>
      </div>

      <!-- Este código contiene lo que va a mostrarse en la columna de Perdidas que es la información del cliente y que fue una póliza perdida -->
      <div class="bg-gray-100 border-t-4 border-gray-400 rounded-xl p-3 shadow-xs min-h-[600px]">
        <h3 class="text-gray-700 font-bold text-xs text-center mb-3 tracking-wider uppercase">
          Perdidas ({{ tablero.casos_perdidos.length }})
        </h3>
        <draggable v-model="tablero.casos_perdidos" group="polizas" item-key="id" data-columna="casos_perdidos" :move="verificarMovimiento" @change="registrarCambioEstado($event, 'perdida')" class="space-y-3 min-h-[500px]">
          <template #item="{ element }">
            <div class="bg-white p-3 rounded-xl border border-gray-100 opacity-70">
              <h4 class="font-bold text-gray-800 text-sm-strike line-through text-gray-400">{{ element.nombre_cliente }}</h4>
              <p class="text-xs text-gray-400 font-mono">{{ element.placa_vehiculo }}</p>
              <span class="text-[10px] bg-red-100 text-red-800 px-2 py-0.5 rounded-md font-bold mt-2 inline-block">Póliza Perdida</span>
            </div>
          </template>
        </draggable>
      </div>

    </div>

    <!-- En este se encuetra lo que vamos a ver cuando vamos a agregar una nota manual, con la información del cliente, el espacio para la nota y los botones para guardar y cerrar -->
    <div v-if="modalNota.abierto" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4 backdrop-blur-xs animate-fade-in">
      <div class="bg-white rounded-2xl p-5 shadow-2xl max-w-md w-full border border-gray-100 space-y-4">
        <div class="flex justify-between items-start border-b border-gray-100 pb-2">
          <div>
            <h3 class="text-sm font-extrabold text-gray-800">Agrega la nota de seguimiento:</h3>
            <p class="text-[11px] text-gray-400">Cliente: {{ modalNota.polizaNombre }} ({{ modalNota.polizaPlaca }})</p>
          </div>
          <button @click="cerrarModalNota" class="text-gray-400 hover:text-gray-600 font-bold text-lg cursor-pointer">&times;</button>
        </div>
        
        <div class="space-y-1">
          <label class="text-[11px] font-bold text-gray-500 uppercase tracking-wider">Nota de la gestión:</label>
          <textarea 
            v-model="modalNota.texto" 
            placeholder="Escribe aquí los detalles del contacto..." 
            rows="3" 
            maxlength="180"
            class="w-full text-xs p-2.5 border border-gray-200 rounded-xl focus:ring-2 focus:ring-amber-400 focus:outline-none resize-none bg-gray-50"
          ></textarea>
          <div class="text-right text-[10px] text-gray-400 font-mono">
            {{ modalNota.texto.length }} / 180 caracteres
          </div>
        </div>

        <div class="flex justify-end space-x-2 pt-2 text-xs">
          <button @click="cerrarModalNota" class="px-3 py-1.5 bg-gray-100 text-gray-600 rounded-lg hover:bg-gray-200 transition-colors cursor-pointer">
            Cancelar
          </button>
          <button @click.stop="guardarNotaManual" :disabled="!modalNota.texto.trim()" class="px-4 py-1.5 bg-amber-500 text-white rounded-lg font-bold cursor-pointer disabled:opacity-40 disabled:cursor-not-allowd hover:gb-amber-600 transition-colors">
            Guardar Nota
          </button>
        </div>
      </div>
    </div>

  </div>
</template>


<style>

/* Aquí se importa tailwindcss para poderlo usar en el diseño */
@import "tailwindcss";

/* Aquí la animación para cuando se abre una ventana */
.animate-fade-in {
  animation: fadeIn 0.2s ease-out;
}

/* Aquí el control de la animación de opacidad */
@keyframes fadeIn {
  from { opacity: 0; transform: scale(0.95); }
  to { opacity: 1; transform: scale(1); }
}
</style>