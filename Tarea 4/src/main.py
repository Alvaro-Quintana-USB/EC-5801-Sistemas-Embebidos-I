"""
    EC5801: SISTEMAS EMBEBIDOS I
    UNIVERSIDAD SIMON BOLIVAR
    ABRIL-JULIO 2026
    ALVARO QUINTANA - 2010519
    
    TAREA N4
"""

import logging
import threading
import queue
import time
from typing import Callable, Any, Dict, Optional

# Configuración básica del logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] (%(threadName)s) %(message)s"
)

class Messages_Manager:
    def __init__(self):
        # Diccionarios internos solicitados
        self._queues: Dict[str, queue.Queue] = {}
        self._callbacks: Dict[str, Callable] = {}
        
        # Mutex (Lock) para proteger las operaciones de los diccionarios
        self._lock = threading.Lock()
        logging.info("Messages_Manager inicializado de forma segura.")

    def create(self, name: str, max_size: int, callback: Callable) -> None:
        """
        Crea una cola y asocia su callback, protegiendo la escritura con el Mutex.
        """
        with self._lock:  # Bloqueamos el acceso a otros hilos
            if name in self._queues:
                logging.warning(f"La cola '{name}' ya existe. No se creará de nuevo.")
                return
            
            # Generamos la instancia de Queue con su límite
            self._queues[name] = queue.Queue(maxsize=max_size)
            self._callbacks[name] = callback
            
        logging.info(f"Cola '{name}' creada (Capacidad máxima: {max_size}).")

    def delete(self, name: str) -> None:
        """
        Elimina de forma segura la cola y su callback asociado.
        """
        with self._lock: # Bloqueamos el acceso a otros hilos
            if name not in self._queues:
                logging.error(f"Error al eliminar: La cola '{name}' no existe.")
                return
            
            # Liberamos los recursos eliminándolos del diccionario
            del self._queues[name]
            del self._callbacks[name]
            
        logging.info(f"Cola '{name}' eliminada de forma segura del sistema.")

    def send(self, name: str, data: Any) -> None:
        """
        Envía datos a la cola de forma bloqueante si está llena.
        """
        # Protegemos SOLO la lectura del diccionario, no el envío en sí.
        # Si pusiéramos el lock alrededor del envío y la cola estuviera llena, 
        # el hilo se quedaría bloqueado ¡y nunca soltaría el Mutex! (Deadlock)
        with self._lock:
            target_queue = self._queues.get(name)
        
        if target_queue is None:
            logging.error(f"Error de envío: La cola '{name}' no existe.")
            return

        try:
            logging.debug(f"Intentando despachar datos a '{name}'...")
            # block=True garantiza el requisito de que sea bloqueante si está llena
            target_queue.put(data, block=True)
            logging.info(f"Datos enviados exitosamente a '{name}'.")
        except Exception as e:
            logging.error(f"Fallo inesperado al enviar a '{name}': {e}")

    def receive(self, name: str) -> Optional[Any]:
        """
        Extrae datos de la cola de forma NO bloqueante.
        """
        with self._lock:
            target_queue = self._queues.get(name)
            
        if target_queue is None:
            logging.error(f"Error de recepción: La cola '{name}' no existe.")
            return None

        try:
            # block=False garantiza la recepción no bloqueante exigida
            data = target_queue.get(block=False)
            logging.info(f"Datos extraídos correctamente de '{name}'.")
            return data
        except queue.Empty:
            # Manejo adecuado del caso donde la cola está vacía
            logging.debug(f"La cola '{name}' está vacía. No hay datos en este momento.")
            return None
        except Exception as e:
            logging.error(f"Fallo inesperado al recibir de '{name}': {e}")
            return None

    def poll(self) -> None:
        """
        Itera sobre todas las colas activas y ejecuta el callback si hay datos.
        """
        logging.debug("Iniciando escaneo de Polling...")
        
        # Tomamos una 'fotografía' rápida de las colas existentes protegiendo la lectura
        with self._lock:
            active_queues = list(self._queues.keys())

        for name in active_queues:
            # El método receive ya maneja internamente el caso de colas vacías
            data = self.receive(name)
            
            if data is not None:
                # Si conseguimos datos, buscamos su callback de forma segura
                with self._lock:
                    callback = self._callbacks.get(name)
                
                if callback:
                    try:
                        logging.info(f"Ejecutando Callback automático para '{name}'...")
                        callback(data)
                    except Exception as e:
                        logging.error(f"Error interno durante el callback de '{name}': {e}")


### Prueba ###

def mi_callback_impresora(datos):
    """Callback de ejemplo que imprime los datos en mayúsculas."""
    logging.info(f"=== PROCESANDO MENSAJE: {str(datos).upper()} ===")

if __name__ == "__main__":
    gestor = Messages_Manager()
    
    # Creación de colas
    gestor.create("cola_sensores", max_size=2, callback=mi_callback_impresora)
    
    # Envío de datos (Productor)
    # Mandamos datos desde el hilo principal (MainThread)
    gestor.send("cola_sensores", "temperatura_alta")
    gestor.send("cola_sensores", "presion_baja")
    
    # Polling automático (Consumidor)
    # Al hacer poll, el sistema notará que hay datos y llamará al callback dos veces (por cada dato)
    logging.info("--- Llamando a poll por primera vez ---")
    gestor.poll()  # Ejecuta temperatura_alta
    gestor.poll()  # Ejecuta presion_baja
    
    # Si hacemos poll y la cola está vacía, no bloquea ni falla
    logging.info("--- Llamando a poll con la cola vacía ---")
    gestor.poll() 
    
    # Eliminación Segura
    gestor.delete("cola_sensores")
    
    # Intento de envío a una cola eliminada (Debe arrojar un log de ERROR)
    gestor.send("cola_sensores", "dato_perdido")