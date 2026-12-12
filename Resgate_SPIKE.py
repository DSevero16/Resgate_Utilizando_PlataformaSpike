from hub import port
import motor
import color_sensor
import color
import distance_sensor
import runloop

# ============================================================
# SEGUIDOR + OBSTACULO + SALA DE RESGATE - SPIKE APP 3.x
#
# Motores: A = esquerdo (invertido) | B = direito
# Sensores de cor: C = esquerdo | D = direito
# Sensor de distancia: F (ultrassom)
#
# --- LINHA ---
# PRETO + PRETO -> anda reto pra frente
# PRETO e depois VERDE -> passa reto
# VERDE em C -> curva 90 esquerda
# VERDE em D -> curva 90 direita
# VERDE nos 2 -> giro 180
# VERMELHO nos 2 -> STOP definitivo
#
# --- ALVO NA FRENTE (ultrassom F) ---
# giro continuo: 90 DIREITA -> mede
#                180 ESQUERDA -> mede
#                90 DIREITA -> volta pra frente
#
#NADA nos dois lados-> OBSTACULO -> desvio do lado escolhido
#ALGO em um dos lados -> SALA DE RESGATE -> entra e gira 90 em 90
#
# NAO TEM RE: o robo nunca anda pra tras.
# ============================================================


# ============================================================
# 1) >>>>> ESCOLHA O LADO DO DESVIO AQUI <<<<<
#
#    DESVIO_LADO = 1->desvia pela DIREITA
#    DESVIO_LADO = 2->desvia pela ESQUERDA
#
#So muda esse numero. O resto se ajusta sozinho.
# ============================================================
DESVIO_LADO = 1


# ------------------------------------------------------------
# 2) PORTAS
# ------------------------------------------------------------
MOTOR_ESQ = port.A    # motor esquerdo (montado invertido)
MOTOR_DIR = port.B    # motor direito
SENSOR_ESQ = port.C    # sensor esquerdo
SENSOR_DIR = port.D    # sensor direito
SENSOR_DIST = port.F# sensor de distancia (ultrassom)


# ------------------------------------------------------------
# 3) VELOCIDADES
# ------------------------------------------------------------
VEL_BASE = 250        # velocidade base da reta (graus/segundo)
KP = 6.0            # ganho do P (correcao fina da reta)

VEL_RE = 300        # roda que da re na curva
VEL_ACELERA = 500    # roda que acelera na curva

VEL_AVANCO = 230    # velocidade das andadas
VEL_GIRO = 330        # velocidade dos pivos


# ------------------------------------------------------------
# 4) LIMIARES DE LUZ
# ------------------------------------------------------------
LIMIAR_LINHA = 50        # abaixo disso = sensor vendo a linha (vira)
LIMIAR_PRETO_DUPLO = 30# abaixo disso = preto de verdade (faixa preta)
LIMIAR_PRETO = 22        # preto usado na manobra do verde


# ------------------------------------------------------------
# 5) MANOBRA DO VERDE (CURVA DE 90)
# ------------------------------------------------------------
DIST_AVANCO_CM = 20    # avanco reto antes de girar
DIAM_RODA_CM = 5.6    # roda padrao do SPIKE Prime
TEMPO_GIRO_MS = 1500# duracao maxima do pivo do verde
PAUSA_MS = 300        # pausa entre os passos


# ------------------------------------------------------------
# 6) DOIS VERDES / DOIS VERMELHOS
# ------------------------------------------------------------
JANELA_MS = 150            # janela para juntar a leitura de C + D
TEMPO_180_MS = 2600        # duracao do giro de 180
BLOQUEIO_VERDE_CICLOS = 150# ignora verde por 1,5 s apos o 180
INTERVALO_PARADO_MS = 200    # ciclo da parada total


# ------------------------------------------------------------
# 7) PRETO/VALOR BAIXO E DEPOIS VERDE = SEGUE RETO
# ------------------------------------------------------------
JANELA_PRETO_VERDE_CICLOS = 20# ciclos depois do preto em que verde = reto
TEMPO_PASSAR_RETO_MS = 1500    # tempo maximo passando reto pelo verde
TEMPO_SAIDA_VERDE_MS = 300    # reto extra depois de sair do verde


