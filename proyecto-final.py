from collections import deque # Importa deque para la implementación eficiente de la Cola (Semana 3)
import uuid # Importa uuid para generar identificadores únicos (útil para la Tabla Hash - Semana 7)
import sys # Importa sys para la función de salida limpia del programa

# ====================================================================
# ESTRUCTURAS BASE Y AUXILIARES (SEMANAS 2 Y 3)
# ====================================================================

class Libro:
    """
    Clase Libro: Representa el nodo fundamental que será almacenado.
    Contiene los punteros necesarios para las estructuras dinámicas (Semana 2).
    """
    def __init__(self, titulo, autor, isbn, id_unico=None):
        # Datos del libro
        self.titulo = titulo
        self.autor = autor
        self.isbn = isbn # Clave numérica para el BST y Búsqueda Binaria (Semana 5/7)
        # ID único: clave hash para acceso O(1) (Semana 7)
        self.id_unico = id_unico if id_unico else str(uuid.uuid4())[:8]
        
        # Punteros para estructuras dinámicas
        self.siguiente = None  # Puntero de la Lista Enlazada (Semana 2/4)
        self.izquierda = None  # Puntero izquierdo para el BST (Semana 5)
        self.derecha = None    # Puntero derecho para el BST (Semana 5)
        
        # Estado del libro para la gestión de préstamos
        self.disponible = True
        self.prestado_a = None

    def __str__(self):
        """Retorna una representación amigable del objeto."""
        estado = "Disponible" if self.disponible else f"Prestado a {self.prestado_a}"
        return f"Título: '{self.titulo}' | Autor: {self.autor} | ISBN: {self.isbn} | Estado: {estado}"

    def __repr__(self):
        """Retorna una representación de objeto, útil para depuración."""
        return f"Libro(ISBN={self.isbn})"

# --- PILA DE ACCIONES (LIFO) ---
class PilaAcciones:
    """Implementa la estructura LIFO (Last-In, First-Out) para auditoría y Deshacer (Semana 3)."""
    def __init__(self):
        self._acciones = [] # Utiliza una lista estándar de Python como array dinámico

    def apilar(self, accion: str):
        """Añade una acción al final de la lista, simulando el 'tope' de la pila."""
        self._acciones.append(accion)

    def desapilar(self):
        """Remueve y retorna el último elemento añadido (el tope)."""
        if self._acciones:
            return self._acciones.pop() # El método pop() de la lista es O(1)
        return None

# --- COLA DE ESPERA (FIFO) ---
class ColaEspera:
    """Implementa la estructura FIFO (First-In, First-Out) para la lista de espera (Semana 3)."""
    def __init__(self):
        # Utiliza deque (double-ended queue) para operaciones de encolar/desencolar O(1)
        self._solicitudes = deque()

    def encolar(self, usuario: str, titulo_libro: str):
        """Agrega un par (usuario, libro) al final de la cola (right side)."""
        self._solicitudes.append((usuario, titulo_libro))

    def desencolar(self):
        """Remueve y retorna el elemento del inicio de la cola (left side)."""
        if self._solicitudes:
            return self._solicitudes.popleft() # Método específico de deque para FIFO
        return None

# ====================================================================
# GESTIÓN DEL SISTEMA Y ESTRUCTURAS AVANZADAS (SEMANAS 4, 5, 6, 7)
# ====================================================================

