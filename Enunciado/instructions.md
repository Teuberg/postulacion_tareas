# DCConectando al DCChat

## Introducción

Eres unos de desarrolladores encargados de programar una nueva aplicacion secreta: DCChat.
DCChat es una app de mensajería secreta de la comunidad DCC. Sus usuarios intercambian información confidencial sobre las preguntas de las próximas pruebas y los rumores del DCC, por lo que los mensajes deben viajar cifrados. Sin embargo, la red de DCChat es experimental: los nodos solo pueden comunicarse con sus vecinos, las transmisiones pueden corromperse y cada mensaje debe cruzar varios routers antes de llegar a destino.

Tu misión será implementar una versión simplificada de las capas de Internet necesarias para que los mensajes de DCChat lleguen correctamente a todos los integrantes de un chat.

## Objetivo

Tu objetivo será simular el funcionamiento de una comunicación por Internet
para enviar los mensajes de la aplicación de mensajería DDChat. Internet se
puede separar en cuatro etapas independientes, cada una con sus respectivos
protocolos: Aplicación, Transporte, Red y Enlace.

Cada capa se implementa de forma independiente y llama a la capa siguiente
solo cuando lo necesita.

### Capa de Enlace

Esta capa se encarga de manejar la comunicación física entre nodos vecinos.
Para realizar este proceso debes crear la función
`enviar_localmente(MAC_nodo, IP_vecino, paquete)`, que recibe la MAC del nodo
actual como string con formato `'XX:XX:XX'`, la IP del vecino como string con
formato `'###.###'` y el paquete que se desea enviar. El contenido del paquete
no es relevante para esta capa, pero tendrá la siguiente forma:

```text
[IP_origen->IP_destino]n_segmento:segmento_final:datos
```

Por ejemplo:

```text
[122.034->156.078]2:0:gJvNe_p
```

`enviar_localmente(MAC_nodo, IP_vecino, paquete)` debe realizar lo siguiente:

1. Calcular el *checksum* del paquete. Un *checksum* es un valor que permite
   comprobar que el mensaje recibido sea idéntico al enviado. Para calcularlo,
   debes sumar el valor ASCII de todos los caracteres. Para obtener el valor de
   un carácter, usa la función *built-in* `ord(char)`; por ejemplo,
   `ord('r')` retorna `114`.

2. Obtener la MAC del nodo vecino. En la capa física no se usan las IP, sino
   las direcciones MAC únicas grabadas en las tarjetas de red. Para obtener la
   MAC del destino, usa el archivo `redes_locales.csv`, cuyas líneas tienen el
   siguiente formato:

   ```csv
   MAC_origen,IP_vecino,MAC_vecino
   AA:11:22,120.100,B3:14:EE
   B3:14:EE,135.240,C2:A5:46
   ```

3. Encapsular el mensaje agregando los strings `<INICIO>` y `<FIN>` al comienzo
   y al final del paquete. De esta manera, el nodo destinatario sabe dónde
   empieza y termina el mensaje.

4. Transmitir el mensaje. Para ello, debes imprimir:

   ```text
   [Enlace] Transmitiendo paquete desde MAC_nodo hacia el nodo IP_vecino con MAC MAC_vecino
   ```

   Luego, usa la función
   `transmitir(MAC_nodo, MAC_vecino, paquete_encapsulado)` del módulo
   `DDComunicaciones` para realizar la transmisión. La función retorna el
   checksum del mensaje recibido. Si este no coincide con el checksum del
   paquete enviado, debes imprimir:

   ```text
   [Enlace] Error en la transmisión. Paquete enviado: CHK=checksum_paquete. Paquete recibido por MAC_vecino: CHK=checksum_recibido. Retransmitiendo...
   ```

   y volver a llamar a la función para transmitir. Si los checksums coinciden,
   debes imprimir:

   ```text
   [Enlace] Paquete con CHK=checksum_paquete enviado exitosamente a MAC_vecino
   ```

#### Ejemplo


##### Input

```py
paquete = "[112.034->156.078]1:1:bEFK0000"
enviar_localmente("AA:11:22", "120.100", paquete)
```

##### Output