# ------------------------------------------------------------
# 8) LOG
# ------------------------------------------------------------
INTERVALO_LOG = 50    # a cada 50 ciclos imprime C e D na reta


# ------------------------------------------------------------
# 9) DESVIO DE OBSTACULO - TEMPOS EM SEGUNDOS
# ------------------------------------------------------------
SEG_PAUSA = 0.3        # pausa entre as etapas (fora do desvio)

# ---- os 4 giros (segundos) ----
SEG_GIRO_1 = 1.3        # GIRO 1: sai da pista pro lado escolhido
SEG_GIRO_2 = 1.3        # GIRO 2: alinha pra frente
SEG_GIRO_3 = 1.3        # GIRO 3: aponta de volta pra pista
SEG_GIRO_4 = 1.3        # GIRO 4: alinha na direcao final

# ---- as 4 andadas (segundos) ----
SEG_ANDA_1 = 3.0        # ANDA 1: pra fora
SEG_ANDA_2 = 4.7        # ANDA 2: pra frente (passa do obstaculo)
SEG_ANDA_3 = 3.0        # ANDA 3: volta pra pista
SEG_ANDA_4 = 0.0        # ANDA 4: opcional (0 = nao anda)


# ------------------------------------------------------------
# 10) SENSOR DE DISTANCIA
# ------------------------------------------------------------
DIST_MINIMA_MM = 50            # alvo na frente mais perto que isso (mm)
INTERVALO_DISTANCIA_CICLOS = 5# le o sensor F a cada 5 ciclos
BLOQUEIO_DESVIO_CICLOS = 100    # ignora o F por ~1 s apos a manobra
PARAR_NO_FINAL = False        # no seguidor TEM que ser False


# ------------------------------------------------------------
# 11) SALA DE RESGATE
# ------------------------------------------------------------
# ---- escaneamento das laterais (giro continuo) ----
DIST_LATERAL_MM = 400    # parede lateral mais perto que isso = SALA
SEG_SCAN = 1.3            # segundos de cada 90 graus do escaneamento

# ---- entrada na sala ----
DIST_PAREDE_MM = 150    # parede do fundo (ultrassom)
SEG_ENTRAR_RESGATE = 6.0# tempo maximo de entrada (segundos)
VEL_RESGATE = 200        # velocidade de entrada

# ---- giros de 90 dentro da sala ----
SEG_GIRO_RESGATE = 1.3    # segundos de cada giro de 90
LADO_GIRO_RESGATE = +1    # +1 = direita | -1 = esquerda
GIROS_RESGATE = 4        # quantos giros (se nao repetir)
REPETIR_GIROS = True    # True = fica girando pra sempre
PARAR_NO_RESGATE = False# True = para depois dos giros

# ---- prata pelo sensor de cor (opcional) ----
USAR_PRATA = False        # True = tambem entra na sala se ver prata
PRATA_INT_MIN = 1000
PRATA_INT_MAX = 1024
PRATA_TOLERANCIA_PCT = 0.06
PRATA_CICLOS_CONFIRMA = 40

                                   
# ------------------------------------------------------------
# 12) VALORES CALCULADOS (nao mexer)
# ------------------------------------------------------------
VEL_CM_SEG = (VEL_AVANCO / 360.0) * 3.14159 * DIAM_RODA_CM
AVANCO_MS = int(DIST_AVANCO_CM / VEL_CM_SEG * 1000)

# ---- 1 = DIREITA | 2 = ESQUERDA ----
if DESVIO_LADO == 2:
    LADO_DESVIO = -1
else:
    LADO_DESVIO = +1

