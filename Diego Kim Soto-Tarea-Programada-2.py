#Version final, semana 3.
#Tarea 2 Taller de programacio
#Estudiante: Diego Kim Soto
#Carnet: 2025081346
#Ultima modificacion: 08/12/2024
#----#----#----#----#----#
#Importaciones necesarias.
import tkinter as tk
import pickle
from tkinter import messagebox
import random

#Base de datos (nombre del archivo donde se guarda la lista con pickle).
ARCHIVO = "datos_casino"

#Base de datos del valor de las fichas.
#Se deja como constante global para que cualquier funcion la pueda consultar
#sin tener que recibirla por parametro.
VALOR_FICHAS = {"rojo": 10, "azul": 50, "verde": 20, "blanco": 5}

#----#----#----#----#----
#Funciones para usar la base de datos.
#Cargar.
def cargar():
    """
    Retorna la base de datos del archivo.
    Si no lo encuentra, retorna lista vacia.
    """
    try:
        #Se abre en modo lectura binaria porque pickle guarda bytes.
        with open(ARCHIVO, 'rb') as archivo:
            lista_jugadores = pickle.load(archivo)
            return lista_jugadores
    except FileNotFoundError:
        #Primera ejecucion: todavia no hay archivo, se arranca con lista vacia.
        return []

#guardar.
def guardar(lista_jugadores):
    """
    Guarda la lista de jugadores en la base de datos del casino.
    """
    #Modo escritura binaria: sobreescribe el archivo completo con el estado actual.
    with open(ARCHIVO, 'wb') as archivo:
        pickle.dump(lista_jugadores, archivo)

#----#----#----#----#----
#Funciones de inicio de sesion.
#Registrar nuevo jugador.
def agregar_jugador(lista_jugadores, username, nombre, apellido):
    """
    Valida y agrega un nuevo jugador a la lista de jugadores.
    Retorna el jugador si lo registra, y None si no lo registra por algun problema.
    """
    #Se limpian los espacios sobrantes antes de validar.
    username = username.strip()
    nombre   = nombre.strip()
    apellido = apellido.strip()

    #Ningun campo puede quedar vacio.
    if not username or not nombre or not apellido:
        print("Ningun campo puede estar vacio")
        return None

    #El username debe ser unico (sin distinguir mayusculas/minusculas).
    #Cada jugador es [ (username, nombre, apellido), [fichas...], puntaje ]
    #por eso se compara jugador[0][0].
    if any(jugador[0][0].lower() == username.lower() for jugador in lista_jugadores):
        print("El nombre de usuario ya esta siendo usado por otro jugador")
        return None

    #Estructura del jugador nuevo:
    #  [0] = (username, nombre, apellido)
    #  [1] = [dinero, rojas, azules, verdes, blancas]
    #  [2] = puntaje
    nuevo_jugador = [(username, nombre, apellido), [5.0, 5, 5, 5, 5], 0]

    lista_jugadores.append(nuevo_jugador)
    guardar(lista_jugadores)
    return nuevo_jugador

#iniciar sesion de jugador.
def iniciar_sesion(lista_jugadores, username_ingresado):
    """
    Busca al jugador por nombre de usuario.
    Retorna el jugador si existe, si no retorna None.
    """
    username_ingresado = username_ingresado.strip()
    if not username_ingresado:
        return None

    #Busqueda lineal: la lista es pequena, no vale la pena indexar.
    for jugador in lista_jugadores:
        if jugador[0][0].lower() == username_ingresado.lower():
            return jugador
    return None

#----#----#----#----#----
#Funciones para el manejo de fichas.
#Compra.
def comprar_fichas(jugador, cant_rojas, cant_azules, cant_verdes, cant_blancas):
    """
    Cuando el usuario trata de comprar fichas, retorna True si funciona la compra,
    y False si no le alcanza.
    """
    #Si alguna cantidad es negativa, se rechaza (evita "regalar" dinero).
    if cant_rojas < 0 or cant_azules < 0 or cant_verdes < 0 or cant_blancas < 0:
        return False

    #Costo total usando el valor unitario de cada color.
    costo_total = (cant_rojas   * VALOR_FICHAS["rojo"])  + \
                  (cant_azules  * VALOR_FICHAS["azul"])  + \
                  (cant_verdes  * VALOR_FICHAS["verde"]) + \
                  (cant_blancas * VALOR_FICHAS["blanco"])

    #jugador[1][0] es el dinero en efectivo.
    if jugador[1][0] < costo_total:
        return False

    #Se cobra y se entregan las fichas.
    jugador[1][0] -= costo_total
    jugador[1][1] += cant_rojas
    jugador[1][2] += cant_azules
    jugador[1][3] += cant_verdes
    jugador[1][4] += cant_blancas
    return True

