"""
    EC5801: SISTEMAS EMBEBIDOS I
    UNIVERSIDAD SIMON BOLIVAR
    ABRIL-JULIO 2026
    ALVARO QUINTANA - 2010519
    
    TAREA N3
"""

import logging
import threading
import time
from typing import Callable, Any, Dict, Optional

### PARTE 1: CONFIGURACIÓN Y DEMOSTRACIÓN DE LOGGING ###

# Configuramos el logging básico para que muestre todos los niveles desde DEBUG.
# Incluimos el nombre del hilo entre paréntesis.
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] (%(threadName)s) %(message)s"
)

def demostrar_logging():
    """Demuestra el uso de los distintos niveles de severidad."""
    logging.info("=== DEMOSTRACIÓN DE NIVELES DE LOGGING ===")
    logging.debug("Mensaje DEBUG: Datos hiperdetallados para diagnóstico técnico.")
    logging.info("Mensaje INFO: Confirmación de que los procesos fluyen de forma normal.")
    logging.warning("Mensaje WARNING: Alerta de un comportamiento inesperado pero no crítico.")
    logging.error("Mensaje ERROR: Fallo grave, una operación específica no pudo ejecutarse.")
    logging.info("==========================================\n")



### PARTES 2 y 3: GESTOR DE HILOS AVANZADO Y SINCRONIZACIÓN CON EVENTOS ###

class GestorHilos:
    def __init__(self, backlog: int):
        """
        Inicializa el gestor con un límite de concurrencia máxima (Backlog).
        """
        self.backlog = backlog
        # Un Semáforo es el mecanismo ideal de threading para bloquear el flujo 
        # automáticamente cuando se alcanza el límite del Backlog.
        self.semaphore = threading.Semaphore(backlog)
        # Estructura interna de datos (diccionario) solicitada
        self.threads: Dict[str, Dict[str, Any]] = {}
        logging.info(f"GestorHilos creado. Límite de concurrencia (Backlog) = {backlog}")

    def Thread_Allocate(self, name: str, target: Callable, *args, **kwargs):
        """
        Registra un hilo en la estructura de datos interna asignándole un nombre
        y su correspondiente función ejecutable con argumentos variádicos.
        """
        if name in self.threads:
            logging.warning(f"El hilo '{name}' ya existía y será sobrescrito.")
        
        self.threads[name] = {
            "target": target,
            "args": args,
            "kwargs": kwargs,
            "callback_start": None,
            "callback_end": None,
            "event_stop": threading.Event(),  # Requisito de la Parte 3
            "thread_object": None              # Guardará la instancia física del hilo
        }
        logging.info(f"Hilo '{name}' registrado exitosamente en el diccionario interno.")

    def Thread_Callback_Register(self, name: str, callback_start: Optional[Callable] = None, callback_end: Optional[Callable] = None):
        """
        Asocia funciones de callback de inicio y finalización a hilos registrados
        que todavía no estén en ejecución.
        """
        if name not in self.threads:
            logging.error(f"Error al registrar callbacks: El hilo '{name}' no existe.")
            return

        thread_info = self.threads[name]
        
        # Validación de seguridad: no modificar si ya está corriendo
        if thread_info["thread_object"] and thread_info["thread_object"].is_alive():
            logging.error(f"Error: No se pueden registrar callbacks. El hilo '{name}' ya está corriendo.")
            return

        if callback_start:
            thread_info["callback_start"] = callback_start
        if callback_end:
            thread_info["callback_end"] = callback_end
            
        logging.info(f"Callbacks (Start/End) asociados correctamente al hilo '{name}'.")

    def _thread_wrapper(self, name: str):
        """
        Método interno encapsulado que maneja el ciclo de vida real del hilo,
        respetando el Backlog e invocando los Callbacks ordenadamente.
        """
        thread_info = self.threads[name]
        
        # Gestión del Backlog: Si el semáforo está en 0, este hilo se pausa aquí
        # esperando que otro libere un espacio.
        logging.debug(f"[{name}] Esperando ranura disponible en el backlog...")
        self.semaphore.acquire()
        logging.debug(f"[{name}] Ranura adquirida. Entrando a ejecución activa.")

        try:
            # Ejecutar Callback_Start si existe
            if thread_info["callback_start"]:
                logging.debug(f"[{name}] Invocando Callback_Start...")
                thread_info["callback_start"]()

            # Inyectar el evento de terminación dentro de los kwargs dinámicamente
            # para que la función principal pueda monitorear cuándo detenerse.
            kwargs = thread_info["kwargs"].copy()
            kwargs["stop_event"] = thread_info["event_stop"]
            
            logging.info(f"[{name}] Comenzando la ejecución de la función principal.")
            thread_info["target"](*thread_info["args"], **kwargs)

            # Ejecutar Callback_End si existe
            if thread_info["callback_end"]:
                logging.debug(f"[{name}] Invocando Callback_End...")
                thread_info["callback_end"]()

        except Exception as e:
            logging.error(f"Excepción en la ejecución interna del hilo '{name}': {e}")
        finally:
            # Siempre liberamos el espacio del Backlog, pase lo que pase
            self.semaphore.release()
            logging.debug(f"[{name}] Ranura liberada del backlog.")

    def Thread_Start(self, name: str):
        """
        Crea la entidad física del hilo y arranca su ejecución controlada por el backlog.
        """
        if name not in self.threads:
            logging.error(f"Error al iniciar: El hilo '{name}' no está registrado.")
            return
        
        thread_info = self.threads[name]
        
        if thread_info["thread_object"] and thread_info["thread_object"].is_alive():
            logging.warning(f"El hilo '{name}' ya se encuentra activo.")
            return

        # Creamos el hilo real apuntando a nuestro wrapper interno
        t = threading.Thread(target=self._thread_wrapper, args=(name,), name=name)
        thread_info["thread_object"] = t
        thread_info["event_stop"].clear() # Limpiar señal de parada previa por si se reutiliza
        
        t.start()
        logging.info(f"Hilo '{name}' enviado a ejecución (sujeto a disponibilidad del Backlog).")

    def Thread_End(self, name: str):
        """
        Señala la detención de un hilo usando su Event interno y realiza la
        finalización síncrona mediante un join().
        """
        if name not in self.threads:
            logging.error(f"Error al finalizar: El hilo '{name}' no existe.")
            return

        thread_info = self.threads[name]
        t_obj = thread_info["thread_object"]

        if t_obj and t_obj.is_alive():
            logging.warning(f"Enviando señal de parada controlada (Event) al hilo '{name}'...")
            thread_info["event_stop"].set() # Cambia el estado del evento a True
            
            # Finalización Síncrona requerida por la Parte 3
            logging.info(f"Esperando de forma síncrona (join) por la muerte de '{name}'...")
            t_obj.join()
            logging.info(f"Hilo '{name}' ha terminado de forma limpia y sincronizada.")
        else:
            logging.warning(f"El hilo '{name}' no se encuentra activo actualmente.")