# ---- os 4 giros saem todos do LADO_DESVIO ----
LADO_GIRO_1 = LADO_DESVIO    # abre pro lado escolhido
LADO_GIRO_2 = -LADO_DESVIO    # fecha, alinhando pra frente
LADO_GIRO_3 = -LADO_DESVIO    # fecha, apontando pra pista
LADO_GIRO_4 = LADO_DESVIO    # abre, alinhando no final


# ------------------------------------------------------------
# 13) ESTADO
# ------------------------------------------------------------
modo = 0                    # 0 = reto | -1 = esquerda | +1 = direita
bloqueio_verde = 0        # ciclos em que o verde e ignorado
ciclos_desde_preto = 999    # ciclos desde que viu preto/valor baixo
ciclos_log = 0            # so para o log periodico
luz_e_anterior = 100        # leitura anterior do C
luz_d_anterior = 100        # leitura anterior do D
em_preto_duplo = False    # so para nao repetir o print

bloqueio_desvio = 0        # ciclos em que o sensor F e ignorado
ciclos_distancia = 0        # contador para ler o F de vez em quando

resgate_feito = False    # ja entrou na sala de resgate?
ciclos_prata = 0            # ciclos seguidos vendo prata
em_prata = False            # so para imprimir 1 vez


# ============================================================
# FUNCOES BASICAS
# ============================================================

def limitar(v):
    return max(-1000, min(1000, int(v)))


def mover(vel_esq, vel_dir):
    """vel positiva = roda pra FRENTE | vel negativa = roda pra TRAS."""
    vel_esq = limitar(vel_esq)
    vel_dir = limitar(vel_dir)
    motor.run(MOTOR_ESQ, -vel_esq)# A e invertido no robo
    motor.run(MOTOR_DIR, vel_dir)


def parar():
    motor.stop(MOTOR_ESQ)
    motor.stop(MOTOR_DIR)


def vendo_verde(porta_sensor):
    return color_sensor.color(porta_sensor) == color.GREEN


def vendo_vermelho(porta_sensor):
    return color_sensor.color(porta_sensor) == color.RED


def vendo_preto(porta_sensor):
    # preto de verdade: reflexao baixa e nao e verde
    if color_sensor.color(porta_sensor) == color.GREEN:
        return False
    return color_sensor.reflection(porta_sensor) < LIMIAR_PRETO


def ler_rgbi(porta_sensor):
    """Le (R, G, B, Intensidade). None = falhou."""
    try:
        r, g, b, i = color_sensor.rgbi(porta_sensor)
        return r, g, b, i
    except Exception:
        return None


def vendo_prata(porta_sensor):
    """PRATA = intensidade alta e R, G, B quase iguais."""
    if not USAR_PRATA:
        return False

    cor = color_sensor.color(porta_sensor)

    if cor == color.GREEN or cor == color.RED or cor == color.BLACK:
        return False

    dados = ler_rgbi(porta_sensor)
    if dados is None:
        return False

    r, g, b, i = dados

    if i < PRATA_INT_MIN or i > PRATA_INT_MAX:
        return False

    maior = max(r, g, b)
    if maior <= 0:
        return False

    menor = min(r, g, b)
    if (maior - menor) > maior * PRATA_TOLERANCIA_PCT:
        return False

    return True


def seg(segundos):
    """Converte segundos em milissegundos (para o sleep)."""
    return int(segundos * 1000)


def distancia_mm():
    """Distancia em mm. -1 = nada detectado (longe demais)."""
    return distance_sensor.distance(SENSOR_DIST)


def perto(mm_maximo):
    """True se o ultrassom ve algo mais perto que mm_maximo."""
    d = distancia_mm()
    return d >= 0 and d <= mm_maximo


def nome_lado(lado):
    return "DIREITA" if lado > 0 else "ESQUERDA"


# ============================================================
# SEGUIDOR DE LINHA
# ============================================================