class BibliotecaSistema:
    """
    Clase principal que inicializa, contiene y gestiona la interacción
    entre todas las estructuras de datos y algoritmos.
    """
    def __init__(self):
        # Inicialización de estructuras auxiliares (Semana 3)
        self.pila_acciones = PilaAcciones()
        self.cola_espera = ColaEspera()
        
        # Puntos de partida para las estructuras principales (Semanas 2, 5)
        self.cabeza_lineal = None  # Cabeza de la Lista Enlazada
        self.raiz_arbol = None     # Raíz del Árbol Binario de Búsqueda (BST)
        self.tabla_hash = {}       # Diccionario de Python como Tabla Hash (Semana 7)
        
        self.inicializar_datos()

    def inicializar_datos(self):
        """Define y precarga los datos iniciales para la demostración."""
        libros = [
            Libro("Cien años de soledad", "Gabriel García Márquez", "300"),
            Libro("El Principito", "Antoine de Saint-Exupéry", "100"),
            Libro("1984", "George Orwell", "400"),
            Libro("Don Quijote", "Miguel de Cervantes", "200")
        ]
        
        for libro in libros:
            self._insertar_sincronizado(libro) # Llama a la función de inserción integrada
        self.pila_acciones.apilar("Sistema: Precarga inicial de 4 libros")

    # --- INSERCIÓN SINCRONIZADA (Semana 5/7) ---
    def _insertar_sincronizado(self, nuevo_libro: Libro):
        """
        Inserta un nuevo libro en las tres estructuras de almacenamiento (Lineal, BST, Hash).
        Esto asegura que todas las búsquedas sean posibles.
        """
        
        # 1. Lista Enlazada (Inserción al inicio, O(1))
        # Se crea una copia para el nodo lineal
        nodo_lineal = Libro(nuevo_libro.titulo, nuevo_libro.autor, nuevo_libro.isbn, nuevo_libro.id_unico)
        nodo_lineal.siguiente = self.cabeza_lineal
        self.cabeza_lineal = nodo_lineal
        
        # 2. BST (Inserción recursiva por ISBN, O(log n))
        self.raiz_arbol = self._insertar_bst_recursivo(self.raiz_arbol, nuevo_libro)
        
        # 3. Tabla Hash (Inserción por ID Único, O(1))
        # Se inserta el nodo que está en el árbol para mantener un puntero al BST.
        self.tabla_hash[nuevo_libro.id_unico] = self._buscar_binario_recursivo(self.raiz_arbol, int(nuevo_libro.isbn))
        

    def _insertar_bst_recursivo(self, nodo_actual: Libro, nuevo_libro: Libro):
        """
        Algoritmo de inserción recursiva del BST. 
        Mantiene la regla: Menor a la izquierda, Mayor a la derecha (Semana 5).
        """
        if nodo_actual is None:
            # Caso Base: Se encontró la posición vacía para insertar
            return Libro(nuevo_libro.titulo, nuevo_libro.autor, nuevo_libro.isbn, nuevo_libro.id_unico)
        
        isbn_nuevo = int(nuevo_libro.isbn)
        isbn_actual = int(nodo_actual.isbn)

        if isbn_nuevo < isbn_actual:
            # Paso Recursivo: Si es menor, continúa la búsqueda a la izquierda
            nodo_actual.izquierda = self._insertar_bst_recursivo(nodo_actual.izquierda, nuevo_libro)
        elif isbn_nuevo > isbn_actual:
            # Paso Recursivo: Si es mayor, continúa la búsqueda a la derecha
            nodo_actual.derecha = self._insertar_bst_recursivo(nodo_actual.derecha, nuevo_libro)
        
        return nodo_actual
    
    # --- BÚSQUEDAS (Semana 7) ---
    def buscar_secuencial(self, titulo_buscado: str):
        """Búsqueda Secuencial O(n): Recorre la Lista Enlazada de inicio a fin."""
        nodo_actual = self.cabeza_lineal
        while nodo_actual:
            if nodo_actual.titulo.lower() == titulo_buscado.lower():
                return nodo_actual # Retorna el primer libro que coincida
            nodo_actual = nodo_actual.siguiente # Avanza al siguiente nodo
        return None # No encontrado

    def buscar_binaria(self, isbn: str):
        """Búsqueda Binaria O(log n): Inicia la búsqueda BST por ISBN."""
        try:
            isbn_int = int(isbn)
        except ValueError:
            return None
        # Llama a la función recursiva desde la raíz
        return self._buscar_binario_recursivo(self.raiz_arbol, isbn_int)

    def _buscar_binario_recursivo(self, nodo_actual: Libro, isbn_buscado_int: int):
        """Lógica recursiva para la Búsqueda Binaria."""
        if nodo_actual is None:
            return None # Caso Base: No se encontró
        
        isbn_actual = int(nodo_actual.isbn)
        
        if isbn_buscado_int == isbn_actual:
            return nodo_actual # Caso Base: Encontrado
        elif isbn_buscado_int < isbn_actual:
            # Recorre a la izquierda
            return self._buscar_binario_recursivo(nodo_actual.izquierda, isbn_buscado_int)
        else:
            # Recorre a la derecha
            return self._buscar_binario_recursivo(nodo_actual.derecha, isbn_buscado_int)

    def buscar_hash(self, id_unico: str):
        """Búsqueda Hash O(1): Acceso directo a través del diccionario."""
        return self.tabla_hash.get(id_unico) # Utiliza el método get para evitar errores si la clave no existe

    # --- ORDENAMIENTO (Semana 6) ---
    def obtener_catalogo_ordenado(self):
        """Retorna una lista de libros ordenados por ISBN mediante Recorrido Inorden."""
        # Convierte el generador recursivo en una lista
        return list(self._recorrido_inorden(self.raiz_arbol))

    def _recorrido_inorden(self, nodo: Libro):
        """
        Algoritmo de Recorrido Inorden: 
        Procesa los nodos en orden ascendente (Izquierda -> Nodo -> Derecha).
        """
        if nodo:
            # 1. Izquierda: Va al valor más pequeño del subárbol
            yield from self._recorrido_inorden(nodo.izquierda)
            # 2. Nodo: Procesa el valor actual (aquí se obtiene el orden)
            yield nodo
            # 3. Derecha: Va al siguiente valor más grande
            yield from self._recorrido_inorden(nodo.derecha)

    # --- GESTIÓN DE ESTADOS ---
    def _sincronizar_estado(self, libro_base: Libro):
        """
        Actualiza el estado (disponible/prestado) de un libro a través 
        de sus copias en la Lista Enlazada y la Tabla Hash, usando el BST como fuente.
        """
        
        # 1. Buscar copias del libro en las otras estructuras
        libro_bst = self.buscar_binaria(libro_base.isbn)
        libro_lineal = self.buscar_secuencial(libro_base.titulo)
        libro_hash = self.buscar_hash(libro_base.id_unico)
        
        # 2. Actualizar el estado en cada copia
        for copia in [libro_bst, libro_lineal, libro_hash]:
            # Solo actualiza si la copia existe y es la misma instancia lógica
            if copia and copia.id_unico == libro_base.id_unico:
                copia.disponible = libro_base.disponible
                copia.prestado_a = libro_base.prestado_a

    # --- MÉTODOS INTERACTIVOS (Interfaz) ---
    def agregar_libro(self):
        """Permite al usuario ingresar y sincronizar un nuevo libro."""
        print("\n--- REGISTRO DE NUEVO LIBRO ---")
        titulo = input("  Título: ")
        autor = input("  Autor: ")
        while True:
            isbn = input("  ISBN (solo números, clave del BST): ")
            if isbn.isdigit():
                break
            print("  [ERROR] El ISBN debe ser un valor numérico.")
            
        nuevo_libro = Libro(titulo, autor, isbn)
        self._insertar_sincronizado(nuevo_libro)
        
        self.pila_acciones.apilar(f"Sistema: Agregado '{titulo}' (ISBN: {isbn})")
        print(f"\n  ✅ Libro '{titulo}' agregado y sincronizado en 3 estructuras.")

    def gestionar_prestamo(self):
        """Maneja el flujo de préstamo de un libro y la gestión de la cola."""
        print("\n--- REGISTRAR PRÉSTAMO ---")
        isbn = input("  Ingrese el ISBN del libro: ")
        libro_base = self.buscar_binaria(isbn) 

        if libro_base is None:
            print("  ❌ Libro no encontrado con ese ISBN.")
            return

        if libro_base.disponible:
            usuario = input("  Nombre del usuario: ")
            libro_base.disponible = False
            libro_base.prestado_a = usuario
            
            self._sincronizar_estado(libro_base)
            self.pila_acciones.apilar(f"Préstamo: '{libro_base.titulo}' a {usuario}")
            print(f"\n  ✅ Préstamo registrado: '{libro_base.titulo}' prestado a {usuario}.")
        else:
            print(f"  ❗ Libro prestado a {libro_base.prestado_a}.")
            respuesta = input("  ¿Agregar usuario a la lista de espera? (s/n): ").lower()
            if respuesta == 's':
                usuario = input("  Nombre del usuario para la cola: ")
                self.cola_espera.encolar(usuario, libro_base.titulo)
                print(f"  [Aviso] '{usuario}' agregado a la cola por '{libro_base.titulo}'.")

    def gestionar_devolucion(self):
        """Maneja el flujo de devolución y notifica a la cola de espera."""
        print("\n--- REGISTRAR DEVOLUCIÓN ---")
        isbn = input("  Ingrese el ISBN del libro: ")

        libro_base = self.buscar_binaria(isbn)
        if libro_base is None:
            print("   Libro no encontrado con ese ISBN.")
            return

        if not libro_base.disponible:
            usuario = libro_base.prestado_a
            libro_base.disponible = True
            libro_base.prestado_a = None
            
            self._sincronizar_estado(libro_base)
            self.pila_acciones.apilar(f"Devolución: '{libro_base.titulo}' por {usuario}")
            print(f"\n  Devolución registrada. Libro disponible.")
            
            # Revisa la cola de espera (Semana 3)
            if len(self.cola_espera._solicitudes) > 0 and self.cola_espera._solicitudes[0][1] == libro_base.titulo:
                proximo_usuario, _ = self.cola_espera._solicitudes[0]
                print(f"  ¡Libro solicitado! Próximo en la cola: {proximo_usuario}.")
        else:
            print("   El libro ya estaba marcado como disponible.")

    def buscar_libro_interactivo(self):
        """Maneja la interfaz para las tres opciones de búsqueda (Semana 7)."""
        print("\n--- BUSCADOR INTELIGENTE (Semana 7) ---")
        print("  1. Por Título (Secuencial O(n))")
        print("  2. Por ISBN (Binaria O(log n))")
        print("  3. Por ID Único (Hash O(1))")
        opcion = input("  Seleccione tipo de búsqueda (1/2/3): ")
        
        libro = None
        if opcion == '1':
            titulo = input("  Ingrese Título: ")
            libro = self.buscar_secuencial(titulo)
        elif opcion == '2':
            isbn = input("  Ingrese ISBN: ")
            libro = self.buscar_binaria(isbn)
        elif opcion == '3':
            id_buscado = input("  Ingrese ID Único: ")
            libro = self.buscar_hash(id_buscado)
        
        if libro:
            print(f"\n  — ENCONTRADO —\n  {libro}")
            if opcion == '3':
                print(f"  [INFO] ISBN asociado: {libro.isbn}")
        else:
            print(" Libro no encontrado o clave incorrecta.")

