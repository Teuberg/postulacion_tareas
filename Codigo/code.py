from DCComunicaciones import transmitir


# [Enlace]

def enviar_localmente(MAC_nodo, IP_vecino, paquete):
    
    checksum_paquete = 0
    for char in paquete:
        checksum_paquete+=ord(char)

    with open('redes_locales.csv') as archivo:
        for line in archivo.readlines():
            MAC_nodo_actual, IP_vecino_actual, MAC_vecino = line.strip().split(',')
            if MAC_nodo == MAC_nodo_actual and IP_vecino == IP_vecino_actual:
                break
    
    print(f'[Enlace] Transmitiendo paquete desde {MAC_nodo} hacia el nodo {IP_vecino} con MAC {MAC_vecino}')
    while checksum_recibido := transmitir(MAC_nodo, MAC_vecino, paquete) != checksum_paquete:
        print(f'[Enlace] Error en la transmision. Paquete enviado: CHK={checksum_paquete}. Paquete recbido por {MAC_vecino}: CHK={checksum_recibido}. Retransmitiendo...')
    print(f'[Enlace] Paquete con CHK={checksum_paquete} enviado exitósamente a {MAC_vecino}')


# [Red]

def enviar_paquete(IP_actual, IP_destino, paquete):
    if IP_actual != IP_destino:
        with open('tabla_enrutamiento.csv') as archivo:
            for line in archivo.readlines():
                IP_actual_temp, IP_destino_temp, IP_siguiente_salto = line.strip().split(',')
                if IP_actual == IP_actual_temp and IP_destino == IP_destino_temp:
                    break

        with open('direcciones.csv') as archivo:
            for line in archivo.readlines():
                _, IP, MAC = line.strip().split(',')
                if IP_actual == IP:
                    break

        enviar_localmente(MAC, IP_siguiente_salto, paquete)
        print(f'[Red] Enrutando paquete desde {IP_actual} hacia {IP_destino} mediante el siguiente salto {IP_siguiente_salto}') 
        
        enviar_paquete(IP_siguiente_salto, IP_destino, paquete)

    else:
        print(f'[Red] Paquete entregado exitosamente al nodo {IP_destino}')

# [Transporte]

def enviar_mensaje(IP_origen, IP_destino, mensaje_encriptado):
    n_segmento = 1
    segmento_final = 0

    while not segmento_final:
        if len(mensaje_encriptado)>8*n_segmento:
            segmento=mensaje_encriptado[8*(n_segmento-1):8*n_segmento]
        else:
            segmento_final = 1
            segmento = mensaje_encriptado[8*n_segmento:]+'\x00'*(8-len(mensaje_encriptado[8*n_segmento:]))

        paquete = f'[{IP_origen}->{IP_destino}]{n_segmento}:{segmento_final}:{segmento}' 
        print(f'[Transporte] Enviando el paquete: {paquete}')
        enviar_paquete(IP_origen, IP_destino, paquete)

# [Aplicacion]

chat = input()
clave = int(input())

integrantes = []
mensajes = []
with open(chat) as chat:
    for line in chat.readlines():
        mensaje = line.strip().split(':')
        mensajes.append(mensaje)
        if mensaje[0] not in integrantes:
            integrantes.append(mensaje[0])

for remitente, mensaje in mensajes:
    mensaje_encriptado = ''
    for caracter in mensaje:
        mensaje_encriptado += chr(ord(caracter) ^ clave)

    with open('direcciones.csv') as archivo:
        for line in archivo.readlines():
            nombre, IP, _ = line.strip().split(',')
            if nombre == remitente:
                IP_origen = IP
                break

    for integrante in integrantes:
        if remitente != integrante:
            with open('direcciones.csv') as archivo:
                for line in archivo.readlines():
                    nombre, IP, _ = line.strip().split(',')
                    if nombre == integrante:
                        IP_destino = IP
                        break
            print(f'[Aplicacion] Enviando mensaje -{mensaje}- de {remitente} hasta {integrante}')
            enviar_mensaje(IP_origen, IP_destino, mensaje_encriptado)

