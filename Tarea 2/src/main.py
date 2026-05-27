"""
    EC5801: SISTEMAS EMBEBIDOS I
    UNIVERSIDAD SIMON BOLIVAR
    ABRIL-JULIO 2026
    ALVARO QUINTANA - 2010519
    
    TAREA N2: Manejo de Archivos, PyYAML, Decoradores y Schemas
    ULTIMA ACTUALIZACION: 26/05/26
"""

# Importaciones a utilizar
from pathlib import Path
import yaml
from schema_validator import schema_validator

### DEFINICIONES PARA LA PARTE 1: MANEJO DE ARCHIVOS ###
class FILE:
    
    # Inicializo los parametros de la clase
    def __init__(self, file_path:str, n:bool):
        # Path(...) permite 'traducir' la direccion del archivo
        self.file_path = file_path = Path(file_path) 
        
        # El argumento n indica si el archivo es binario o no
        self.n = n
        
    # Defino el metodo de lectura
    def read_file(self):
        
        # Verifico si existe el archivo
        if not self.file_path.exists():
            raise FileNotFoundError ("El archivo no existe.")
          
        # Verifico si el archivo es binario o no, para definir el modo de lectura    
        if self.n:
            # Binario
            mode = "rb"
        else: 
            # Texto
            mode = "r"
        
        with open(self.file_path,mode) as file: 
            # Agregue esta condicion para los archivos .yaml
            if not self.file_path.suffix == ".yaml":    
                print (file.read()) 
            return file.read()

    # Defino el metodo de escritura, el argumento 't' es para guardar el contenido a escribir.
    # Lo defini "any" porque puede ser str o dic(caso .yaml)
    def write_file(self,t:any):
    
        # Verifico si existe el archivo o la carpeta donde se quiere crear un archivo nuevo
        if not self.file_path.parent.exists():
            raise FileNotFoundError ("No se encontro el directorio")
        
        # Verifico si el archivo es binario o no, para definir el modo de escritura      
        if self.n:
            # Binario
            mode = "wb"
        else: 
            # Texto
            mode = "w"
        
        # with stament permite cerrar el archivo una vez ejecutada la accion    
        with open(self.file_path,mode) as file:
            # Agregue esta condicion para los archivos .yaml
            if self.file_path.suffix == ".yaml":
                return yaml.dump(t, file, sort_keys=False)
            else:
                return file.write(t)


### DEFINICIONES PARA LA PARTE 2: PyYAML ###
class FILE_CHILDREN(FILE):
    
    # La clase hereda los metodos de la clase padre, pero voy a trabajarla sin parametros
    # Esto para pasarle la ruta de los archivos a los metodos nuevos e ir agregando estos archivos
    # al diccionario interno
    def __init__(self):
        # Creo el diccionario interno
        self.__private_dict = dict()
    
    # Defino el metodo para copiar la data del archivo .yaml en el diccionario interno
    def copy(self, key_word:str, file_path:str):
        # Configuro los atributos de la clase padre 
        self.file_path = file_path = Path(file_path)
        # Seteo n a False porque YAML no es un archivo binario
        self.n = False 
        
        # Verifico si existe el archivo 
        if not self.file_path.parent.exists():
            raise FileNotFoundError ("No se encontro el archivo")
        
        # Sintetizo el diccionario con PyYAML, utilizando el metodo de lectura heredado
        auxiliary_dict = yaml.safe_load(self.read_file())
        
        # Guardo en el diccionario privado siguiendo el esquema dado
        self.__private_dict[key_word] = {
            "path": str(self.file_path),
            "data": auxiliary_dict
        }
        
    # Defino el metodo para buscar un nombre en el diccionario    
    def get_dict(self,fetch_dict:str):
        
        # Verifico si existe el item buscado
        if fetch_dict in self.__private_dict:
            # Devuelvo el diccionario
            return print(self.__private_dict[fetch_dict]["data"])
        else:
            # En caso de no existir el item
            raise KeyError ("El nombre indicado no corresponde a ningun diccionario")
    
    # Metodo para modificar diccionario
    def modify_dict(self, __fetch_dict:str, modified_data:dict):
        self.__fetch_dict = __fetch_dict
        
        # Verifico si existe el item
        if __fetch_dict in self.__private_dict:
            self.__private_dict[__fetch_dict]["data"] = modified_data
            # Devuelvo el diccionario modificado
            return self.__private_dict
        else:
            # En caso de que no exista el item
            raise KeyError ("El nombre indicado no corresponde a ningun diccionario")
    
    # Defino el metodo para guardar el diccionario modificado en el archivo .yaml
    def save(self):
        try:
            # Guardo la informacion en un diccionario auxiliar
            auxiliary_save_dict:dict = self.__private_dict[self.__fetch_dict]["data"]
            # Utilizo el metodo de escritura de la clase padre para escribir el diccionario modificado en el archivo .yaml
            self.write_file(auxiliary_save_dict)
            
        except AttributeError:
            # En caso de que se quiera guardar sin haber modificado el diccionario
            print("Usar modify_dict() antes de guardar.")
            

### DEFINICIONES PARA LA PARTE 3: Decoradores y Schemas ###

#Defino el esquema con la estructura indicada
schema:dict = {
    "nombre": str,
    "altura": float,
    "peso": float,
    "edad": int,
    "habilidades": list,
    "descripcion": str
}

# Decorador, tiene como argumento el esquema creado
@schema_validator(schema)
# Funcion decorada que recibe el diccionario y lo devuelve validado por el decorador
def get_yaml_data(data):
    return data
    


# Main #
if __name__ == "__main__":
    
    ## Pruebas parte 1 ##
    H = FILE("E6_14.X.production.hex", True)
    H.read_file()
    G = FILE("C:/Users/Alvaro/OneDrive/Documents/Embebidos1-gui/Tarea 2/teeees.txt", False)
    G.write_file("holaaaaaa")
    print()
        
    ## Pruebas parte 2 ##
    mi_gestor = FILE_CHILDREN()
    mi_gestor.copy("config_red", "C:/Users/Alvaro/OneDrive/Documents/Embebidos1-gui/Tarea 2/red.yaml")
    mi_gestor.copy("usuarios", "users.yaml")
    mi_gestor.copy("sensores", "hardware.yaml")
    mi_gestor.get_dict("usuarios")
    mi_gestor.modify_dict("sensores", {'tipo': 'DHT18', 'pin': 6})
    mi_gestor.save()
    print()
    

    ## Pruebas parte 3 ##
    datos_buenos = {
        "nombre": "Alvaro", "altura": 1.75, "peso": 70.5, 
        "edad": 25, "habilidades": ["Python", "C"], "descripcion": "Estudiante"
    }
    resultado_bueno = get_yaml_data(datos_buenos) 
    print(f"El decorador dejó pasar los datos: {resultado_bueno}\n")


    datos_malos = {
        "nombre": "Alvaro", "altura": 1.75, "peso": 70.5, 
        "edad": "veinticinco", # <--- str en lugar de int
        "habilidades": ["Python", "C"], "descripcion": "Estudiante"
    }
    resultado_malo = get_yaml_data(datos_malos)
    print(f"El decorador bloqueó la función: {resultado_malo}")
