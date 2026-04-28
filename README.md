# Arquitectura gRPC
## Estructura del servidor gRPC

El servidor se encuentra en el directorio `grpc_proto/` y consta de los siguientes subdirectorios:

- `proto/`. Aquí se define el servicio, se compila mediante el comando `protoc` y se generan las interfaces básicas para el servidor y cliente, según dónde se compile y el lenguaje de salida.
- `server/`. Aquí se ubican los ficheros generados por `protoc` y la implementación personalizada del servidor a partir de estos, contiene su header `server.hpp`,implmentación `server.cpp` y
su inicializador/finalizador `main.cpp`.
- `build/`. Una vez se ha definido completamente el servidor, se compila aquí toda la estructura utilizando los ficheros `CMakeLists.txt` del directorio base y servidor. Esto genera su ejecutable
listo para inicializar.

## Estructura del cliente

El cliente se encuentra en el directorio `client/`, al mismo nivel que `grpc_proto`. Allí se puede encontrar un subdirectorio `generated/` generado por un comando `protoc` del mismo fichero que 
para el servidor, concretamente hay 2 ficheros: `service_pb2.py` y `service_pb2_grpc.py`.

Por otro lado, se encuentran dos ficheros con todo el contenido del cliente, en este caso se trata de una prueba benchmark para comprobar su rendimiento a traves de múltiple peticiones.
- `gRPCClient.py` se encarga de realizar esta prueba de rendimiento.
- `csv_utils.py` contiene una función auxiliar que también implementa la arquitectura REST, esta se encarga de escribir en un fichero csv todos los resulados individuales que se vayan obteniendo
de la prueba.

## Compilación
Primero hay que compilar `service.proto` para generar la interfaz base del servidor, para ello ubicarse en el directorio `grpc_proto/` y ejecutar el comando:

```
protoc --proto_path=proto --cpp_out=server --grpc_cpp_out=server --plugin=protoc-gen-grpc=$(which grpc_cpp_plugin) proto/service.proto
```

Una vez implementado el resto del servidor, utilizar los ficheros `CMakeLists.txt` para compilar todo el servidor. Ubicarse en el directorio `build/` y ejecutar los comandos:

```
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j$(nproc)
```

## Ejecución

Para iniciar el servidor, dentro del directorio `build/` ejecutar:

```
./server/server
```

Para ejecutar el cliente, dentro del directorio `client/` ejecutar:

```
python3 gRPCClient.py
```

# Arquitectura REST
## Estructura del servidor

El servidor se encuentra en el directorio `rest_proto/` y consta de los siguientes subdirectorios:

- `server/`. Aquí se define el header del servidor con la definición de su clase `server.hpp`, su implementación completa `server.cpp` y su inicializador/finalizador `main.cpp`
- `build/`. Una vez implementado el servidor, aquí se compila y ejecuta.

## Estructura del cliente

El cliente también se encuentra en el directorio `client/`. Para su implementación cuenta con dos ficheros:

- `RestClient.py` se encarga de realizar esta prueba de rendimiento.
- `csv_utils.py` contiene una función auxiliar que también implementa la arquitectura REST, esta se encarga de escribir en un fichero csv todos los resulados individuales que se vayan obteniendo
de la prueba.

## Compilación

Para compilar el servidor, ubicarse dentro del directorio `build/` y ejecutar los siguientes comandos:

```
cmake -DCMAKE_BUILD_TYPE=Release
make -j$(nproc)
```

## Ejecución

Para iniciar el servidor, dentro del directorio `build/` ejecutar:

```
./server/server
```

Para ejecutar el cliente, dentro del directorio `client/` ejecutar:

```
python3 RestClient.py
```

# Comprobación de resultados

Una vez ejecutados ambos clientes, se habrá realizado una serie de pruebas de rendimiento cuyos resultados se encuentra en dos ficheros dentro del directorio `results/`, a nivel de raíz.

Dentro de este directorio hay dos ficheros csv: `benchmark_echo.csv` y `benchmark_stream.csv`. En cada fichero se encuentran los resultados de la prueba que indica su nombre (echo o stream) 
para ambas arquitecturas.

Por otro lado, hay un fichero Python `benchmark_results.py` que utilizando la librería `numpy` muestra en pantalla una serie de estadísticas comparativas sobre cada arquitectura con los 
datos extraídos de los ficheros csv. 