#Venta.
def canjear_fichas(jugador, cant_rojas, cant_azules, cant_verdes, cant_blancas):
    """
    Cuando el usuario canjea las fichas por dinero, retorna True si funciona,
    y False si no.
    """
    #Misma validacion que en la compra: nada negativo.
    if cant_rojas < 0 or cant_azules < 0 or cant_verdes < 0 or cant_blancas < 0:
        return False

    #No se puede canjear mas de lo que se tiene de cada color.
    if (jugador[1][1] < cant_rojas   or
        jugador[1][2] < cant_azules  or
        jugador[1][3] < cant_verdes  or
        jugador[1][4] < cant_blancas):
        return False

    #Se calcula cuanto dinero recibe el jugador por esas fichas.
    dinero_total = (cant_rojas   * VALOR_FICHAS["rojo"])  + \
                   (cant_azules  * VALOR_FICHAS["azul"])  + \
                   (cant_verdes  * VALOR_FICHAS["verde"]) + \
                   (cant_blancas * VALOR_FICHAS["blanco"])

    #Se descuentan las fichas entregadas.
    jugador[1][1] -= cant_rojas
    jugador[1][2] -= cant_azules
    jugador[1][3] -= cant_verdes
    jugador[1][4] -= cant_blancas

    #Y se le acredita el dinero al efectivo.
    jugador[1][0] += dinero_total
    return True

#----#----#----#----#----
#Funciones para reportes y ranking.
#Total de dinero + fichas.
def calcular_liquidez(jugador):
    """
    Ingresa el jugador, y retorna el valor total de su dinero mas las fichas.
    """
    #Se separa por color para que se lea facil de donde sale cada monto.
    dinero        = jugador[1][0]
    valor_rojas   = jugador[1][1] * VALOR_FICHAS["rojo"]
    valor_azules  = jugador[1][2] * VALOR_FICHAS["azul"]
    valor_verdes  = jugador[1][3] * VALOR_FICHAS["verde"]
    valor_blancas = jugador[1][4] * VALOR_FICHAS["blanco"]

    return dinero + valor_rojas + valor_azules + valor_verdes + valor_blancas

#Generador del html del ranking.
def generar_ranking_html(lista_jugadores, nombre_archivo="ranking.html"):
    """
    Genera un archivo HTML con el ranking de jugadores ordenado por puntaje.
    Retorna True si se genera correctamente.
    """
    #Se ordena de mayor a menor puntaje (jugador[2]).
    lista_ordenada = sorted(lista_jugadores, key=lambda jugador: jugador[2], reverse=True)

    with open(nombre_archivo, "w", encoding="utf-8") as archivo:
        #Cabecera del documento y apertura de la tabla.
        archivo.write("<!DOCTYPE html>\n<html>\n<head>\n")
        archivo.write("<meta charset='UTF-8'>\n")
        archivo.write("<title>Ranking del casino</title>\n</head>\n<body>\n")
        archivo.write("<table border='1'>\n")
        archivo.write("<tr><th>#</th><th>Usuario</th><th>Puntaje</th><th>Liquidez</th></tr>\n")

        #Una fila por jugador; se alternan colores para facilitar la lectura.
        for posicion, jugador in enumerate(lista_ordenada):
            username = jugador[0][0]
            puntaje  = jugador[2]
            liquidez = calcular_liquidez(jugador)
            color_fila = "#d6d5d5" if posicion % 2 == 0 else "#df9f9f"

            archivo.write(f"<tr style='background-color:{color_fila};'>")
            archivo.write(f"<td>{posicion + 1}</td><td>{username}</td>")
            archivo.write(f"<td>{puntaje}</td><td>${liquidez:.2f}</td>")
            archivo.write("</tr>\n")

        #Cierre de la tabla y del documento.
        archivo.write("</table>\n</body>\n</html>\n")
    return True

