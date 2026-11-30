"""
callejero.py

Matemática Discreta - IMAT
ICAI, Universidad Pontificia Comillas

Grupo: GP23A
Integrantes:
    - María Caballo Calderón
    - Lucas García Cucala

Descripción:
Librería con herramientas y clases auxiliares necesarias para la representación de un callejero en un grafo.
Carga y busca las direcciones del callejero de Madrid, descarga el grafo de calles
de OpenStreetMap y calcula la velocidad máxima de cada arista.
"""

import osmnx as ox
import networkx as nx
import pandas as pd

from typing import Tuple

STREET_FILE_NAME = "direcciones.csv"

PLACE_NAME = "Madrid, Spain"
MAP_FILE_NAME = "madrid.graphml"

MAX_SPEEDS = {'living_street': '20',
              'residential': '30',
              'primary_link': '40',
              'unclassified': '40',
              'secondary_link': '40',
              'trunk_link': '40',
              'secondary': '50',
              'tertiary': '50',
              'primary': '50',
              'trunk': '50',
              'tertiary_link': '50',
              'busway': '50',
              'motorway_link': '70',
              'motorway': '100'}


class ServiceNotAvailableError(Exception):
    "Excepción que indica que la navegación no está disponible en este momento"
    pass


class AdressNotFoundError(Exception):
    "Excepción que indica que una dirección buscada no existe en la base de datos"
    pass


############## Parte 2 ##############

def dms_a_grados(texto: str) -> float:
    """ Convierte una coordenada en grados, minutos y segundos a grados decimales.
    Args:
        texto (str): coordenada con formato 3º42'24.69'' W
    Returns:
        float: grados con decimales (negativo si la orientación es S o W)
    Example:
        dms_a_grados("3º42'24.69'' W") = -3.7068583...
    """
    grados, resto = texto.split("º")
    minutos, resto = resto.split("'", 1)
    segundos = resto.split("'")[0]

    grados = int(grados)
    minutos = int(minutos)
    segundos = float(segundos)

    valor = grados + minutos / 60 + segundos / 3600
    orientacion = texto.split()[-1]

    if orientacion == "S" or orientacion == "W":
        valor = -valor
    return valor

def carga_callejero() -> pd.DataFrame:
    """ Función que carga el callejero de Madrid, lo procesa y devuelve
    un DataFrame con los datos procesados

    Args: None
    Returns:
        DataFrame: dataframe con los datos del callejero procesados. Tiene como
            índice la dirección completa normalizada (ej. "CALLE DE ALBERTO AGUILERA, 1")
            y las columnas LATITUD y LONGITUD en grados.
    Raises:
        FileNotFoundError si el fichero csv con las direcciones no existe
    """
    # Columnas del csv: clase, partícula, nombre, número, longitud y latitud
    datos = pd.read_csv(STREET_FILE_NAME, sep=";", encoding="latin-1", header=0,
                        usecols=[2, 3, 4, 5, 18, 19],
                        names=["VIA CLASE", "VIA PAR", "VIA NOMBRE", "NUMERO", "LONGITUD", "LATITUD"])

    for columna in datos.columns: # Quitamos los espacios que sobran
        datos[columna] = datos[columna].str.strip()

    datos["VIA PAR"] = datos["VIA PAR"].fillna("")

    datos["NUMERO"] = datos["NUMERO"].str[3:] # Quitamos el prefijo NUM y los ceros del número
    datos["NUMERO"] = datos["NUMERO"].str.lstrip("0")

    datos["LATITUD"] = datos["LATITUD"].apply(dms_a_grados) # Convertimos las coordenadas a grados decimales
    datos["LONGITUD"] = datos["LONGITUD"].apply(dms_a_grados)

    calle = datos["VIA CLASE"] + " " + datos["VIA PAR"] + " " + datos["VIA NOMBRE"] # Construimos la dirección completa
    direccion = calle + ", " + datos["NUMERO"]

    direccion = direccion.str.upper() # Ponemos las direcciones en mayúsculas y quitamos espacios sobrantes
    direccion = direccion.str.split().str.join(" ")

    datos.index = direccion
    datos = datos[~datos.index.duplicated()] # Eliminamos las direcciones duplicadas

    return datos[["LATITUD", "LONGITUD"]]