```text
[Enlace] Transmitiendo paquete desde AA:11:22 hacia el nodo 120.100 con MAC B3:14:EE
[Enlace] Error en la transmisión. Paquete enviado: CHK=1715. Paquete recibido por B3:14:EE: CHK=1852. Retransmitiendo...
[Enlace] Paquete con CHK=1715 enviado exitosamente a B3:14:EE
```

**Explicación:** La capa de enlace busca la MAC asociada a la IP vecina
`120.100` y calcula el checksum `1715`. El primer checksum recibido es
distinto, por lo que el paquete se vuelve a transmitir. En el segundo intento
el checksum coincide y la función termina.

### Capa de Red

Esta capa se encarga de dirigir el paquete desde el nodo de origen hasta el
nodo de destino a través de múltiples redes intermedias. Para implementarla,
deberás crear la función recursiva
`enviar_paquete(IP_actual, IP_destino, paquete)`. Esta recibe la IP del nodo en
el que se encuentra actualmente el paquete, la IP del nodo al que debe llegar y
el paquete con el formato
`[IP_origen->IP_destino]n_segmento:segmento_final:datos`.

Mientras `IP_actual` sea distinto de `IP_destino`,
`enviar_paquete(IP_actual, IP_destino, paquete)` debe:

1. Buscar en `tabla_enrutamiento.csv` la IP del nodo siguiente correspondiente.
2. Obtener la MAC del nodo actual asociada a `IP_actual` usando el archivo
   `direcciones.csv`.
3. Con la IP del nodo siguiente y la MAC del nodo actual, llamar a la función
   `enviar_localmente(MAC_nodo, IP_vecino, paquete)` definida anteriormente
   para pasar al siguiente nodo e imprimir:

   ```text
   [Red] Enrutando paquete desde IP_actual hacia IP_destino mediante el siguiente salto IP_siguiente_salto
   ```

4. Si la IP siguiente es distinta de la IP de destino, continuar la
   recursividad. En caso contrario, imprimir:

   ```text
   [Red] Paquete entregado exitosamente al nodo IP_destino
   ```

La función no retorna nada.

`tabla_enrutamiento.csv` tiene el siguiente formato:

```csv
IP_actual,IP_destino,IP_siguiente_salto
112.034,156.078,120.100
120.100,156.078,135.240
135.240,156.078,156.078
```

`direcciones.csv` tiene el siguiente formato:

```csv
nombre,IP,MAC
Ana,112.034,AA:11:22
Router_DCC,120.100,B3:14:EE
Router_Andes,135.240,C2:A5:46
Bruno,156.078,1D:77:AB
```

#### Ejemplo

##### Input

```py
paquete = "[112.034->156.078]1:1:bEFK0000"
enviar_paquete("112.034", "156.078", paquete)
```

##### Output

```text
[Red] Enrutando paquete desde 112.034 hacia 156.078 mediante el siguiente salto 120.100
[Enlace] Transmitiendo paquete desde AA:11:22 hacia el nodo 120.100 con MAC B3:14:EE
[Enlace] Error en la transmisión. Paquete enviado: CHK=1715. Paquete recibido por B3:14:EE: CHK=1852. Retransmitiendo...
[Enlace] Paquete con CHK=1715 enviado exitosamente a B3:14:EE
[Red] Enrutando paquete desde 120.100 hacia 156.078 mediante el siguiente salto 135.240
[Enlace] Transmitiendo paquete desde B3:14:EE hacia el nodo 135.240 con MAC C2:A5:46
[Enlace] Paquete con CHK=1715 enviado exitosamente a C2:A5:46
[Red] Enrutando paquete desde 135.240 hacia 156.078 mediante el siguiente salto 156.078
[Enlace] Transmitiendo paquete desde C2:A5:46 hacia el nodo 156.078 con MAC 1D:77:AB
[Enlace] Error en la transmisión. Paquete enviado: CHK=1715. Paquete recibido por 1D:77:AB: CHK=1813. Retransmitiendo...
[Enlace] Error en la transmisión. Paquete enviado: CHK=1715. Paquete recibido por 1D:77:AB: CHK=1850. Retransmitiendo...
[Enlace] Paquete con CHK=1715 enviado exitosamente a 1D:77:AB
[Red] Paquete entregado exitosamente al nodo 156.078
```