def seguir_linha():
    global modo, ciclos_desde_preto, luz_e_anterior, luz_d_anterior
    global em_preto_duplo

    luz_e = color_sensor.reflection(SENSOR_ESQ)
    luz_d = color_sensor.reflection(SENSOR_DIR)
    cor_e = color_sensor.color(SENSOR_ESQ)
    cor_d = color_sensor.color(SENSOR_DIR)

    # ---- marca preto/valor baixo (regra do verde) ----
    if (cor_e != color.GREEN and (cor_e == color.BLACK or luz_e < LIMIAR_PRETO)) or \
    (cor_d != color.GREEN and (cor_d == color.BLACK or luz_d < LIMIAR_PRETO)):
        ciclos_desde_preto = 0
    elif ciclos_desde_preto < 999:
        ciclos_desde_preto += 1

    luz_e_anterior = luz_e
    luz_d_anterior = luz_d

    # ---- PRETO + PRETO: segue reto pra frente ----
    preto_e = luz_e < LIMIAR_PRETO_DUPLO and cor_e != color.GREEN and cor_e != color.RED
    preto_d = luz_d < LIMIAR_PRETO_DUPLO and cor_d != color.GREEN and cor_d != color.RED

    if preto_e and preto_d:
        if not em_preto_duplo:
            print("PRETO + PRETO -> segue reto pra frente | C:", luz_e, "D:", luz_d)
            em_preto_duplo = True
        modo = 0
        mover(VEL_BASE, VEL_BASE)
        return

    em_preto_duplo = False

    # ---- quem esta vendo a linha? ----
    viu_e = luz_e < LIMIAR_LINHA
    viu_d = luz_d < LIMIAR_LINHA

    # ---- decide o modo ----
    if modo == 0:
        if viu_e and not viu_d:
            modo = -1
            print("curva -> gira ESQUERDA (esq re / dir acelera)")
        elif viu_d and not viu_e:
            modo = 1
            print("curva -> gira DIREITA (dir re / esq acelera)")

    elif modo == -1:
        if not viu_e:                # C saiu de cima da linha -> alinhou
            modo = 0
            print("alinhou -> reto")

    else:
        if not viu_d:                # D saiu de cima da linha -> alinhou
            modo = 0
            print("alinhou -> reto")

    # ---- executa: NENHUMA RODA PARA ----
    if modo == -1:
        mover(-VEL_RE, +VEL_ACELERA)    # esquerda DA RE | direita ACELERA

    elif modo == 1:
        mover(+VEL_ACELERA, -VEL_RE)    # direita DA RE | esquerda ACELERA

    else:
        # ===== SEGUNDO PLANO: P corrigindo a reta =====
        erro = (luz_e - luz_d) / 100.0

        if -0.02 < erro < 0.02:    # zona morta (nao reage a ruido)
            erro = 0.0

        correcao = KP * erro * VEL_BASE

        limite = 0.30 * VEL_BASE    # no maximo 30% da base (correcao FINA)
        if correcao > limite:
            correcao = limite
        if correcao < -limite:
            correcao = -limite

        mover(VEL_BASE + correcao, VEL_BASE - correcao)


# ============================================================
# PRETO/VALOR BAIXO -> VERDE = SEGUE RETO
# ============================================================

async def passar_reto_pelo_verde():
    print("PRETO/VALOR BAIXO -> VERDE: segue reto (sem curva)")

    mover(VEL_BASE, VEL_BASE)

    decorrido = 0
    while decorrido < TEMPO_PASSAR_RETO_MS:
        if not (vendo_verde(SENSOR_ESQ) or vendo_verde(SENSOR_DIR)):
            break
        await runloop.sleep_ms(10)
        decorrido += 10

    mover(VEL_BASE, VEL_BASE)
    await runloop.sleep_ms(TEMPO_SAIDA_VERDE_MS)

    print("Passou reto pelo verde -> voltando ao seguidor")


# ============================================================
# GIROS DO VERDE
# ============================================================

async def girar_ate_preto(porta_sensor, direcao, tempo_ms):
    mover(direcao * VEL_GIRO, -direcao * VEL_GIRO)

    saiu_do_preto = not vendo_preto(porta_sensor)
    decorrido = 0

    while decorrido < tempo_ms:
        if not saiu_do_preto:
            if not vendo_preto(porta_sensor):
                saiu_do_preto = True
        elif vendo_preto(porta_sensor):
            print("Preto encontrado em", decorrido, "ms")
            break

        await runloop.sleep_ms(10)
        decorrido += 10

    parar()