def busca_direccion(direccion: str, callejero: pd.DataFrame) -> Tuple[float, float]:
    """ Función que busca una dirección, dada en el formato
        calle, numero
    en el DataFrame callejero de Madrid y devuelve el par (latitud, longitud) en grados de la
    ubicación geográfica de dicha dirección

    Args:
        direccion (str): Nombre completo de la calle con número, en formato "Calle, num"
        callejero (DataFrame): DataFrame con la información de las calles
    Returns:
        Tuple[float,float]: Par de float (latitud,longitud) de la dirección buscada, expresados en grados
    Raises:
        AdressNotFoundError: Si la dirección no existe en la base de datos
    Example:
        busca_direccion("Calle de Alberto Aguilera, 23", data)=(40.42998055555555,-3.7112583333333333)
        busca_direccion("Calle de Alberto Aguilera, 25", data)=(40.43013055555555,-3.7126916666666667)
    """
    clave = " ".join(direccion.upper().split())# normalizamos la enttrada
    if clave not in callejero.index:
        raise AdressNotFoundError(f"No existe la dirección: {direccion}")
    
    fila = callejero.loc[clave]
    latitud = fila["LATITUD"]
    longitud = fila["LONGITUD"]

    return latitud, longitud

############## Parte 4 ##############


def carga_grafo() -> nx.MultiDiGraph:
    """ Función que recupera el quiver de calles de Madrid de OpenStreetMap.
    Si el fichero MAP_FILE_NAME existe lo lee; si no, descarga el grafo y lo guarda.
    Args: None
    Returns:
        nx.MultiDiGraph: Quiver de las calles de Madrid.
    Raises:
        ServiceNotAvailableError: Si no es posible recuperar el grafo de OpenStreetMap.
    """
    try:
        try:
            return ox.load_graphml(MAP_FILE_NAME)
        except FileNotFoundError:
            grafo = ox.graph_from_place(PLACE_NAME, network_type="drive")
            ox.save_graphml(grafo, MAP_FILE_NAME)
            return grafo
    except Exception as error:
        raise ServiceNotAvailableError(f"No se pudo obtener el grafo de calles: {error}")


def procesa_grafo(multidigrafo: nx.MultiDiGraph) -> nx.DiGraph:
    """ Función que recupera el quiver de calles de Madrid de OpenStreetMap.
    Args:
        multidigrafo: multidigrafo de las calles de Madrid obtenido de OpenStreetMap.
    Returns:
        nx.DiGraph: Grafo dirigido y sin bucles asociado al multidigrafo dado.
    Raises: None
    """
    # Entre aristas paralelas se queda con la más corta
    grafo = ox.convert.to_digraph(multidigrafo, weight="length")

    # Buscamos y eliminamos los bucles
    bucles = list(nx.selfloop_edges(grafo))
    grafo.remove_edges_from(bucles)

    return grafo


########## Auxiliares para el navegador #################

def velocidad_maxima(datos: dict) -> float:
    """ Velocidad máxima (km/h) de una arista del grafo. Si la arista no tiene
    'maxspeed' se usa la velocidad por defecto según su tipo de vía.

    Args:
        datos (dict): atributos de la arista
    Returns:
        float: velocidad máxima en km/h
    """
    velocidad = datos.get("maxspeed")
    if type(velocidad) == list: # Si hay varias velocidades, cogemos la primera
        if len(velocidad) > 0:
            velocidad = velocidad[0]
        else:
            velocidad = None
    try: # Comprobamos que la velocidad sea válida
        velocidad = float(velocidad)
        if velocidad > 0:
            return velocidad
    except (ValueError, TypeError):
        pass

    # Si no tenemos una velocidad válida, miramos el tipo de vía
    tipo = datos.get("highway")
    if type(tipo) == list:
        if len(tipo) > 0:
            tipo = tipo[0]
        else:
            tipo = None
    velocidad = MAX_SPEEDS.get(tipo, "50")

    return float(velocidad)