**Explicación:** El destino final se mantiene como `156.078`, pero la tabla
indica solo el siguiente salto: `120.100`, luego `135.240` y finalmente Bruno.
En cada llamada recursiva cambia `IP_actual` y, por lo tanto, también la MAC
de origen usada por la capa de enlace.

### Capa de Transporte

Esta capa se encarga de manejar cómo se envían los datos entre la aplicación de
origen y la de destino. Existen dos protocolos utilizados para este fin: TCP
(*Transmission Control Protocol*) y UDP (*User Datagram Protocol*). Para esta
conexión nos basaremos en el protocolo TCP.

Debes crear la función
`enviar_mensaje(IP_origen, IP_destino, mensaje_encriptado)`, que recibe tres
strings: las IP de los nodos de origen y destino, y el mensaje que se desea
enviar.

La función debe realizar lo siguiente:

1. Separar el mensaje en segmentos de ocho caracteres.
2. Enumerar cada segmento y crear, por cada uno, un string con el formato
   `[IP_origen->IP_destino]n_segmento:segmento_final:datos`, donde
   `n_segmento` es el número del segmento actual, partiendo desde `1`;
   `segmento_final` es `1` si es el último paquete y `0` en caso contrario; y
   `datos` es el segmento de ocho caracteres. Todos los segmentos deben tener
   ocho caracteres. Si el último segmento tiene menos de ocho, debes
   completarlo con el carácter `\x00` (aunque no lo parezca, este es un solo
   carácter; `\x` indica que los siguientes dos caracteres representan un
   valor hexadecimal). Por ejemplo, si el último segmento es `'er5cQ'`, debe
   enviarse como `'er5cQ\x00\x00\x00'`.
3. Por cada paquete, llamar a la función
   `enviar_paquete(IP_origen, IP_destino, paquete)` para enrutarlo y enviarlo,
   e imprimir:

   ```text
   [Transporte] Enviando el paquete: paquete
   ```

#### Ejemplo
##### Input

```py
enviar_mensaje("112.034", "156.078", "abcdefgha")
```

##### Output

```text
[Transporte] Enviando el paquete: [112.034->156.078]1:0:abcdefgh
[Red] Enrutando paquete desde 112.034 hacia 156.078 mediante el siguiente salto 120.100
[Enlace] Transmitiendo paquete desde AA:11:22 hacia el nodo 120.100 con MAC B3:14:EE
[Enlace] Error en la transmisión. Paquete enviado: CHK=2014. Paquete recibido por B3:14:EE: CHK=2072. Retransmitiendo...
[Enlace] Error en la transmisión. Paquete enviado: CHK=2014. Paquete recibido por B3:14:EE: CHK=2312. Retransmitiendo...
[Enlace] Paquete con CHK=2014 enviado exitosamente a B3:14:EE
[Red] Enrutando paquete desde 120.100 hacia 156.078 mediante el siguiente salto 135.240
[Enlace] Transmitiendo paquete desde B3:14:EE hacia el nodo 135.240 con MAC C2:A5:46
[Enlace] Paquete con CHK=2014 enviado exitosamente a C2:A5:46
[Red] Enrutando paquete desde 135.240 hacia 156.078 mediante el siguiente salto 156.078
[Enlace] Transmitiendo paquete desde C2:A5:46 hacia el nodo 156.078 con MAC 1D:77:AB
[Enlace] Paquete con CHK=2014 enviado exitosamente a 1D:77:AB
[Red] Paquete entregado exitosamente al nodo 156.078
[Transporte] Enviando el paquete: [112.034->156.078]2:1:a\x00\x00\x00\x00\x00\x00\x00
[Red] Enrutando paquete desde 112.034 hacia 156.078 mediante el siguiente salto 120.100
[Enlace] Transmitiendo paquete desde AA:11:22 hacia el nodo 120.100 con MAC B3:14:EE
[Enlace] Error en la transmisión. Paquete enviado: CHK=1309. Paquete recibido por B3:14:EE: CHK=1700. Retransmitiendo...
[Enlace] Paquete con CHK=1309 enviado exitosamente a B3:14:EE
[Red] Enrutando paquete desde 120.100 hacia 156.078 mediante el siguiente salto 135.240
[Enlace] Transmitiendo paquete desde B3:14:EE hacia el nodo 135.240 con MAC C2:A5:46
[Enlace] Paquete con CHK=1309 enviado exitosamente a C2:A5:46
[Red] Enrutando paquete desde 135.240 hacia 156.078 mediante el siguiente salto 156.078
[Enlace] Transmitiendo paquete desde C2:A5:46 hacia el nodo 156.078 con MAC 1D:77:AB
[Enlace] Paquete con CHK=1309 enviado exitosamente a 1D:77:AB
[Red] Paquete entregado exitosamente al nodo 156.078
```

