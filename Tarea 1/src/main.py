"""
    EC5801: SISTEMAS EMBEBIDOS I
    UNIVERSIDAD SIMON BOLIVAR
    ABRIL-JULIO 2026
    ALVARO QUINTANA - 2010519
    
    TAREA N1: CLASES, HERENCIA, POLIFORMISMO
    ULTIMA ACTUALIZACION: 16/05/26
"""

# Utilice esta libreria (integrada en Python) para simular los delay 
import time

# Utilice esta libreria (integrada en Python) para generar el los elementos random de la data
import random


### DEFINICIONES PARA LA PARTE 1: CLASES ###
class Matrix:
    # Inicializo la matriz, los parametros son N(filas), M(columnas), *elements(elementos,
    # argumento arbitrario)
    def __init__(self, N:int, M:int, *elements:tuple):
        self.N = N
        self.M = M
        # Casteo los elementos (tupla) a una lista para iterar mas sencillo (en cuanto a sintaxis)
        self.elements = list(elements)
        
        
    # Defino la suma para la clase    
    def __add__(self, other:object):
        # Condicion para asegurar que las matrices tengan el mismo tamaño
        if self.N != other.N or self.M != other.M:
            raise ValueError("Las matrices deben ser de igual tamaño para sumarse")
        
        # Creo una matriz (utilizando la clase) que almacene los elementos de la suma
        matrixsum = Matrix(self.N,self.M,*self.elements)
        
        # Suma de los elementos
        # Itero sobre los elementos de la matriz ya que estan almacenados unidimensionalmente
        for i in range(self.N*self.M):
           matrixsum.elements[i] = self.elements[i] + other.elements[i]
           
        # El metodo retorna la matriz suma 
        return matrixsum
    
    
    # Defino la resta para la clase, analoga a la suma    
    def __sub__(self, other:object):
        # Condicion para asegurar que las matrices tengan el mismo tamaño
        if self.N != other.N or self.M != other.M:
            raise ValueError("Las matrices deben ser de igual tamaño para restarse")
        
        matrixsub = Matrix(self.N,self.M,*self.elements)
        
        for i in range(self.N*self.M):
           matrixsub.elements[i] = self.elements[i] - other.elements[i]
           
        return matrixsub	
    
    
    # Defino la multiplicacion para la clase
    def __mul__(self, other:object):
        
        if self.M != other.N:
            raise ValueError("El número de columnas de la primera matriz debe ser igual al número de filas de la segunda")

        # La nueva matriz tendra dimensiones (self.N x other.M)     
        # Creo una lista de ceros para almacenar los elementos de la matriz resultado
        elementsmul = [0] * (self.N * other.M) 
        
        # Multiplicacion de los elementos
        # Para las siguientes lineas, con A me refiero a la primera matriz y B a la segunda
        for i in range(self.N):           # Itero sobre las filas de A
            for j in range(other.M):      # Itero sobre las columnas de B
                
                # Defino la variable que almacena el valor de los elementos de la matriz resultado
                product_sum:int = 0
                for k in range(self.M):   # Este representa mi apuntador
                    
                    # Este indice representa la posicion del elemento requerido en la primera matriz
                    index_A = i * self.M + k
                    
                    # Este indice representa la posicion del elemento requerido en la segunda matriz
                    index_B = k * other.M + j
                    
                    # Suma acumulativa que representa el producto escalar
                    product_sum += self.elements[index_A] * other.elements[index_B]
                
                # Guardo el resultado en la lista creada
                elementsmul[i * other.M + j] = product_sum
  
        # Creo una matriz resultado con el tamano adecuado y le paso los elementos de la lista
        matrixmul = Matrix(self.N, other.M, *self.elements)
        matrixmul.elements = elementsmul
        
        # El metodo retorna la matriz multiplicacion
        return matrixmul
    
    
    # Inavilito la division para la clase
    def __truediv__(self, other):
        return print("La división de matrices no está definida")
    
    
    # Metodo para imprimir las matrices
    def print_matrix(self):
        
        # Bucle para imprimir la matriz en formato
        for i in range(self.N):
            # row es una lista que tiene las filas de la matriz 
            row = self.elements[i*self.M:(i+1)*self.M]
    	    # print(*variable) is for unpacking
            print(*row)
        
        # Espacio
        print()



        	
### DEFINICIONES PARA LA PARTE 2: HERENCIA ###     

