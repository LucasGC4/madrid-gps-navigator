# Práctica 3: GPS — Matemática Discreta

Repositorio de la práctica 3 (GPS) para la asignatura de Matemática Discreta en el Grado en Ingeniería Matemática e Inteligencia Artificial (IMAT), ICAI — Universidad Pontificia Comillas.

---

## 👥 Integrantes

- **Grupo:** GP23A
- **Autores:**
  * María Caballo Calderón
  * Lucas García Cucala

---

## 📌 Resumen del Proyecto

GPS para la ciudad de Madrid que calcula rutas entre dos direcciones sobre el grafo de calles de OpenStreetMap. El usuario elige origen, destino y tipo de ruta, y el programa muestra las instrucciones de navegación y dibuja el mapa. Se pueden hacer nuevas búsquedas hasta dejar una dirección vacía.

Dijkstra y la recuperación del camino mínimo están implementados sin utilizar las funciones de caminos mínimos de NetworkX.

---

## 🗂️ Organización

| Archivo | Contenido |
|---|---|
| `grafo_pesado.py` | Dijkstra y recuperación del camino mínimo (`dijkstra`, `camino_minimo`) |
| `callejero.py` | Carga de direcciones, conversión de coordenadas, grafo y velocidades de las calles |
| `gps.py` | Entrada del usuario, cálculo del camino, instrucciones y mapa |
| `test_grafo.py` | Pruebas del módulo de grafos |

Si `madrid.graphml` no existe, se descarga la red de calles de Madrid y se guarda para no repetir la descarga.

---

## ⚙️ Funcionamiento

- **Callejero:** direcciones completas normalizadas (mayúsculas y espacios), sin duplicados, indexadas en un DataFrame con latitud y longitud. Las coordenadas se convierten a grados decimales: `signo · (grados + minutos/60 + segundos/3600)`.
- **Grafo:** `procesa_grafo` pasa el multidigrafo a un grafo dirigido, conservando la arista más corta entre paralelas y quitando bucles. `nodo_cercano` busca los vértices más próximos a origen y destino mediante la distancia al cuadrado.
- **Rutas:** el mismo algoritmo en los tres modos, cambiando solo el peso de cada arista (`d` en metros, `v` en km/h):

| Modo | Función | Peso |
|---|---|---|
| Más corta | `peso_longitud` | `d` |
| Más rápida | `peso_tiempo` | `(d/1000)/v` (horas) |
| Más ecológica | `peso_consumo` | `(d/1000) · (0,452/v + 0,096 − 0,001v + 7·10⁻⁶v²)` |

- **Instrucciones:** tramos consecutivos de la misma calle agrupados; giros según el ángulo orientado `θ = atan2(x₁y₂ − y₁x₂, x₁x₂ + y₁y₂) · 180/π` (|θ| < 30° → seguir recto; θ > 0 → izquierda; θ < 0 → derecha).
- **Mapa:** calles en gris y ruta en rojo (matplotlib).

---

## ✅ Resultados

Ruta entre *Avenida de la Ciudad de Barcelona, 138* y *Calle de Luis Mitjans, 50*:

| Modo | Resultado |
|---|---|
| Más corta | 1.163,16 m |
| Más rápida | 2,10 min |
| Más ecológica | 0,11 L |

Los costes coinciden con NetworkX (usado solo como referencia). Los resultados son aproximados: el GPS no tiene en cuenta el tráfico ni las restricciones de giro.

---

## 🛠️ Tecnologías

pandas · NetworkX · OSMnx · matplotlib

---

## 📚 Bibliografía

1. Enunciado de la práctica 3 de Matemática Discreta.
2. Ayuntamiento de Madrid, *Direcciones vigentes con coordenadas geográficas*.
3. OSMnx, documentación de `graph_from_place`, `load_graphml` y `save_graphml`.
4. Python, documentación del módulo `heapq`.
5. NetworkX, documentación de grafos, caminos mínimos y dibujo.