async def girar_180(direcao):
    print("Girando 180 graus")
    mover(direcao * VEL_GIRO, -direcao * VEL_GIRO)
    await runloop.sleep_ms(TEMPO_180_MS)
    parar()


# ============================================================
# DOIS VERDES / DOIS VERMELHOS
# ============================================================

async def dois_verdes():
    viu_e = vendo_verde(SENSOR_ESQ)
    viu_d = vendo_verde(SENSOR_DIR)

    if viu_e and viu_d:
        return True

    decorrido = 0
    while decorrido < JANELA_MS:
        await runloop.sleep_ms(10)
        decorrido += 10

        if vendo_verde(SENSOR_ESQ):
            viu_e = True
        if vendo_verde(SENSOR_DIR):
            viu_d = True
        if viu_e and viu_d:
            return True

    return False


async def dois_vermelhos():
    viu_e = vendo_vermelho(SENSOR_ESQ)
    viu_d = vendo_vermelho(SENSOR_DIR)

    if viu_e and viu_d:
        return True

    decorrido = 0
    while decorrido < JANELA_MS:
        await runloop.sleep_ms(10)
        decorrido += 10

        if vendo_vermelho(SENSOR_ESQ):
            viu_e = True
        if vendo_vermelho(SENSOR_DIR):
            viu_d = True
        if viu_e and viu_d:
            return True

    return False


async def parada_total():
    print("VERMELHO NOS DOIS -> STOP DEFINITIVO")
    parar()

    while True:
        parar()
        await runloop.sleep_ms(INTERVALO_PARADO_MS)


# ============================================================
# MANOBRA DO VERDE
# ============================================================

async def curva(lado):
    global modo

    print("PASSO 0: parando no verde")
    parar()
    await runloop.sleep_ms(PAUSA_MS)

    print("PASSO 1: avancando", DIST_AVANCO_CM, "cm")
    mover(VEL_AVANCO, VEL_AVANCO)
    await runloop.sleep_ms(AVANCO_MS)
    parar()
    await runloop.sleep_ms(PAUSA_MS)

    if lado == 'dir':
        print("PASSO 2: pivo 90 graus a direita")
        sensor_gatilho = SENSOR_DIR
        await girar_ate_preto(SENSOR_DIR, +1, TEMPO_GIRO_MS)
    else:
        print("PASSO 2: pivo 90 graus a esquerda")
        sensor_gatilho = SENSOR_ESQ
        await girar_ate_preto(SENSOR_ESQ, -1, TEMPO_GIRO_MS)

    await runloop.sleep_ms(PAUSA_MS)

    print("PASSO 3: saindo da marca verde")
    for _ in range(100):
        if not vendo_verde(sensor_gatilho):
            break
        await runloop.sleep_ms(10)

    modo = 0
    print("Manobra concluida -> voltando ao seguidor")


# ============================================================
# MOVIMENTOS BASE
# ============================================================

async def girar(direcao, segundos):
    """Gira no eixo. direcao +1 = direita | -1 = esquerda."""
    mover(direcao * VEL_GIRO, -direcao * VEL_GIRO)
    await runloop.sleep_ms(seg(segundos))
    parar()


async def andar(segundos):
    """Anda reto pra frente por N segundos. (sem re)"""
    if segundos <= 0:
        return
    mover(VEL_AVANCO, VEL_AVANCO)
    await runloop.sleep_ms(seg(segundos))
    parar()


async def andar_ate_parede(seg_max, dist_parede_mm):
    """Anda reto ate o ultrassom ver a parede.
    True = chegou | False = estourou o tempo."""
    limite = seg(seg_max)
    decorrido = 0

    mover(VEL_RESGATE, VEL_RESGATE)

    while decorrido < limite:
        d = distancia_mm()

        if d >= 0 and d <= dist_parede_mm:
            parar()
            print("parede a", d, "mm em", decorrido, "ms")
            return True

        await runloop.sleep_ms(20)
        decorrido += 20

    parar()
    print("sem parede em", seg_max, "s (parou no tempo)")
    return False