# ====================================================================
# MENÚ Y EJECUCIÓN
# ====================================================================

def mostrar_menu_principal():
    """Muestra el menú principal con formato visual y retorna la opción elegida."""
    print("\n" + "═" * 60) # Línea decorativa superior
    print("📚 BIBLIOTECA EL SABER INFINITO 📚".center(60)) # Título centrado
    print("═" * 60) # Línea decorativa
    print(" [ A ] 📖 Gestión de Libros y Catálogo")
    print(" [ B ] 🔍 Búsquedas Avanzadas (Semana 7)")
    print(" [ C ] 🔄 Préstamos y Servicios (Semana 3)")
    print(" [ D ] 📊 Reportes y Auditoría (Semana 6)")
    print(" [ Z ] 🚪 Salir")
    print("-" * 60) # Separador
    return input("  Seleccione una opción: ").upper() # Solicita la entrada y la convierte a mayúsculas

def ejecutar_sistema():
    """
    Función principal que inicializa el sistema y contiene el bucle principal (loop) de la aplicación.
    """
    sistema = BibliotecaSistema() # Inicializa la clase que contiene todas las estructuras de datos

    while True: # Bucle infinito que mantiene el menú activo
        opcion_menu = mostrar_menu_principal() # Muestra el menú y captura la elección del usuario
        
        # Simula una limpieza de pantalla para mejorar la visualización al pasar de menú
        print("\n" * 3) 

        if opcion_menu == 'A':
            # Opción A: Gestión de Libros (Agregar)
            sistema.agregar_libro()
        
        elif opcion_menu == 'B':
            # Opción B: Búsquedas Avanzadas (Secuencial, Binaria, Hash)
            sistema.buscar_libro_interactivo()
            
        elif opcion_menu == 'C':
            # Opción C: Préstamos y Servicios (Uso de Pila y Cola)
            print("--- SERVICIOS DE PRÉSTAMO Y COLA ---")
            print("  1. Registrar Préstamo")
            print("  2. Registrar Devolución")
            print("  3. Atender Próximo en Cola de Espera (FIFO)")
            sub_opcion = input("  Seleccione (1/2/3): ") # Captura la sub-opción
            
            if sub_opcion == '1':
                sistema.gestionar_prestamo() # Llama al método de préstamo
            elif sub_opcion == '2':
                sistema.gestionar_devolucion() # Llama al método de devolución
            elif sub_opcion == '3':
                # Desencola el siguiente usuario (Semana 3)
                solicitud = sistema.cola_espera.desencolar()
                if solicitud:
                    print(f"  [Atendido] Proceda a contactar a {solicitud[0]} por el libro '{solicitud[1]}'.")
                else:
                    print("  [Aviso] La cola de espera está vacía.")
            
        elif opcion_menu == 'D':
            # Opción D: Reportes y Auditoría (Uso de BST y Pila)
            print("--- REPORTES Y AUDITORÍA ---")
            print("  1. Mostrar Catálogo Ordenado por ISBN (Inorden - Semana 6)")
            print("  2. Deshacer Última Acción (Pila - Semana 3)")
            sub_opcion = input("  Seleccione (1/2): ")
            
            if sub_opcion == '1':
                # Obtiene la lista ordenada del BST (Recorrido Inorden)
                libros_ordenados = sistema.obtener_catalogo_ordenado()
                print("\n" + "—" * 60)
                print("CATÁLOGO ORDENADO POR ISBN")
                print("—" * 60)
                if libros_ordenados:
                    # Imprime la lista de libros ordenada
                    for i, libro in enumerate(libros_ordenados):
                        print(f"  {i+1:02d}. [ISBN: {libro.isbn}] {libro.titulo} ({libro.autor})")
                else:
                    print("  El catálogo está vacío.")
            
            elif sub_opcion == '2':
                # Desapila la última acción registrada
                accion_deshecha = sistema.pila_acciones.desapilar()
                if accion_deshecha:
                    print(f"  [ÉXITO] Acción deshecha: {accion_deshecha}")
                else:
                    print("  [AVISO] No hay más acciones para deshacer.")
            
        elif opcion_menu == 'Z':
            # Opción Z: Salir del programa
            print("\n¡Gracias por usar El Saber Infinito! Cerrando el sistema.")
            sys.exit() # Termina la ejecución del programa
            
        else:
            # Opción no reconocida
            print("\n Opción no válida. Por favor, intente de nuevo.")


# --- PUNTO DE ENTRADA ---
if __name__ == "__main__":
    # La condición estándar de Python para ejecutar el código solo si el script se corre directamente.
    ejecutar_sistema() # Llama a la función principal para iniciar la aplicación