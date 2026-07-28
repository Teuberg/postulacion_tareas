from random import random, randint, seed

n_envio = 1 

def transmitir(MAC_nodo, MAC_vecino, paquete):
    global n_envio
    seed(paquete+str(n_envio))
    n_envio += 1

    paquete = paquete.replace('<INICIO>', '').replace('<FIN>', '')

    checksum_paquete = 0
    for char in paquete:
        checksum_paquete+=ord(char)

    
    if random() > 0.5:
        return checksum_paquete + randint(1,500)
    else:
        return checksum_paquete