# ============================================================
# ESCANEAMENTO DAS LATERAIS (GIRO CONTINUO)
# ============================================================
# 90 DIREITA-> mede
# 180 ESQUERDA -> mede(sem parar)
# 90 DIREITA-> volta pra frente(sem parar)
#
# Retorna:
#('obstaculo', None)-> nada nos dois lados
#('sala', 'dir')    -> tem algo so na direita
#('sala', 'esq')    -> tem algo so na esquerda
#('sala', 'frente')-> tem algo nos dois lados
# ============================================================

async def escanear_laterais():
    print(">>> ESCANEANDO (giro continuo, sem parar)")

    parar()
    await runloop.sleep_ms(seg(SEG_PAUSA))

    # ==============================================
    # TRECHO 1: 90 graus PRA DIREITA
    # ==============================================
    mover(+VEL_GIRO, -VEL_GIRO)
    await runloop.sleep_ms(seg(SEG_SCAN))

    d_dir = distancia_mm()
    print("lado DIREITO:", d_dir, "mm")

    # ==============================================
    # TRECHO 2: 180 graus PRA ESQUERDA (sem parar)
    # ==============================================
    mover(-VEL_GIRO, +VEL_GIRO)
    await runloop.sleep_ms(seg(SEG_SCAN * 2))

    d_esq = distancia_mm()
    print("lado ESQUERDO:", d_esq, "mm")

    # ==============================================
    # TRECHO 3: 90 graus PRA DIREITA (volta pra frente)
    # ==============================================
    mover(+VEL_GIRO, -VEL_GIRO)
    await runloop.sleep_ms(seg(SEG_SCAN))

    parar()
    print("escaneamento concluido -> de frente pra pista")

    # ==============================================
    # DECIDE
    # ==============================================
    achou_dir = (d_dir >= 0 and d_dir <= DIST_LATERAL_MM)
    achou_esq = (d_esq >= 0 and d_esq <= DIST_LATERAL_MM)

    if achou_dir and achou_esq:
        print(">>> OS DOIS LADOS -> SALA DE RESGATE")
        return 'sala', 'frente'

    if achou_dir:
        print(">>> SO A DIREITA -> SALA DE RESGATE")
        return 'sala', 'dir'

    if achou_esq:
        print(">>> SO A ESQUERDA -> SALA DE RESGATE")
        return 'sala', 'esq'

    print(">>> NADA NOS LADOS -> OBSTACULO")
    return 'obstaculo', None


# ============================================================
# SALA DE RESGATE - ENTRAR E GIRAR 90 EM 90
# ============================================================

async def entrar_sala_resgate(lado):
    print("=====================================")
    print("SALA DE RESGATE | lado:", lado)
    print("=====================================")

    parar()
    await runloop.sleep_ms(seg(SEG_PAUSA))

    # ---- vira pro lado que achou a sala ----
    if lado == 'dir':
        print("virando 90 DIREITA pra entrar")
        await girar(+1, SEG_SCAN)
        await runloop.sleep_ms(seg(SEG_PAUSA))

    elif lado == 'esq':
        print("virando 90 ESQUERDA pra entrar")
        await girar(-1, SEG_SCAN)
        await runloop.sleep_ms(seg(SEG_PAUSA))

    else:
        print("entrando RETO (sala na frente)")

    # ---- anda ate a parede do fundo ----
    print("entrando (max", SEG_ENTRAR_RESGATE, "s)")
    await andar_ate_parede(SEG_ENTRAR_RESGATE, DIST_PAREDE_MM)
    await runloop.sleep_ms(seg(SEG_PAUSA))

    # ---- gira 90 em 90 ----
    if REPETIR_GIROS:
        print("GIRANDO 90 graus SEM PARAR")
    else:
        print("GIRANDO 90 graus x", GIROS_RESGATE)

    volta = 0
    while True:
        volta += 1
        print("giro", volta, "->", nome_lado(LADO_GIRO_RESGATE))

        await girar(LADO_GIRO_RESGATE, SEG_GIRO_RESGATE)
        await runloop.sleep_ms(seg(SEG_PAUSA))

        if not REPETIR_GIROS and volta >= GIROS_RESGATE:
            break

    parar()
    print("--- FIM DOS GIROS NA SALA DE RESGATE ---")