### ENTORNO DE PRUEBA ###
# Definimos funciones de ejemplo

def mi_funcion_trabajadora(ID: int, stop_event: threading.Event):
    """Función de ejemplo que simula procesamiento continuo hasta recibir el evento."""
    logging.info(f"Trabajador #{ID} inició su bucle de tareas.")
    while not stop_event.is_set():
        logging.info(f"Trabajador #{ID} procesando datos en segundo plano...")
        time.sleep(0.8)
    logging.info(f"Trabajador #{ID} limpiando recursos internos antes de salir.")

def mi_callback_inicio():
    logging.info(">>> [CALLBACK] ¡El hilo ha sido despachado y va a empezar!")

def mi_callback_fin():
    logging.info("<<< [CALLBACK] ¡El hilo ha terminado su ejecución con éxito!")


if __name__ == "__main__":
    # Ejecución Parte 1
    demostrar_logging()
    
    # Ejecución Parte 2 y 3
    # Inicializamos con Backlog = 2 (Solo 2 hilos se ejecutarán simultáneamente)
    gestor = GestorHilos(backlog=2)
    
    # Registramos 3 hilos (El tercero tendrá que esperar en el backlog)
    gestor.Thread_Allocate("Hilo_Alfa", mi_funcion_trabajadora, 101)
    gestor.Thread_Allocate("Hilo_Beta", mi_funcion_trabajadora, 102)
    gestor.Thread_Allocate("Hilo_Gamma", mi_funcion_trabajadora, 103)
    
    # Registramos Callbacks al Hilo Alfa
    gestor.Thread_Callback_Register("Hilo_Alfa", callback_start=mi_callback_inicio, callback_end=mi_callback_fin)
    
    # Iniciamos los 3 hilos
    gestor.Thread_Start("Hilo_Alfa")
    gestor.Thread_Start("Hilo_Beta")
    gestor.Thread_Start("Hilo_Gamma")  # Notarás en los logs que este esperará pacientemente
    
    # Dejamos que los dos primeros trabajen un momento
    time.sleep(2.5)
    
    # Detenemos Alfa de forma controlada y síncrona
    # Al morir Alfa, se liberará una ranura del Backlog y 'Hilo_Gamma' comenzará automáticamente
    gestor.Thread_End("Hilo_Alfa")
    
    # Dejamos que Beta y Gamma trabajen un momento juntos
    time.sleep(2)
    
    # Detenemos los hilos restantes limpiamente
    gestor.Thread_End("Hilo_Beta")
    gestor.Thread_End("Hilo_Gamma")
    
    logging.info("Programa principal finalizado con éxito.")