**Explicación:** `abcdefgh` llena el primer segmento, por lo que se numera como
`1` y se marca con `0`: todavía quedan datos por enviar. El carácter restante,
`a`, forma el segundo segmento; se rellena con siete `\x00`, se numera como `2`
y se marca con `1`.

### Capa de Aplicación

Esta es la capa que maneja los datos del usuario. Su objetivo es preparar,
comprimir y/o encriptar la información para ser enviada según las necesidades
de la aplicación; en este caso, la aplicación de mensajería DDChat.

Se te entregará como input un string con el nombre de un archivo que representa
un chat en DDChat y una clave numérica de cifrado correspondiente a ese chat.

Un archivo de chat tiene el formato:

```text
Nombre 1:Mensaje 1
Nombre 2:Mensaje 2
...
Nombre k:Mensaje k
```

DDChat funciona *peer to peer*. Esto quiere decir que cada mensaje debe ser
enviado directamente a todos los integrantes del chat.

Tu misión es enviar todos los mensajes por Internet. Para ello, debes realizar
lo siguiente:

1. Obtener todos los integrantes del chat. Cada integrante habla al menos una
   vez y siempre habrá al menos dos integrantes.
2. Por cada mensaje, extraer remitente y mensaje:

   1. Encriptar el mensaje cifrando cada carácter con XOR (Explicacion de XOR más abajo). En Python se realiza
      de esta manera:

      ```py
      caracter_cifrado = chr(ord(caracter) ^ clave)
      ```

      donde `clave` es un entero.

   2. Enviar el mensaje encriptado desde el remitente a todos los demás
      integrantes. Para ello, debes imprimir:

      ```text
      [Aplicación] Enviando mensaje -mensaje- de nombre_remitente hasta nombre_destinatario
      ```

      y usar la función
      `enviar_mensaje(IP_origen, IP_destino, mensaje_encriptado)`. Para obtener
      las IP de los integrantes, debes usar el archivo `direcciones.csv`.
      Recuerda llamar a la función una vez por cada otro integrante del grupo.

**Nota:** Tanto los mensajes como el orden en que un mensaje se envía a los
demás integrantes deben ser los mismos que aparecen en el chat.

`direcciones.csv` tiene el siguiente formato:

```csv
nombre,IP,MAC
Ana,112.034,AA:11:22
Router_DCC,120.100,B3:14:EE
Router_Andes,135.240,C2:A5:46
Bruno,156.078,1D:77:AB
```

#### Explicación del cifrado XOR

El cifrado XOR es un método sencillo de encriptación que aplica la operación
XOR (`^`) entre el valor de un carácter y la clave.

XOR (`^`) es la operación «o exclusiva»:
`0 ^ 0 = 0`, `0 ^ 1 = 1`, `1 ^ 0 = 1` y `1 ^ 1 = 0`.

Ejemplo del cifrado:

```text
ord('H') -> 72  -> 01001000
clave    -> 42  -> 00101010
XOR             -> 01100010 -> 98, chr(98) -> 'b'
```

En Python se usa `ord(caracter)` y `chr(valor)` para obtener el valor numérico
de un carácter y viceversa.

Una propiedad útil de este método es que el mensaje se puede recuperar al
aplicar la misma operación por segunda vez:

```text
'H' XOR 42 -> 'b'
'b' XOR 42 -> 'H'
```


#### Ejemplo
Considera el archivo `chat_ejemplo.txt`:

