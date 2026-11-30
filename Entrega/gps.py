"""
gps.py

Matemática Discreta - IMAT
ICAI, Universidad Pontificia Comillas

Grupo: GP23A
Integrantes:
    - María Caballo Calderón
    - Lucas García Cucala

Descripción:
Navegador GPS para Madrid. Pide un origen y un destino, calcula la ruta más
corta, más rápida o más ecológica, da las instrucciones de conducción y
dibuja la ruta sobre el callejero.
"""

import math

import matplotlib.pyplot as plt
import networkx as nx

import callejero
import grafo_pesado
from callejero import AdressNotFoundError, ServiceNotAvailableError

ANGULO_RECTO = 30  # Por debajo de estos grados se considera que se sigue recto


############ Funciones de peso #############

def peso_longitud(G: nx.DiGraph, u, v) -> float:
    """Longitud de la arista en metros """
    return G[u][v]["length"]


def peso_tiempo(G: nx.DiGraph, u, v) -> float:
    """Tiempo en horas de recorrer la arista a su velocidad máxima"""
    km = G[u][v]["length"] / 1000
    return km / callejero.velocidad_maxima(G[u][v])


def peso_consumo(G: nx.DiGraph, u, v) -> float:
    """Litros consumidos al recorrer la arista a su velocidad máxima"""
    km = G[u][v]["length"] / 1000
    vel = callejero.velocidad_maxima(G[u][v])
    return km * (0.452 / vel + 0.096 - 0.001 * vel + 7e-6 * vel ** 2)


MODOS = {"1": ("más corta", peso_longitud, "m"), 
         "2": ("más rápida", peso_tiempo, "h"), 
         "3": ("más ecológica", peso_consumo, "L")}



##################### Búsqueda de vértices ######################

def nodo_cercano(G: nx.DiGraph, latitud: float, longitud: float) -> object:
    """Vértice del grafo más cercano a unas coordenadas """
    return min(G.nodes, key=lambda n: (G.nodes[n]["y"] - latitud) ** 2 + (G.nodes[n]["x"] - longitud) ** 2)


def pide_direccion(mensaje: str, datos_callejero) -> tuple:
    """
    Pide una dirección por teclado
    Devuelve None si se deja vacía
    Si no existe, la vuelve a pedir 
    """
    while True:
        texto = input(mensaje).strip()
        if texto == "":
            return None
        try:
            return callejero.busca_direccion(texto, datos_callejero)
        except AdressNotFoundError:
            print("Dirección no encontrada. Escríbala como 'Calle de Alberto Aguilera, 1'.")



#################### Main ####################

if __name__ == "__main__":
    try:
        datos_callejero = callejero.carga_callejero()
        G = callejero.procesa_grafo(callejero.carga_grafo())
    except (FileNotFoundError, ServiceNotAvailableError) as error:
        raise SystemExit(error)

    posiciones = {n: (datos["x"], datos["y"]) for n, datos in G.nodes(data=True)}

    while True:
        origen = pide_direccion("Dirección de origen (vacío para salir): ", datos_callejero)
        if origen is None:
            break
        destino = pide_direccion("Dirección de destino (vacío para salir): ", datos_callejero)
        if destino is None:
            break

        modo = ""
        while modo not in MODOS:
            modo = input("Tipo de ruta (1: más corta, 2: más rápida, 3: más ecológica): ").strip()
        nombre_modo, peso, unidad = MODOS[modo]

        nodo_origen = nodo_cercano(G, origen[0], origen[1])
        nodo_destino = nodo_cercano(G, destino[0], destino[1])

        camino = grafo_pesado.camino_minimo(G, peso, nodo_origen, nodo_destino)

        if not camino:
            print("No hay ninguna ruta entre esas direcciones.")
            continue

        # sumamos los pesos de todas las aristas del camino
        total = 0
        for i in range(len(camino) - 1):
            u = camino[i]
            v = camino[i + 1]
            total += peso(G, u, v)

        if modo == "2":
            print(f"\nRuta {nombre_modo}: {total * 60:.2f} minutos") # expresamos el resultado en minutos
        else:
            print(f"\nRuta {nombre_modo}: {total:.2f} {unidad}")

            
        #Cada tramo guarda: [nombre, metros, segundo_nodo, penultimo_nodo, ultimo_nodo]
        tramos = []
        for i in range(len(camino) - 1):
            u = camino[i]
            v = camino[i + 1]

            nombre = G[u][v].get("name", "una calle sin nombre")
            metros = G[u][v]["length"]

            if type(nombre) == list:
                nombre = " / ".join(nombre)
            # Si seguimos en la misma calle, ampliamos el tramo anterior
            if len(tramos) > 0 and tramos[-1][0] == nombre:
                tramos[-1][1] += metros
                tramos[-1][3] = u
                tramos[-1][4] = v
            else:
                tramos.append([nombre, metros, v, u, v])

        # el sentido del giro sale del ángulo entre el último tramo y el siguiente
        for i, (nombre, metros, siguiente, _, _) in enumerate(tramos):
            if i == 0:
                texto = f"Salga por {nombre}"
            else:
                a, b = tramos[i - 1][3], tramos[i - 1][4]
                escala = math.cos(math.radians(G.nodes[b]["y"]))  # un grado de longitud mide menos que uno de latitud
                x1 = (G.nodes[b]["x"] - G.nodes[a]["x"]) * escala
                y1 = G.nodes[b]["y"] - G.nodes[a]["y"]

                x2 = (G.nodes[siguiente]["x"] - G.nodes[b]["x"]) * escala
                y2 = G.nodes[siguiente]["y"] - G.nodes[b]["y"]
                
                angulo = math.degrees(math.atan2(x1 * y2 - y1 * x2, x1 * x2 + y1 * y2))  # >0 izquierda, <0 derecha
                if abs(angulo) < ANGULO_RECTO:
                    texto = f"Continúe recto por {nombre}"
                elif angulo > 0:
                    texto = f"Gire a la izquierda hacia {nombre}"
                else:
                    texto = f"Gire a la derecha hacia {nombre}"
            print(f"{i + 1}. {texto} y continúe {round(metros)} m.")
        print(f"{len(tramos) + 1}. Ha llegado a su destino.")

        # Dibujo del callejero con la ruta resaltada en rojo
        nx.draw_networkx_edges(G, posiciones, edge_color="gray", width=0.3, arrows=False)
        nx.draw_networkx_edges(G, posiciones, edgelist=list(zip(camino, camino[1:])),
                            edge_color="red", width=2, arrows=False)
        plt.axis("equal")
        plt.show()
