# Sistema de Gestion de Biblioteca Funcional

Proyecto academico que implementa un sistema de gestion de biblioteca
aplicando estrictamente el paradigma de programacion funcional en Python.

## Estructura del proyecto

```
biblioteca/
  main.py                  Interfaz grafica (punto de entrada)
  modulos/
    __init__.py
    libro.py               Estructura de datos inmutable Libro
    filtros.py             Funciones puras de filtrado y composicion
    biblioteca.py          Nucleo funcional del sistema
    persistencia.py        Funciones de entrada/salida
  datos/
    biblioteca.json        Almacenamiento persistente (se crea automaticamente)
```

## Como ejecutar

```bash
python main.py
```

Requiere Python 3.8 o superior. No se necesitan librerias externas.

## Principios funcionales aplicados

### Inmutabilidad
El tipo Libro se implementa como namedtuple, que es inmutable por diseno.
Ningun modulo modifica datos existentes. Cada operacion devuelve una nueva estructura.

### Funciones puras
Todas las funciones en libro.py, filtros.py y el nucleo de biblioteca.py
son puras: dado el mismo input, siempre producen el mismo output,
sin efectos secundarios observables.

### Funciones de orden superior
El modulo filtros.py usa map, filter y reduce de Python.
La funcion componer_filtros acepta y devuelve funciones (predicados).

### Composicion de funciones
Los filtros se componen mediante componer_filtros(*predicados),
que aplica AND logico entre multiples predicados sin estado compartido.

### Separacion de efectos secundarios
Las unicas funciones con efectos secundarios (lectura/escritura de archivos)
estan aisladas en persistencia.py. El resto del sistema es puro.

### Uso de map / filter / reduce
- mapear(): aplica una funcion a cada libro de la coleccion
- filtrar(): usa filter() nativo de Python con predicados
- reducir(): usa functools.reduce para agregaciones
- contar_por_campo(): acumula conteos con reduce sin variables mutables

## Modulos

### libro.py
Define la estructura Libro (namedtuple inmutable) y funciones puras para
crear, transformar y validar libros.

### filtros.py
Contiene predicados (funciones que devuelven True/False) y funciones
de orden superior para componer y aplicar filtros sobre la coleccion.

### biblioteca.py
Nucleo del sistema. Todas las operaciones CRUD devuelven una nueva tupla
sin modificar la coleccion original. El estado fluye como parametro.

### persistencia.py
Funciones de IO aisladas. Carga y guarda la coleccion en JSON.
Tambien permite exportar a JSON y CSV, y genera reportes de texto.

## Diagramas UML

Los diagramas se incluyen en el codigo fuente del archivo de diagramas
(generados con la herramienta de visualizacion al inicio del proyecto).

Diagrama de casos de uso:
- Actor Usuario: buscar, agregar, actualizar, filtrar, ordenar
- Actor Administrador: todas las anteriores mas exportar y generar reportes

Diagrama de clases:
- Libro: namedtuple inmutable con sus funciones puras asociadas
- Biblioteca: funciones que operan sobre Tuple[Libro]
- FiltrosBusqueda: predicados y composicion de filtros
- ExportadorDatos: funciones de exportacion y reporte
- PersistenciaDatos: funciones de IO