# Defino la clase padre para describir un punto de 3 coordenadas
class Point:
    
    # Inicializacion. Los parametros son privados
    def __init__(self, __x:float, __y:float, __z:float):
        self.__x = __x
        self.__y = __y
        self.__z = __z
    
    # Metodos para acceder a los parametros desde la clase hijo
    def get__x(self): 
        return self.__x
    
    def get__y(self): 
        return self.__y
    
    def get__z(self): 
        return self.__z
    
    # Defino la suma de un escalar a los elementos del punto
    def sum_scalar(self, n_x:float, n_y:float, n_z:float):  

        # Lista para almacenar los resultados de las sumas
        sum_scalar_vec = [0] * (3)
    
        sum_scalar_vec[0] = n_x + self.__x
        sum_scalar_vec[1] = n_y + self.__y
        sum_scalar_vec[2] = n_z + self.__z
        
        # Imprimo para visualizacion y retorno
        print(sum_scalar_vec)
        return sum_scalar_vec
    
    # Defino la multiplicacion de un escalar a los elementos del punto
    def mul_scalar(self, n_x:float, n_y:float, n_z:float):

        # Lista para almacenar los resultados de las sumas
        mul_scalar_vec = [0] * (3)
    
        mul_scalar_vec[0] = n_x * self.__x
        mul_scalar_vec[1] = n_y * self.__y
        mul_scalar_vec[2] = n_z * self.__z
        
        # Imprimo para visualizacion y retorno
        print(mul_scalar_vec)
        return mul_scalar_vec
    
# Defino la clase hijo 
class Vector(Point):
    
    # Metodo que calcula e imprime la magnitud del vector
    def magnitude(self):
        return print((self.get__x() ** 2 + self.get__y() ** 2 + self.get__z() ** 2) ** (1/2))



### DEFINICIONES PARA LA PARTE 3: POLIFORMISMO ###  
class SRAM:
    
    # Inicializo. n representa la longitud de la info total 
    def __init__(self, n:int):
        self.n = n
        
        # Lista que simula la memoria (random, list comprehension)
        self.info = [random.randint(1, 100) for _ in range(n)]
    
    # Metodo para lectura, solo tiene como argumento que posicion de memoria va a leer
    def Read(self, pos_read:int):
        
        # Simulacion del delay
        time.sleep(0.5)
        
        # Imprimo la posicion que se desea leer
        return print(self.info[pos_read])
    
    # Metodo para escritura, tiene como argumento a que posicion va a escribir y que escribir 
    def Write(self, pos_write:int, val_write:int):
        self.info[pos_write] = val_write
        
        # Simulacion del delay
        time.sleep(0.5)
        
        # Imprimo el nuevo layout de memoria
        return print(self.info)


# Repeticion de lo anterior para las clases RAM y HARD DRIVE
class RAM:
    def __init__(self, n:int):
        self.n = n
        self.info = [random.randint(1, 100) for _ in range(n)]
    
    def Read(self, pos_read:int):
        
        # Delay mayor a SRAM
        time.sleep(3)
        return print(self.info[pos_read])
    
    def Write(self, pos_write:int, val_write:int):
        
        self.info[pos_write] = val_write
        
        # Delay mayor a SRAM
        time.sleep(3)
        return print(self.info)

class HARD_DRIVE:
    def __init__(self, n:int):
        self.n = n
        self.info = [random.randint(1, 100) for _ in range(n)] 
    
    def Read(self, pos_read:int):
        
        # Delay mayor a RAM
        time.sleep(5)
        return print(self.info[pos_read])
    
    def Write(self, pos_write:int, val_write:int):
        
        self.info[pos_write] = val_write
        
        # Delay mayor a RAM
        time.sleep(5)
        return print(self.info)
            

# Metodo para simular el bus de memoria (lectura)
# Recibe como argumento el tipo de memoria que estamos usando (clases definida), y la posicion a leer
def bus_read(memory_type:object,pos_read:int):
    
   return memory_type.Read(pos_read)

# Metodo para simular el bus de memoria (escritura)
# Recibe como argumento el tipo de memoria que estamos usando (clases definida), y la posicion donde
# se va a escribir y el valor que se escribira
def bus_write(memory_type,pos_write,val_write):
    
   return memory_type.Write(pos_write,val_write)



# Main #
if __name__ == "__main__":
    
    """   
    F = Matrix(2,2,3,4,2,1)
    H = Matrix(2,2,2,2,6,7)
    K = F * H
    F.print_matrix()
    H.print_matrix()
    K.print_matrix()
    """
    
    #### #### ####
    
    """
    X = Vector(2,3,4)
    Y = Vector(5,6,7)
    X.sum_scalar(2,0,0)
    Y.mul_scalar(-2,2,1)
    X.magnitude()
    """

    #### #### ####
    
    A = SRAM(40)
    B = RAM(40)
    C = HARD_DRIVE(40)
    A.Read(25)
    bus_write(HARD_DRIVE(50),4,1)
    C.Write(20,4)