# ============================================================
# MANOBRA DE DESVIO - UM LADO SO, ESCOLHIDO NO TOPO
# ============================================================
# DESVIO_LADO = 1 (DIREITA):
#GIRO 1 direita -> ANDA 1 -> GIRO 2 esquerda -> ANDA 2
#-> GIRO 3 esquerda -> ANDA 3 -> GIRO 4 direita -> ANDA 4
#
# DESVIO_LADO = 2 (ESQUERDA): tudo espelhado.
#
# Sem pausa entre as etapas: emenda uma na outra.
# ============================================================

async def desviar():
    print("=====================================")
    print("OBSTACULO a", distancia_mm(), "mm")
    print("DESVIANDO PELA", nome_lado(LADO_DESVIO))
    print("=====================================")

    parar()
    await runloop.sleep_ms(seg(SEG_PAUSA))

    # ---- GIRO 1: sai da pista pro lado escolhido ----
    print("GIRO 1:", SEG_GIRO_1, "s |", nome_lado(LADO_GIRO_1))
    await girar(LADO_GIRO_1, SEG_GIRO_1)

    # ---- ANDA 1: pra fora ----
    if SEG_ANDA_1 > 0:
        print("ANDA 1:", SEG_ANDA_1, "s")
        await andar(SEG_ANDA_1)

    # ---- GIRO 2: alinha pra frente ----
    print("GIRO 2:", SEG_GIRO_2, "s |", nome_lado(LADO_GIRO_2))
    await girar(LADO_GIRO_2, SEG_GIRO_2)

    # ---- ANDA 2: pra frente, passando do obstaculo ----
    if SEG_ANDA_2 > 0:
        print("ANDA 2:", SEG_ANDA_2, "s")
        await andar(SEG_ANDA_2)

    # ---- GIRO 3: aponta de volta pra pista ----
    print("GIRO 3:", SEG_GIRO_3, "s |", nome_lado(LADO_GIRO_3))
    await girar(LADO_GIRO_3, SEG_GIRO_3)

    # ---- ANDA 3: volta pra pista ----
    if SEG_ANDA_3 > 0:
        print("ANDA 3:", SEG_ANDA_3, "s")
        await andar(SEG_ANDA_3)

    # ---- GIRO 4: alinha na direcao final ----
    print("GIRO 4:", SEG_GIRO_4, "s |", nome_lado(LADO_GIRO_4))
    await girar(LADO_GIRO_4, SEG_GIRO_4)

    # ---- ANDA 4: opcional (0 = nao anda) ----
    if SEG_ANDA_4 > 0:
        print("ANDA 4:", SEG_ANDA_4, "s")
        await andar(SEG_ANDA_4)

    # ---- FIM ----
    parar()
    print("--- DESVIO CONCLUIDO -> VOLTANDO PRO SEGUIDOR ---")


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