#----#----#----#----#----
#Interfaz grafica.
class VentanaInicial:
    #ventana inicial.
    def __init__(self, root):
        #Se carga la lista de jugadores una sola vez al iniciar el programa.
        #Todas las ventanas comparten esta misma lista en memoria.
        self.lista_jugadores = cargar()
        self.root = root
        self.root.title("Login y Registro de Jugadores")
        self.root.geometry("300x150")
        self.root.configure(bg="#f0f0f0")
        self.root.resizable(False, False)
        #Referencia a la ventana hija abierta actualmente (None si estamos en el menu).
        self.ventana_actual = None

        #Menu principal: iniciar sesion / registrarse / salir.
        tk.Button(self.root, text="Iniciar sesion", width="15",
                  height="1", command=self.ventana_inicio_sesion).pack(pady=10)
        tk.Button(self.root, text="Registrarse", width="15",
                  height="1", command=self.ventana_registro).pack(pady=10)
        tk.Button(self.root, text="Salir", width="15",
                  height="1", command=self.root.quit).pack(pady=10)

    #----#----#----#----#----
    #Opciones de ventana inicial.
    #Inicio de sesion.
    def ventana_inicio_sesion(self):
        #Se oculta la raiz mientras la ventana hija esta abierta.
        self.root.withdraw()
        ventana = tk.Toplevel(self.root)
        self.ventana_actual = ventana
        ventana.title("Inicio de sesion")
        ventana.geometry("300x250")
        ventana.configure(bg="#f0f0f0")
        ventana.resizable(False, False)

        #Si el usuario cierra con la [X] de la ventana, se vuelve al menu.
        def cerrar_ventana():
            ventana.destroy()
            self.ventana_actual = None
            self.root.deiconify()

        ventana.protocol("WM_DELETE_WINDOW", cerrar_ventana)

        #Contenido: caja de texto para el username.
        tk.Label(ventana, text="Nombre de usuario:").pack(pady=5)
        entrada_username = tk.Entry(ventana)
        entrada_username.pack(pady=5)

        #Boton "Iniciar sesion": valida y abre la ventana principal.
        def intentar_inicio_sesion():
            jugador = iniciar_sesion(self.lista_jugadores, entrada_username.get())
            if jugador is None:
                messagebox.showerror("Error", "Nombre de usuario no encontrado.")
            else:
                messagebox.showinfo(
                    "login exitoso",
                    f"Hola {jugador[0][1]} {jugador[0][2]}, Bienvenido al casino."
                )
                self.ventana_principal(jugador)

        tk.Button(ventana, text="Iniciar sesion",
                  command=intentar_inicio_sesion).pack(pady=10)

    #----#----#----#----#----
    #Registro.
    def ventana_registro(self):
        self.root.withdraw()
        ventana = tk.Toplevel(self.root)
        self.ventana_actual = ventana
        ventana.title("Registro de jugador")
        ventana.geometry("300x250")
        ventana.configure(bg="#f0f0f0")
        ventana.resizable(False, False)

        #Mismo patron que en inicio de sesion: cerrar con [X] vuelve al menu.
        def cerrar_ventana():
            ventana.destroy()
            self.ventana_actual = None
            self.root.deiconify()

        ventana.protocol("WM_DELETE_WINDOW", cerrar_ventana)

        #Campos del formulario de registro.
        tk.Label(ventana, text="Nombre de usuario:").pack(pady=5)
        entrada_username = tk.Entry(ventana)
        entrada_username.pack(pady=5)

        tk.Label(ventana, text="Nombre:").pack(pady=5)
        entrada_nombre = tk.Entry(ventana)
        entrada_nombre.pack(pady=5)

        tk.Label(ventana, text="Apellido:").pack(pady=5)
        entrada_apellido = tk.Entry(ventana)
        entrada_apellido.pack(pady=5)

        #Boton "Registrarse": crea el jugador y lo manda directo al menu.
        def intentar_registro():
            jugador_nuevo = agregar_jugador(
                self.lista_jugadores,
                entrada_username.get(),
                entrada_nombre.get(),
                entrada_apellido.get()
            )
            if jugador_nuevo:
                messagebox.showinfo("Registro exitoso", "Jugador registrado correctamente.")
                self.ventana_principal(jugador_nuevo)
            else:
                messagebox.showerror(
                    "Error",
                    "No se pudo registrar al jugador. Verifique los datos ingresados."
                )

        tk.Button(ventana, text="Registrarse",
                  command=intentar_registro).pack(pady=10)

    #----#----#----#----#----
    #Ventana menu principal.
    def ventana_principal(self, jugador):
        #Se destruye cualquier ventana hija previa para no acumular Toplevels.
        if self.ventana_actual is not None:
            try:
                self.ventana_actual.destroy()
            except tk.TclError:
                #Si ya estaba destruida, se ignora (no es un error real).
                pass

        ventana = tk.Toplevel(self.root)
        self.ventana_actual = ventana
        ventana.title("Ventana Principal")
        ventana.geometry("400x400")
        ventana.configure(bg="#f0f0f0")
        ventana.resizable(False, False)

        #Cerrar con [X] devuelve al menu de login/registro.
        def cerrar_ventana():
            ventana.destroy()
            self.ventana_actual = None
            self.root.deiconify()

        ventana.protocol("WM_DELETE_WINDOW", cerrar_ventana)

        #Encabezado con el username del jugador actual.
        tk.Label(ventana, text=f"Jugador actual: {jugador[0][0]}").pack(pady=10)

        #Botones del menu: cada uno abre una ventana distinta.
        tk.Button(ventana, width=10, height=1, text="Jugar",
                  command=lambda: self.ventana_juegos(jugador)).pack(pady=10)
        tk.Button(ventana, width=10, height=1, text="Fichas",
                  command=lambda: self.ventana_fichas(jugador)).pack(pady=10)
        tk.Button(ventana, width=10, height=1, text="Ranking",
                  command=lambda: self.ventana_rankings(jugador)).pack(pady=10)
        tk.Button(ventana, width=10, height=1, text="Analisis",
                  command=lambda: self.ventana_analisis(jugador)).pack(pady=10)

        #Cerrar sesion vuelve al login sin cerrar el programa.
        def cerrar_sesion():
            ventana.destroy()
            self.ventana_actual = None
            self.root.deiconify()

        tk.Button(ventana, text="Cerrar sesion", width=10, height=1,
                  command=cerrar_sesion).pack(pady=10)

        #Salir del programa cierra la raiz (y con ella todo el Tk).
        tk.Button(ventana, width=15, height=1, text="Salir del programa",
                  command=self.root.destroy).pack(pady=10)

    #Ventana de Juegos
    def ventana_juegos(self, jugador):
        ventana = tk.Toplevel(self.root)
        ventana.title("Juegos")
        ventana.geometry("350x400")
        ventana.configure(bg="#f0f0f0")
        ventana.resizable(False, False)
        #transient: queda encima del menu. grab_set: bloquea el menu de atras.
        ventana.transient(self.ventana_actual)
        ventana.grab_set()

        #Resumen de fichas disponibles del jugador.
        tk.Label(
            ventana,
            text=(f"Fichas disponibles: Rojas:{jugador[1][1]} "
                  f"Azules:{jugador[1][2]} Verdes:{jugador[1][3]} "
                  f"Blancas:{jugador[1][4]}"),
            bg="#f0f0f0"
        ).pack(pady=10)

        #Juegos disponibles (los dos ultimos quedan deshabilitados).
        tk.Button(ventana, text="Dados", width=15,
                  command=lambda: self.ventana_dados(jugador, ventana)).pack(pady=10)
        tk.Button(ventana, text="Tragamonedas", width=15,
                  command=lambda: self.ventana_tragamonedas(jugador, ventana)).pack(pady=10)
        tk.Button(ventana, text="Ruleta (En construccion)",
                  width=20, state="disabled").pack(pady=10)
        tk.Button(ventana, text="Blackjack (En construccion)",
                  width=20, state="disabled").pack(pady=10)

        #Cerrar libera el grab para que el menu vuelva a responder.
        def cerrar():
            ventana.grab_release()
            ventana.destroy()

        ventana.protocol("WM_DELETE_WINDOW", cerrar)
        tk.Button(ventana, text="Volver al menu",
                  width=15, command=cerrar).pack(pady=20)

    #Fichas
    def ventana_fichas(self, jugador):
        ventana = tk.Toplevel(self.root)
        ventana.title("Fichas")
        ventana.geometry("400x500")
        ventana.configure(bg="#f0f0f0")
        ventana.resizable(False, False)
        ventana.transient(self.ventana_actual)
        ventana.grab_set()

        #Etiquetas que muestran el estado actual (dinero y fichas).
        etiqueta_dinero = tk.Label(ventana, text="", bg="#f0f0f0")
        etiqueta_dinero.pack(pady=5)
        etiqueta_fichas = tk.Label(ventana, text="", bg="#f0f0f0")
        etiqueta_fichas.pack(pady=5)

        #Se refrescan las etiquetas despues de cada compra o canje.
        def actualizar_etiquetas():
            etiqueta_dinero.config(text=f"Dinero: ${jugador[1][0]:.2f}")
            etiqueta_fichas.config(text=(
                f"Rojas: {jugador[1][1]} | Azules: {jugador[1][2]} | "
                f"Verdes: {jugador[1][3]} | Blancas: {jugador[1][4]}"
            ))

        actualizar_etiquetas()

        #Frame con las 4 entradas (una por color de ficha).
        frame = tk.Frame(ventana, bg="#f0f0f0")
        frame.pack(pady=10)

        tk.Label(frame, text="Rojas (10$)", bg="#f0f0f0").grid(
            row=0, column=0, sticky="e", padx=5, pady=3)
        entrada_rojas = tk.Entry(frame, width=8)
        entrada_rojas.grid(row=0, column=1)

        tk.Label(frame, text="Azules (50$)", bg="#f0f0f0").grid(
            row=1, column=0, sticky="e", padx=5, pady=3)
        entrada_azules = tk.Entry(frame, width=8)
        entrada_azules.grid(row=1, column=1)

        tk.Label(frame, text="Verdes (20$)", bg="#f0f0f0").grid(
            row=2, column=0, sticky="e", padx=5, pady=3)
        entrada_verdes = tk.Entry(frame, width=8)
        entrada_verdes.grid(row=2, column=1)

        tk.Label(frame, text="Blancas (5$)", bg="#f0f0f0").grid(
            row=3, column=0, sticky="e", padx=5, pady=3)
        entrada_blancas = tk.Entry(frame, width=8)
        entrada_blancas.grid(row=3, column=1)

        #Lee las 4 cajas de texto y valida que sean enteros no negativos.
        #Retorna (rojas, azules, verdes, blancas) o None si algo esta mal.
        def lector_cantidades():
            try:
                rojas   = int(entrada_rojas.get() or 0)
                azules  = int(entrada_azules.get() or 0)
                verdes  = int(entrada_verdes.get() or 0)
                blancas = int(entrada_blancas.get() or 0)
            except ValueError:
                messagebox.showerror("Error", "Las cantidades deben ser numeros enteros.")
                return None

            if rojas < 0 or azules < 0 or verdes < 0 or blancas < 0:
                messagebox.showerror("Error", "Las cantidades no pueden ser negativas.")
                return None
            return rojas, azules, verdes, blancas

        #Accion del boton "Comprar fichas".
        def comprar():
            cantidades = lector_cantidades()
            if cantidades is None:
                return
            #El * delante desempaqueta la tupla en los 4 parametros.
            if comprar_fichas(jugador, *cantidades):
                guardar(self.lista_jugadores)
                actualizar_etiquetas()
                messagebox.showinfo("Compra exitosa", "Fichas compradas correctamente.")
            else:
                messagebox.showerror(
                    "Error",
                    "No tienes dinero suficiente o las cantidades son invalidas."
                )

        #Accion del boton "Canjear fichas".
        def canjear():
            cantidades = lector_cantidades()
            if cantidades is None:
                return
            if canjear_fichas(jugador, *cantidades):
                guardar(self.lista_jugadores)
                actualizar_etiquetas()
                messagebox.showinfo("Canjeo exitoso", "Fichas canjeadas por dinero exitosamente.")
            else:
                messagebox.showerror("Error", "No tiene suficientes fichas de ese color.")

        tk.Button(ventana, text="Comprar fichas", width=18,
                  command=comprar).pack(pady=5)
        tk.Button(ventana, text="Canjear fichas", width=18,
                  command=canjear).pack(pady=5)

        #Cerrar la ventana de fichas vuelve al menu principal.
        def cerrar():
            ventana.grab_release()
            ventana.destroy()

        ventana.protocol("WM_DELETE_WINDOW", cerrar)
        tk.Button(ventana, text="volver al menu",
                  width=18, command=cerrar).pack(pady=15)

    #Rankings
    def ventana_rankings(self, jugador):
        #No se abre ventana: directamente se genera el HTML y se avisa.
        try:
            generar_ranking_html(self.lista_jugadores)
            messagebox.showinfo(
                "Ranking generado",
                "El archivo 'ranking.html' fue generado en la carpeta del programa."
            )
        except Exception as error:
            #Se atrapa cualquier fallo de escritura (permisos, disco, etc.).
            messagebox.showerror("Error", f"No se pudo generar el ranking:\n{error}")

    #Analisis
    def ventana_analisis(self, jugador):
        ventana = tk.Toplevel(self.root)
        ventana.title("Analisis")
        ventana.geometry("450x550")
        ventana.configure(bg="#f0f0f0")
        ventana.resizable(False, False)
        ventana.transient(self.ventana_actual)
        ventana.grab_set()

        #Encabezado con el username.
        tk.Label(ventana, text=f"Jugador: {jugador[0][0]}", bg="#f0f0f0").pack(pady=10)

        #----- Desglose individual -----
        tk.Label(ventana, text="--- Desglose de tu dinero y fichas ---",
                 bg="#f0f0f0", fg="#555").pack(pady=5)

        frame_desglose = tk.Frame(ventana, bg="#f0f0f0")
        frame_desglose.pack(pady=5)

        #Cada fila es (etiqueta, valor ya formateado).
        filas = [
            ("Dinero en efectivo", f"${jugador[1][0]:.2f}"),
            ("Fichas rojas",   f"{jugador[1][1]}  (${jugador[1][1] * VALOR_FICHAS['rojo']:.2f})"),
            ("Fichas azules",  f"{jugador[1][2]}  (${jugador[1][2] * VALOR_FICHAS['azul']:.2f})"),
            ("Fichas verdes",  f"{jugador[1][3]}  (${jugador[1][3] * VALOR_FICHAS['verde']:.2f})"),
            ("Fichas blancas", f"{jugador[1][4]}  (${jugador[1][4] * VALOR_FICHAS['blanco']:.2f})"),
            ("Puntaje",        f"{jugador[2]}")
        ]

        for i, (etiqueta, valor) in enumerate(filas):
            tk.Label(frame_desglose, text=etiqueta, bg="#f0f0f0",
                     anchor="w", width=18).grid(row=i, column=0, sticky="w", padx=5, pady=2)
            tk.Label(frame_desglose, text=valor, bg="#f0f0f0",
                     anchor="e", width=14).grid(row=i, column=1, sticky="e", padx=5, pady=2)

        #----- Posicion en el ranking -----
        tk.Label(ventana, text="--- Tu posicion en el ranking ---",
                 bg="#f0f0f0", fg="#555").pack(pady=10)

        lista_ordenada = sorted(self.lista_jugadores, key=lambda j: j[2], reverse=True)
        try:
            posicion = [j[0][0] for j in lista_ordenada].index(jugador[0][0]) + 1
        except ValueError:
            #No deberia pasar, pero si el jugador no esta en la lista se muestra "?".
            posicion = "?"

        total_jugadores = len(self.lista_jugadores)
        tk.Label(ventana, text=f"Puesto {posicion} de {total_jugadores} jugadores",
                 bg="#f0f0f0").pack(pady=3)

        #----- Estadisticas globales del casino -----
        tk.Label(ventana, text="--- Estadisticas globales ---",
                 bg="#f0f0f0", fg="#555").pack(pady=10)

        if total_jugadores > 0:
            liquidez_global = sum(calcular_liquidez(j) for j in self.lista_jugadores)
            promedio = liquidez_global / total_jugadores
            jugador_mas_rico  = max(self.lista_jugadores, key=calcular_liquidez)
            jugador_mas_pobre = min(self.lista_jugadores, key=calcular_liquidez)

            tk.Label(ventana, text=f"Liquidez total del casino: ${liquidez_global:.2f}",
                     bg="#f0f0f0").pack(pady=2)
            tk.Label(ventana, text=f"Liquidez promedio por jugador: ${promedio:.2f}",
                     bg="#f0f0f0").pack(pady=2)
            tk.Label(ventana,
                     text=f"Jugador mas rico: {jugador_mas_rico[0][0]}  (${calcular_liquidez(jugador_mas_rico):.2f})",
                     bg="#f0f0f0").pack(pady=2)
            tk.Label(ventana,
                     text=f"Jugador mas pobre: {jugador_mas_pobre[0][0]}  (${calcular_liquidez(jugador_mas_pobre):.2f})",
                     bg="#f0f0f0").pack(pady=2)
        else:
            tk.Label(ventana, text="No hay jugadores registrados.",
                     bg="#f0f0f0").pack(pady=2)

        #Cerrar la ventana de analisis vuelve al menu principal.
        def cerrar():
            ventana.grab_release()
            ventana.destroy()

        ventana.protocol("WM_DELETE_WINDOW", cerrar)
        tk.Button(ventana, text="Volver al menu",
                  width=18, command=cerrar).pack(pady=20)

    #juegos
    #Juego de dados
    def ventana_dados(self, jugador, menu_previo):
        ventana = tk.Toplevel(self.root)
        ventana.title("Dados")
        ventana.geometry("350x400")
        ventana.configure(bg="#f0f0f0")
        ventana.resizable(False, False)
        ventana.transient(menu_previo)
        ventana.grab_set()

        #Etiquetas de estado y de resultado de la tirada.
        etiqueta_info = tk.Label(ventana, text=f"Fichas blancas: {jugador[1][4]}",
                                 bg="#f0f0f0")
        etiqueta_info.pack(pady=10)
        etiqueta_resultado = tk.Label(ventana, text="Ingrese su apuesta", bg="#f0f0f0")
        etiqueta_resultado.pack(pady=10)

        #Entrada de fichas a apostar.
        tk.Label(ventana, text="Fichas a apostar:", bg="#f0f0f0").pack()
        entrada_fichas = tk.Entry(ventana, width=10)
        entrada_fichas.pack(pady=5)

        #Entrada del tipo de apuesta (texto libre).
        tk.Label(ventana, text="Tipo de apuesta:", bg="#f0f0f0").pack()
        entrada_tipo = tk.Entry(ventana, width=10)
        entrada_tipo.pack(pady=5)
        tk.Label(ventana, text="(Escriba: par, impar, dobles o un numero del 2 al 12)",
                 bg="#f0f0f0", fg="#555").pack()

        #Logica de una partida de dados.
        def jugar():
            try:
                fichas = int(entrada_fichas.get())
                tipo = entrada_tipo.get().lower().strip()
            except:
                #Se deja el except amplio por compatibilidad con el codigo original.
                messagebox.showerror("Error", "Ingrese una cantidad valida")
                return

            if fichas <= 0 or fichas > jugador[1][4]:
                messagebox.showerror("Error", "No tiene suficientes fichas blancas")
                return

            #Tirada de los dos dados.
            dado1 = random.randint(1, 6)
            dado2 = random.randint(1, 6)
            tirada = (dado1, dado2)
            suma = dado1 + dado2

            #Se decide si la apuesta gana segun el tipo elegido.
            gano = False
            if tipo == "par" and suma % 2 == 0 and suma != 0:
                gano = True
            elif tipo == "impar" and suma % 2 != 0:
                gano = True
            elif tipo == "dobles" and dado1 == dado2:
                gano = True
            elif tipo.isdigit() and int(tipo) == suma:
                gano = True

            #Se aplican las consecuencias (fichas y puntaje).
            if gano:
                jugador[1][4] += fichas
                jugador[2] += 1
                etiqueta_resultado.config(text=f"Tirada: {tirada} (Suma: {suma})\nGanaste!")
            else:
                jugador[1][4] -= fichas
                jugador[2] -= 1
                etiqueta_resultado.config(text=f"Tirada: {tirada} (Suma: {suma})\nPerdiste.")

            etiqueta_info.config(text=f"Fichas blancas: {jugador[1][4]}")
            guardar(self.lista_jugadores)

        tk.Button(ventana, text="Jugar", width=15, command=jugar).pack(pady=15)

        #Cerrar la ventana de dados vuelve al menu de juegos.
        def cerrar():
            ventana.grab_release()
            ventana.destroy()

        ventana.protocol("WM_DELETE_WINDOW", cerrar)
        tk.Button(ventana, text="Volver", width=15, command=cerrar).pack()

    #Juego traga monedas
    def ventana_tragamonedas(self, jugador, menu_previo):
        ventana = tk.Toplevel(self.root)
        ventana.title("Tragamonedas")
        ventana.geometry("350x400")
        ventana.configure(bg="#f0f0f0")
        ventana.resizable(False, False)
        ventana.transient(menu_previo)
        ventana.grab_set()

        #Simbolos posibles en cada rodillo.
        simbolos = ["diamante", "campana", "bar", "siete", "fruta"]

        #Tabla de pagos: combinacion exacta de 3 simbolos -> multiplicador.
        pagos = {
            ("diamante", "diamante", "diamante"): 50,
            ("campana", "campana", "campana"): 20,
            ("bar", "bar", "bar"): 15,
            ("siete", "siete", "siete"): 10,
            ("fruta", "fruta", "fruta"): 5
        }

        #Estado del jugador (solo fichas verdes en este juego).
        etiqueta_info = tk.Label(ventana, text=f"Fichas verdes: {jugador[1][3]}",
                                 bg="#f0f0f0")
        etiqueta_info.pack(pady=10)

        #Los 3 rodillos visuales.
        rodillos = tk.Label(ventana, text="[ ? ] [ ? ] [ ? ]",
                            font=("Arial", 20), bg="#f0f0f0")
        rodillos.pack(pady=20)

        etiqueta_resultado = tk.Label(ventana, text="", bg="#f0f0f0")
        etiqueta_resultado.pack(pady=10)

        #Entrada de fichas a apostar.
        tk.Label(ventana, text="Fichas verdes a apostar:", bg="#f0f0f0").pack()
        entrada_fichas = tk.Entry(ventana, width=10)
        entrada_fichas.pack(pady=5)

        #Logica de una tirada de tragamonedas.
        def girar():
            try:
                fichas = int(entrada_fichas.get())
            except:
                messagebox.showerror("Error", "Ingrese una cantidad valida")
                return

            if fichas <= 0 or fichas > jugador[1][3]:
                messagebox.showerror("Error", "No tiene suficientes fichas verdes")
                return

            #Se cobra la apuesta apenas se presiona "Girar".
            jugador[1][3] -= fichas
            etiqueta_info.config(text=f"Fichas verdes: {jugador[1][3]}")
            etiqueta_resultado.config(text="Girando...")

            #Animacion simple: cambia los simbolos N veces antes de mostrar el final.
            def animar(ciclos_restantes):
                if ciclos_restantes > 0:
                    simbolo1 = random.choice(simbolos)
                    simbolo2 = random.choice(simbolos)
                    simbolo3 = random.choice(simbolos)
                    rodillos.config(text=f"[ {simbolo1} ] [ {simbolo2} ] [ {simbolo3} ]")
                    ventana.after(200, animar, ciclos_restantes - 1)
                else:
                    #Resultado final (el que cuenta).
                    simbolo1 = random.choice(simbolos)
                    simbolo2 = random.choice(simbolos)
                    simbolo3 = random.choice(simbolos)
                    rodillos.config(text=f"[ {simbolo1} ] [ {simbolo2} ] [ {simbolo3} ]")

                    combinacion = (simbolo1, simbolo2, simbolo3)
                    if combinacion in pagos:
                        premio = fichas * pagos[combinacion]
                        jugador[1][3] += premio
                        jugador[2] += 2
                        etiqueta_resultado.config(text=f"Ganaste! Premio: {premio} fichas")
                    else:
                        jugador[2] -= 1
                        etiqueta_resultado.config(text="Perdiste.")

                    etiqueta_info.config(text=f"Fichas verdes: {jugador[1][3]}")
                    guardar(self.lista_jugadores)

            #15 ciclos de 200 ms = aproximadamente 3 segundos de animacion.
            animar(15)

        tk.Button(ventana, text="Girar", width=15, command=girar).pack(pady=15)

        #Cerrar la ventana de tragamonedas vuelve al menu de juegos.
        def cerrar():
            ventana.grab_release()
            ventana.destroy()

        ventana.protocol("WM_DELETE_WINDOW", cerrar)
        tk.Button(ventana, text="Volver", width=15, command=cerrar).pack()

#----#----#----#----#----
if __name__ == "__main__":
    root = tk.Tk()
    app = VentanaInicial(root)
    root.mainloop()
#----#----#----#----#----
#El Fin. :3