```text
Ana:A
Bruno:B
Ana:C
Camila:ABC
````

Y las siguientes direcciones:

```csv
nombre,IP,MAC
Ana,112.034,AA:11:22
Bruno,156.078,1D:77:AB
Camila,180.010,4F:22:C1
```

#### Input

```text
chat_ejemplo.txt
1
```

#### Output

Las siguientes son las líneas impresas directamente por la capa de aplicación.
Después de cada una, se llama a `enviar_mensaje`.

```text
[Aplicación] Enviando mensaje -A- de Ana hasta Bruno
[Aplicación] Enviando mensaje -A- de Ana hasta Camila
[Aplicación] Enviando mensaje -B- de Bruno hasta Ana
[Aplicación] Enviando mensaje -B- de Bruno hasta Camila
[Aplicación] Enviando mensaje -C- de Ana hasta Bruno
[Aplicación] Enviando mensaje -C- de Ana hasta Camila
[Aplicación] Enviando mensaje -ABC- de Camila hasta Ana
[Aplicación] Enviando mensaje -ABC- de Camila hasta Bruno
```

Las llamadas correspondientes son:

```py
enviar_mensaje("112.034", "156.078", "@")
enviar_mensaje("112.034", "180.010", "@")

enviar_mensaje("156.078", "112.034", "C")
enviar_mensaje("156.078", "180.010", "C")

enviar_mensaje("112.034", "156.078", "B")
enviar_mensaje("112.034", "180.010", "B")

enviar_mensaje("180.010", "112.034", "@CB")
enviar_mensaje("180.010", "156.078", "@CB")
```

**Explicación:** Los integrantes se obtienen en el orden de su primera
aparición: Ana, Bruno y Camila. Cada mensaje se procesa respetando el orden del
archivo. Por ejemplo, aunque Ana ya había enviado `A`, su mensaje `C` se envía
después de los dos envíos de Bruno. 

Con la clave `1`, los carácteres `A`, `B` y `C` se cifran como `@`, `C`, y `B`, respectivamente.



## NOTAS

- En estricto rigor, la capa de transporte funciona en cada nodo, revisando si
  el paquete le corresponde o si debe enrutarlo cuando el destinatario sea
  otro. Por simplificación, acá se implementó como una única función que genera
  la ruta. El funcionamiento anterior podría ser interesante de considerar si
  se desea hacer cada nodo como una instancia de una clase `Nodo`, la cual
  tendría métodos de las capas de enlace y de red. Además, en vez de simples
  archivos de datos, elementos como las direcciones, los usuarios y la lista de
  nodos vecinos pueden formar parte de los atributos de la clase.

- Para este ejercicio solo está implementada la lógica de envío. Sin embargo,
  se puede extender bastante si se agrega la lógica de recepción. Por ejemplo,
  si se desea reconstruir un chat a partir de un mensaje:

  - La capa de enlace debe extraer un paquete de un string con formato
    `'...wef2<INICIO>{paquete}<FIN>3ibnod1...'` y comprobar el checksum.
  - La capa de red puede comprobar si el nodo es destinatario o no y reenrutar
    el paquete en caso de que sea necesario. Este caso se beneficiaría más de
    una estructura de clases como la nombrada anteriormente.
  - La capa de transporte puede recibir paquetes desordenados y armar el
    mensaje encriptado.
  - La capa de aplicación puede desencriptar los mensajes y reconstruir el
    chat.

- Si se implementa una lógica de clases para los nodos, la comunicación puede
  ser entre las instancias. Los métodos de envío de un nodo pueden llamar a los
  métodos de recepción del siguiente. Sin embargo, se pueden implementar
  funciones intermedias que generen errores de checksum, paquetes desordenados
  y extraviados, que deban ser solicitados nuevamente, etc.

- En la encriptación se utilizó XOR porque es sencillo de implementar. Sin
  embargo, se puede cambiar por otro método menos técnico y con mayor énfasis
  en programación. Además, este método puede producir caracteres hexadecimales
  y caracteres como `[,;:>`. Aunque esto no genera impedimentos por ahora, si
  se desea implementar la lógica de reconstrucción, dichos caracteres pueden
  generar problemas al separar los datos del string.