async def main():
    global modo, bloqueio_verde, ciclos_log
    global bloqueio_desvio, ciclos_distancia
    global ciclos_desde_preto, em_preto_duplo
    global resgate_feito, ciclos_prata, em_prata

    print("SEGUIDOR + OBSTACULO + RESGATE - SPIKE APP 3.x")
    print("VEL_BASE:", VEL_BASE, "| KP:", KP)
    print("AVANCO_MS:", AVANCO_MS)
    print("Alvo na frente a menos de", DIST_MINIMA_MM, "mm")
    print("Lateral com algo a menos de", DIST_LATERAL_MM, "mm -> SALA")
    print("DESVIO_LADO:", DESVIO_LADO, "->", nome_lado(LADO_DESVIO))
    print("Prata pelo sensor de cor:", USAR_PRATA)
    print("-------------------------------------")

    while True:

        # ================================================
        # 0) ALVO NA FRENTE -> escaneia e decide
        # ================================================
        if bloqueio_desvio > 0:
            bloqueio_desvio -= 1

        else:
            ciclos_distancia += 1

            if ciclos_distancia >= INTERVALO_DISTANCIA_CICLOS:
                ciclos_distancia = 0
                d = distancia_mm()

                # d = -1 significa nada na frente
                if d >= 0 and d < DIST_MINIMA_MM:
                    print("")
                    print("ALVO NA FRENTE a", d, "mm")

                    tipo, lado = await escanear_laterais()

                    if tipo == 'sala':
                        resgate_feito = True
                        await entrar_sala_resgate(lado)

                        if PARAR_NO_RESGATE:
                            await parada_total()

                    else:
                        await desviar()

                        if PARAR_NO_FINAL:
                            await parada_total()

                    # volta pro seguidor do zero
                    modo = 0
                    em_preto_duplo = False
                    ciclos_desde_preto = 999
                    bloqueio_desvio = BLOQUEIO_DESVIO_CICLOS

                    await runloop.sleep_ms(10)
                    continue

        # ================================================
        # 1) VERMELHO NOS DOIS -> STOP
        # ================================================
        if vendo_vermelho(SENSOR_ESQ) or vendo_vermelho(SENSOR_DIR):
            if await dois_vermelhos():
                await parada_total()

        # ================================================
        # 2) VERDE
        # ================================================
        if bloqueio_verde > 0:
            bloqueio_verde -= 1

        elif vendo_verde(SENSOR_ESQ) or vendo_verde(SENSOR_DIR):

            # ---- PRETO/VALOR BAIXO -> VERDE = SEGUE RETO ----
            if ciclos_desde_preto <= JANELA_PRETO_VERDE_CICLOS:
                await passar_reto_pelo_verde()
                modo = 0
                await runloop.sleep_ms(10)
                continue

            if await dois_verdes():
                print("VERDE + VERDE -> giro de 180 graus")
                parar()
                await runloop.sleep_ms(PAUSA_MS)
                await girar_180(+1)        # +1 direita | -1 esquerda
                await runloop.sleep_ms(PAUSA_MS)
                bloqueio_verde = BLOQUEIO_VERDE_CICLOS

            elif vendo_verde(SENSOR_DIR):
                print("VERDE no D -> curva 90 graus a direita")
                await curva('dir')

            else:
                print("VERDE no C -> curva 90 graus a esquerda")
                await curva('esq')

            modo = 0
            await runloop.sleep_ms(10)
            continue

        # ================================================
        # 2.5) PRATA (opcional - USAR_PRATA = True)
        # ================================================
        if USAR_PRATA and not resgate_feito:

            p_e = vendo_prata(SENSOR_ESQ)
            p_d = vendo_prata(SENSOR_DIR)

            if p_e or p_d:
                ciclos_prata += 1
            else:
                ciclos_prata = 0

            if ciclos_prata >= PRATA_CICLOS_CONFIRMA:
                ciclos_prata = 0
                resgate_feito = True

                await entrar_sala_resgate('frente')

                if PARAR_NO_RESGATE:
                    await parada_total()

                modo = 0
                await runloop.sleep_ms(10)
                continue

        # ================================================
        # 3) SEGUE A LINHA
        # ================================================
        seguir_linha()

        # ---- log (so para calibrar) ----
        ciclos_log += 1
        if ciclos_log >= INTERVALO_LOG:
            ciclos_log = 0
            print("reta | C:", color_sensor.reflection(SENSOR_ESQ),
                "D:", color_sensor.reflection(SENSOR_DIR),
                "| modo:", modo)

        await runloop.sleep_ms(10)


runloop.run(main())