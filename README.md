# Seguidor de Linha, Obstáculo e Sala de Resgate — LEGO SPIKE Prime

Firmware em **MicroPython (SPIKE App 3.x)** para robótica autônoma na plataforma **LEGO Education SPIKE Prime**, integrando seguimento de linha com controle proporcional, leitura de marcadores de cor (`RGBI`), desvio de obstáculos e entrada/varredura na sala de resgate.

---

## Configuração de Hardware e Portas

| Dispositivo | Porta | Detalhes |
| :--- | :--- | :--- |
| **Motor Esquerdo** | `port.A` | Montagem invertida (`-vel_esq` em `mover()`) |
| **Motor Direito** | `port.B` | Direção padrão (`+vel_dir` em `mover()`) |
| **Sensor de Cor Esquerdo** | `port.C` | Reflexão de luz, detecção de cor e leitura `RGBI` |
| **Sensor de Cor Direito** | `port.D` | Reflexão de luz, detecção de cor e leitura `RGBI` |
| **Sensor Ultrassônico** | `port.F` | Detecção frontal, escaneamento lateral e distância de parede |

---

## Arquitetura e Comportamento

### 1. Seguidor de Linha (`seguir_linha`)
* **Reta com Controle Proporcional (`P`):** Calcula o erro normalizado entre os sensores `C` e `D`, aplica zona morta (`-0.02 < erro < 0.02`), multiplica pelo ganho `KP` (`6.0`) e limita a correção a `30%` de `VEL_BASE`.
* **Curvas de Linha:** Alterna entre recuo suave (`-VEL_RE`) na roda interna e aceleração (`+VEL_ACELERA`) na externa até o sensor alinhar novamente.
* **Cruzamento / Faixa Dupla (`PRETO + PRETO`):** Quando ambos os sensores leem reflexão abaixo de `LIMIAR_PRETO_DUPLO`, o robô mantém trajetória reta.

### 2. Decisões por Cor (`VERDE`, `VERMELHO` e `PRATA`)
* **Preto seguido de Verde:** Se houver detecção recente de preto/baixa reflexão dentro de `JANELA_PRETO_VERDE_CICLOS`, ignora a curva e passa reto (`passar_reto_pelo_verde`).
* **Verde em Um Sensor:** Avança `DIST_AVANCO_CM` (`20 cm`) e realiza pivô de 90° (`curva`) até encontrar a linha preta no lado correspondente (`C` = esquerda, `D` = direita).
* **Verde nos Dois Sensores:** Executa giro de 180° (`girar_180`) e ativa um bloqueio temporário (`BLOQUEIO_VERDE_CICLOS`) para evitar reativação imediata.
* **Vermelho nos Dois Sensores:** Aciona `parada_total()`, interrompendo definitivamente a execução.
* **Prata (Opcional — `USAR_PRATA`):** Verifica intensidade e equilíbrio entre os canais `R`, `G` e `B` (`ler_rgbi`) por `PRATA_CICLOS_CONFIRMA` ciclos para identificar a entrada da sala de resgate.

### 3. Alvo Frontal: Obstáculo vs. Sala de Resgate (`escanear_laterais`)
Quando o sensor ultrassônico (`port.F`) detecta um objeto abaixo de `DIST_MINIMA_MM` (`50 mm`), o robô realiza uma varredura contínua (**90° direita → 180° esquerda → 90° direita**) comparando as distâncias laterais com `DIST_LATERAL_MM` (`400 mm`):
* **Obstáculo (`'obstaculo'`):** Sem paredes laterais detectadas; executa a rotina `desviar()` com 4 giros e andadas temporizadas, espelhadas automaticamente conforme `DESVIO_LADO` (`1` = direita, `2` = esquerda).
* **Sala de Resgate (`'sala'`):** Parede lateral identificada; alinha na direção encontrada (`'dir'`, `'esq'` ou `'frente'`), avança até `DIST_PAREDE_MM` (`150 mm`) via `andar_ate_parede()` e executa giros de 90° dentro da área (`entrar_sala_resgate`).

---

## Principais Parâmetros de Ajuste

* **Direção do Desvio:** `DESVIO_LADO` (`1` para direita, `2` para esquerda).
* **Velocidades:** `VEL_BASE`, `KP`, `VEL_RE`, `VEL_ACELERA`, `VEL_AVANCO`, `VEL_GIRO` e `VEL_RESGATE`.
* **Limiares de Sensores:** `LIMIAR_LINHA`, `LIMIAR_PRETO_DUPLO`, `LIMIAR_PRETO`, `DIST_MINIMA_MM`, `DIST_LATERAL_MM` e `DIST_PAREDE_MM`.
* **Temporização:** `SEG_GIRO_1..4`, `SEG_ANDA_1..4`, `SEG_SCAN`, `SEG_ENTRAR_RESGATE`, `REPETIR_GIROS` e `PARAR_NO_RESGATE`.
