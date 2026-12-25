"""
ÁRBOL DE NAVIDAD 3D - ESTILO CARICATURA RETRO (MICKEY MOUSE)
Con tronco plano, regalos referencia imagen.jpg, letrero MERRY CHRISTMAS
ornamental, cita bíblica completa, animaciones por fases y música Last Night
"""

import math
import os
import random
import sys
import pygame

# ---------------- CONFIGURACIÓN ----------------

ANCHO, ALTO = 1040, 940
FPS = 60
NEGRO = (8, 8, 12)
TINTA = (12, 10, 14)
ROJO_CARTEL = (146, 22, 28)

T_ARBOL = 4.2
T_LUCES = 3.2
T_ADORNOS = 2.8
T_REGALOS = 2.2
T_DESTELLOS = 1.4

pygame.init()
try:
    pygame.mixer.init()
except Exception:
    pass

pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.RESIZABLE)
pygame.display.set_caption("Christmas Tree - Cartoon")
reloj = pygame.time.Clock()


# ---------------- FUNCIONES AUXILIARES ----------------

def limitar(valor, minimo, maximo):
    return max(minimo, min(maximo, valor))


def suavizar(t):
    t = limitar(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def progreso_fase(tiempo_anim, inicio, duracion):
    return suavizar((tiempo_anim - inicio) / max(0.001, duracion))


def rotar_y(x, y, z, angulo):
    ca = math.cos(angulo)
    sa = math.sin(angulo)
    return x * ca - z * sa, y, x * sa + z * ca


def proyectar(xr, y, zr, cx, cy, escala):
    persp = 1.0 / (1.0 + zr / 950.0)
    return cx + xr * persp * escala, cy + y * persp * escala, persp


# ---------------- MÚSICA ----------------

def cargar_musica():
    candidatos = [
        "last_night.mp3",
        "last_night.ogg",
        "last_night.wav",
        "Last Night.mp3",
        "last night.mp3",
    ]
    for archivo in candidatos:
        if os.path.exists(archivo):
            try:
                pygame.mixer.music.load(archivo)
                pygame.mixer.music.set_volume(0.85)
                pygame.mixer.music.play(-1)
                print(f"Música cargada: {archivo}")
                return True
            except Exception as e:
                print(f"Error cargando {archivo}: {e}")
    print("No se encontró last_night.mp3/.ogg/.wav. Continuando sin música.")
    return False


# ---------------- FONDO: ESTRELLAS Y NIEVE CAYENDO ----------------

estrellas = [
    {
        "x": random.random(),
        "y": random.random(),
        "tam": 1 if random.random() < 0.84 else 2,
        "fase": random.random() * math.tau,
        "vel": random.uniform(0.8, 2.4),
    }
    for _ in range(240)
]

nieve = [
    {
        "x": random.random(),
        "y": random.random(),
        "vel": random.uniform(0.045, 0.12),
        "radio": random.choice([2, 3, 3, 4]),
        "fase": random.random() * math.tau,
    }
    for _ in range(95)
]


# ---------------- GEOMETRÍA DEL ÁRBOL ----------------

ALTO_ARBOL = 450.0


def radio_cono(t):
    rama = 0.88 + 0.12 * abs(math.sin(t * math.pi * 9.0))
    return (10.0 + (t ** 0.88) * 230.0) * rama


particulas = []
for _ in range(7600):
    t = random.random() ** 0.88
    t_capa = math.floor(t * 44.0) / 44.0
    ang = random.random() * math.tau
    r = radio_cono(t_capa) * random.uniform(0.25, 1.02)
    particulas.append({
        "x": math.cos(ang) * r,
        "y": t_capa * ALTO_ARBOL,
        "z": math.sin(ang) * r,
        "t": t_capa,
        "fase": random.random() * math.tau,
        "tono": random.uniform(0.76, 1.24),
    })

guirnaldas = []
for vueltas, desfase, color in [
    (4.0, 0.0, (242, 38, 46)),
    (4.0, math.pi * 0.95, (255, 206, 24)),
    (4.0, math.pi * 1.85, (255, 118, 178)),
]:
    pts = []
    for j in range(155):
        t = j / 154.0
        r = radio_cono(t) * 0.99
        ang = t * vueltas * math.tau + desfase
        pts.append((math.cos(ang) * r, t * ALTO_ARBOL, math.sin(ang) * r, color, t))
    guirnaldas.append(pts)

paleta_esferas = [
    (242, 38, 46),
    (255, 202, 20),
    (36, 148, 255),
    (255, 128, 188),
    (255, 248, 224),
    (176, 92, 242),
]

adornos = []
for _ in range(115):
    t = random.uniform(0.11, 0.90)
    ang = random.random() * math.tau
    r = radio_cono(t) * random.uniform(0.86, 1.02)
    adornos.append({
        "x": math.cos(ang) * r,
        "y": t * ALTO_ARBOL,
        "z": math.sin(ang) * r,
        "color": random.choice(paleta_esferas),
        "radio": random.uniform(8.5, 13.5),
        "orden": random.random(),
    })


# ---------------- TEXTO: CITA BÍBLICA + LEtrero MERRY CHRISTMAS ----------------

def crear_fuente_cartoon(tam, serif=False):
    nombres = (
        ("Georgia", "Times New Roman", "Liberation Serif", "DejaVu Serif")
        if serif
        else ("Comic Sans MS", "DejaVu Sans", "Arial", "Liberation Sans")
    )
    for nombre in nombres:
        ruta = pygame.font.match_font(nombre, bold=True)
        if ruta:
            return pygame.font.Font(ruta, tam)
    return pygame.font.SysFont(None, tam, bold=True)


def envolver_texto(fuente, texto, max_ancho):
    palabras = texto.split()
    lineas = []
    actual = ""
    for palabra in palabras:
        prueba = f"{actual} {palabra}".strip()
        if fuente.size(prueba)[0] <= max_ancho:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


def dibujar_texto_con_tinta(texto, centro, fuente, color, grosor=2):
    sombra = fuente.render(texto, True, TINTA)
    rect_s = sombra.get_rect(center=centro)
    for dx in range(-grosor, grosor + 1):
        for dy in range(-grosor, grosor + 1):
            if dx != 0 or dy != 0:
                pantalla.blit(sombra, rect_s.move(dx, dy))
    render = fuente.render(texto, True, color)
    pantalla.blit(render, render.get_rect(center=centro))


def dibujar_reno_silueta(surf, x, y, escala, direccion=1):
    # Silueta simplificada de reno estilo hierro forjado/caricatura
    cuerpo = pygame.Rect(0, 0, int(18 * escala), int(9 * escala))
    cuerpo.center = (x, y)
    pygame.draw.ellipse(surf, TINTA, cuerpo.inflate(4, 4))
    pygame.draw.ellipse(surf, ROJO_CARTEL, cuerpo)

    cuello_x = x + direccion * int(9 * escala)
    pygame.draw.line(surf, TINTA, (x + direccion * 5 * escala, y), (cuello_x, y - 10 * escala), max(4, int(6 * escala)))
    pygame.draw.line(surf, ROJO_CARTEL, (x + direccion * 5 * escala, y), (cuello_x, y - 10 * escala), max(2, int(4 * escala)))

    cabeza = (cuello_x + direccion * int(5 * escala), y - int(11 * escala))
    pygame.draw.circle(surf, TINTA, cabeza, max(3, int(5 * escala)))
    pygame.draw.circle(surf, ROJO_CARTEL, cabeza, max(2, int(4 * escala)))

    # Astas
    for rama in (-1, 1):
        ax = cabeza[0] + rama * int(3 * escala)
        ay = cabeza[1] - int(9 * escala)
        pygame.draw.line(surf, TINTA, cabeza, (ax, ay), 3)
        pygame.draw.line(surf, ROJO_CARTEL, cabeza, (ax, ay), 1)

    # Patas
    for px_off in (-6, -2, 4, 7):
        px = x + int(px_off * escala)
        pygame.draw.line(surf, TINTA, (px, y + 3 * escala), (px + direccion * 2 * escala, y + 14 * escala), 3)
        pygame.draw.line(surf, ROJO_CARTEL, (px, y + 3 * escala), (px + direccion * 2 * escala, y + 14 * escala), 1)


def dibujar_letrero_merry_christmas(cx, cy, escala, progreso, tiempo):
    if progreso <= 0:
        return
    p = suavizar(progreso)
    pulso = 1.0 + 0.025 * math.sin(tiempo * 3.0)
    esc = escala * p * pulso

    tam_m = max(24, int(52 * esc))
    tam_c = max(24, int(50 * esc))
    fuente_m = crear_fuente_cartoon(tam_m, serif=True)
    fuente_c = crear_fuente_cartoon(tam_c, serif=True)

    surf_m = fuente_m.render("MERRY", True, ROJO_CARTEL)
    surf_c = fuente_c.render("CHRISTMAS", True, ROJO_CARTEL)

    ancho_box = max(surf_m.get_width(), surf_c.get_width()) + int(170 * esc)
    alto_box = surf_m.get_height() + surf_c.get_height() + int(56 * esc)
    if ancho_box < 40 or alto_box < 30:
        return

    box = pygame.Surface((ancho_box, alto_box), pygame.SRCALPHA)
    mid_x = ancho_box // 2
    y_m = int(16 * esc)
    y_c = y_m + surf_m.get_height() + int(8 * esc)

    # Contorno de tinta para ambas palabras
    for dx in (-2, 0, 2):
        for dy in (-2, 0, 2):
            if dx or dy:
                box.blit(fuente_m.render("MERRY", True, TINTA), surf_m.get_rect(midtop=(mid_x + dx, y_m + dy)))
                box.blit(fuente_c.render("CHRISTMAS", True, TINTA), surf_c.get_rect(midtop=(mid_x + dx, y_c + dy)))

    box.blit(surf_m, surf_m.get_rect(midtop=(mid_x, y_m)))
    box.blit(surf_c, surf_c.get_rect(midtop=(mid_x, y_c)))

    # Filigrana / arco superior e inferior inspirado en la imagen
    arco_sup = pygame.Rect(mid_x - surf_m.get_width() // 2, y_m - int(8 * esc), surf_m.get_width(), int(36 * esc))
    if arco_sup.width > 12 and arco_sup.height > 8:
        pygame.draw.arc(box, TINTA, arco_sup.inflate(3, 3), 0.15, math.pi - 0.15, 4)
        pygame.draw.arc(box, ROJO_CARTEL, arco_sup, 0.15, math.pi - 0.15, 3)

    arco_inf = pygame.Rect(mid_x - surf_c.get_width() // 2, y_c + surf_c.get_height() - int(18 * esc), int(surf_c.get_width() * 0.65), int(30 * esc))
    if arco_inf.width > 12 and arco_inf.height > 8:
        pygame.draw.arc(box, TINTA, arco_inf.inflate(3, 3), math.pi + 0.1, math.tau - 0.1, 4)
        pygame.draw.arc(box, ROJO_CARTEL, arco_inf, math.pi + 0.1, math.tau - 0.1, 3)

    # Esfera colgante integrada cerca del centro de CHRISTMAS
    bola_pos = (mid_x - int(surf_c.get_width() * 0.08), y_c + surf_c.get_height() - int(4 * esc))
    r_bola = max(6, int(11 * esc))
    pygame.draw.line(box, TINTA, (bola_pos[0], bola_pos[1] - r_bola - 6), (bola_pos[0], bola_pos[1] - r_bola), 3)
    pygame.draw.circle(box, TINTA, bola_pos, r_bola + 2)
    pygame.draw.circle(box, ROJO_CARTEL, bola_pos, r_bola)
    pygame.draw.circle(box, (255, 228, 220), (bola_pos[0] - r_bola // 3, bola_pos[1] - r_bola // 3), max(2, r_bola // 4))

    # Siluetas de renos a los lados de MERRY
    dibujar_reno_silueta(box, mid_x - surf_m.get_width() // 2 - int(32 * esc), y_m + surf_m.get_height() // 2, max(0.6, esc * 0.9), -1)
    dibujar_reno_silueta(box, mid_x + surf_m.get_width() // 2 + int(32 * esc), y_m + surf_m.get_height() // 2, max(0.6, esc * 0.9), 1)

    pantalla.blit(box, box.get_rect(center=(int(cx), int(cy))))


def dibujar_mensajes(ancho, alto, escala, progreso_cita, progreso_saludo, tiempo):
    if progreso_cita <= 0:
        return

    max_ancho = int(ancho * 0.88)
    tam_cita = max(14, min(23, int(21 * escala)))
    fuente_cita = crear_fuente_cartoon(tam_cita)

    versiculo = "Porque de tal manera amo Dios al mundo, que ha dado a su Hijo unigenito - Juan 3:16"
    p_c = suavizar(progreso_cita)
    lineas_cita = envolver_texto(fuente_cita, versiculo, max_ancho)
    total_chars = sum(len(l) for l in lineas_cita)
    visibles_chars = max(1, int(total_chars * p_c))

    y_base = max(18, int(alto * 0.032))
    acum = 0
    for idx, linea in enumerate(lineas_cita):
        restante = max(0, visibles_chars - acum)
        sub = linea[:restante]
        acum += len(linea)
        if not sub:
            continue
        cy_l = y_base + idx * (tam_cita + 8)
        dibujar_texto_con_tinta(sub, (ancho // 2, cy_l), fuente_cita, (255, 236, 132), grosor=2)

    # Después del versículo, aparece el letrero ornamental MERRY CHRISTMAS
    if progreso_saludo > 0:
        y_letrero = min(alto - int(86 * escala), int(alto * 0.885))
        dibujar_letrero_merry_christmas(ancho // 2, y_letrero, min(1.15, escala * 0.95), progreso_saludo, tiempo)


# ---------------- DIBUJO (ESTILO CARICATURA) ----------------

def dibujar_fondo(tiempo, dt, ancho, alto):
    pantalla.fill(NEGRO)

    for e in estrellas:
        x = int(e["x"] * ancho)
        y = int(e["y"] * alto)
        pulso = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(tiempo * e["vel"] + e["fase"]))
        v = int(215 * pulso)
        pygame.draw.rect(pantalla, (v, v, min(255, v + 14)), (x, y, e["tam"], e["tam"]))

    for copo in nieve:
        copo["y"] += copo["vel"] * dt
        copo["x"] += math.sin(tiempo * 1.1 + copo["fase"]) * 0.018 * dt
        if copo["y"] > 1.04:
            copo["y"] = -0.04
            copo["x"] = random.random()
        if copo["x"] < -0.02:
            copo["x"] = 1.02
        elif copo["x"] > 1.02:
            copo["x"] = -0.02

        x = int(copo["x"] * ancho)
        y = int(copo["y"] * alto)
        r = copo["radio"]
        pygame.draw.circle(pantalla, TINTA, (x, y), r + 1)
        pygame.draw.circle(pantalla, (255, 250, 236), (x, y), r)


def dibujar_tronco_plano(cx, y_base, escala, progreso):
    if progreso <= 0:
        return
    p = suavizar(progreso)
    w = max(12, int(68 * escala * p))
    h = max(10, int(46 * escala * p))
    rect = pygame.Rect(0, 0, w, h)
    rect.midtop = (int(cx), int(y_base - h * 0.45))

    pygame.draw.rect(pantalla, (124, 68, 34), rect, border_radius=4)
    for fy in range(rect.top + 6, rect.bottom - 4, 9):
        pygame.draw.line(pantalla, (92, 48, 22), (rect.left + 4, fy), (rect.right - 4, fy), 2)
    pygame.draw.rect(pantalla, TINTA, rect, 3, border_radius=4)


def dibujar_base_fija(cx, cy, escala, progreso):
    if progreso <= 0:
        return
    p = suavizar(progreso)
    rx_max = 315.0 * escala * p
    ry_max = 54.0 * escala * p
    paso_y = max(4, int(6 * escala))
    paso_x = max(5, int(8 * escala))

    for dy in range(-int(ry_max), int(ry_max) + 1, paso_y):
        norm_y = dy / max(1.0, ry_max)
        span = math.sqrt(max(0.0, 1.0 - norm_y * norm_y)) * rx_max
        for dx in range(-int(span), int(span) + 1, paso_x):
            onda = 0.5 + 0.5 * math.sin(dx * 0.05 + dy * 0.25)
            v = int(145 + 95 * onda)
            col = (int(v * 0.85), int(v * 0.94), min(255, int(v * 1.05)))
            pygame.draw.rect(pantalla, col, (int(cx + dx), int(cy + dy), paso_x - 2, 3))

    rect_borde = pygame.Rect(0, 0, int(rx_max * 2), int(ry_max * 2))
    rect_borde.center = (int(cx), int(cy))
    if rect_borde.width > 8 and rect_borde.height > 8:
        pygame.draw.ellipse(pantalla, TINTA, rect_borde, 3)


def dibujar_regalo_frente(cx, cy, w, h, color, cinta):
    if w < 8 or h < 8:
        return
    x = int(cx - w / 2)
    y = int(cy - h / 2)

    # Sombra sólida desplazada estilo cartoon
    sombra_rect = pygame.Rect(x + 4, y + 4, w, h)
    pygame.draw.rect(pantalla, TINTA, sombra_rect, border_radius=5)

    # Cuerpo del regalo con franjas suaves (referencia kraft/crema y cintas vino)
    cuerpo = pygame.Rect(x, y, w, h)
    pygame.draw.rect(pantalla, color, cuerpo, border_radius=5)
    for fy in range(y + 4, y + h - 2, 7):
        sombra = tuple(max(0, int(c * 0.72)) for c in color)
        pygame.draw.line(pantalla, sombra, (x + 3, fy), (x + w - 3, fy), 2)

    # Tapa superior estilo caricatura
    tapa_h = max(8, h // 5)
    tapa = pygame.Rect(x - 3, y - 2, w + 6, tapa_h)
    pygame.draw.rect(pantalla, color, tapa, border_radius=4)
    pygame.draw.rect(pantalla, TINTA, tapa, 3, border_radius=4)

    # Cintas cruzadas
    cw = max(7, w // 4)
    ch = max(6, h // 5)
    pygame.draw.rect(pantalla, cinta, (x + w // 2 - cw // 2, y - 2, cw, h + 2))
    pygame.draw.rect(pantalla, cinta, (x, y + h // 2 - ch // 2, w, ch))

    # Brillo en esquina superior izquierda
    pygame.draw.line(pantalla, (255, 252, 244), (x + 5, y + tapa_h + 4), (x + 5, y + h - 8), 3)

    # Contorno grueso de tinta
    pygame.draw.rect(pantalla, TINTA, cuerpo, 3, border_radius=5)

    # Moño redondeado tipo referencia de imagen.jpg
    m_izq = pygame.Rect(x + w // 2 - cw - 8, y - 18, cw + 9, 17)
    m_der = pygame.Rect(x + w // 2 - 1, y - 18, cw + 9, 17)
    pygame.draw.ellipse(pantalla, cinta, m_izq)
    pygame.draw.ellipse(pantalla, TINTA, m_izq, 3)
    pygame.draw.ellipse(pantalla, cinta, m_der)
    pygame.draw.ellipse(pantalla, TINTA, m_der, 3)
    pygame.draw.circle(pantalla, cinta, (x + w // 2, y - 9), max(5, cw // 2 + 1))
    pygame.draw.circle(pantalla, TINTA, (x + w // 2, y - 9), max(5, cw // 2 + 1), 3)


def dibujar_estrella(cx, cy, escala, tiempo, fase):
    if fase <= 0:
        return
    r_max = 32.0 * escala * fase
    pulso = 0.95 + 0.05 * math.sin(tiempo * 3.4)
    paso_y = max(3, int(4 * escala))
    paso_x = max(2, int(3 * escala))

    for dy in range(-int(r_max * 1.1), int(r_max * 1.1) + 1, paso_y):
        for dx in range(-int(r_max * 1.1), int(r_max * 1.1) + 1, paso_x):
            ang = math.atan2(dy, dx) + math.pi / 2.0
            dist = math.hypot(dx, dy)
            forma = r_max * (0.40 + 0.60 * abs(math.cos(ang * 2.5))) * pulso
            if dist <= forma:
                col = (255, 224, 52) if (abs(dy) // paso_y) % 2 == 0 else (238, 152, 24)
                pygame.draw.rect(pantalla, col, (int(cx + dx), int(cy + dy), paso_x, max(2, paso_y - 1)))

    pts = []
    for i in range(10):
        a = -math.pi / 2.0 + i * math.pi / 5.0
        rad = (r_max if i % 2 == 0 else r_max * 0.44) * pulso
        pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
    if len(pts) >= 3:
        pygame.draw.polygon(pantalla, TINTA, pts, 3)


def dibujar_arbol(tiempo, angulo, cx, cy, escala, p_arbol, p_luces, p_adornos, limite_y):
    elementos = []

    for p in particulas:
        if p["t"] > p_arbol:
            continue
        xr, yr, zr = rotar_y(p["x"], p["y"], p["z"], angulo)
        px, py, persp = proyectar(xr, yr, zr, cx, cy, escala)
        if py > limite_y:
            continue
        parp = 0.76 + 0.24 * math.sin(tiempo * 2.0 + p["fase"])
        g = int(limitar(172 * p["tono"] * parp, 62, 222))
        r = int(limitar(24 * p["tono"] * parp, 8, 52))
        b = int(limitar(42 * p["tono"] * parp, 12, 72))
        elementos.append((zr, 0, px, py, persp, (r, g, b), 0.0))

    if p_luces > 0:
        for lista in guirnaldas:
            visibles = int(len(lista) * p_luces)
            for x, y, z, color, _ in lista[:visibles]:
                xr, yr, zr = rotar_y(x, y, z, angulo)
                px, py, persp = proyectar(xr, yr, zr, cx, cy, escala)
                if py > limite_y:
                    continue
                elementos.append((zr, 1, px, py, persp, color, 4.0))

    if p_adornos > 0:
        for ad in adornos:
            if ad["orden"] > p_adornos:
                continue
            xr, yr, zr = rotar_y(ad["x"], ad["y"], ad["z"], angulo)
            px, py, persp = proyectar(xr, yr, zr, cx, cy, escala)
            if py > limite_y:
                continue
            elementos.append((zr, 2, px, py, persp, ad["color"], ad["radio"]))

    elementos.sort(key=lambda item: item[0])

    for _, tipo, px, py, persp, color, radio in elementos:
        if tipo == 0:
            w = max(3, int(7.5 * persp * escala))
            h = max(2, int(3.5 * persp * escala))
            pygame.draw.rect(pantalla, color, (int(px - w / 2), int(py - h / 2), w, h))
        elif tipo == 1:
            w = max(5, int(10.5 * persp * escala))
            h = max(3, int(4.0 * persp * escala))
            pygame.draw.rect(pantalla, TINTA, (int(px - w / 2) - 1, int(py - h / 2) - 1, w + 2, h + 2))
            pygame.draw.rect(pantalla, color, (int(px - w / 2), int(py - h / 2), w, h))
        else:
            r = max(5, int(radio * persp * escala))
            for fy in range(-r, r + 1, 3):
                span = math.sqrt(max(0.0, r * r - fy * fy))
                factor = 0.78 + 0.22 * (1.0 - abs(fy) / max(1, r))
                c_banda = tuple(int(limitar(c * factor, 0, 255)) for c in color)
                pygame.draw.rect(
                    pantalla,
                    c_banda,
                    (int(px - span), int(py + fy), max(3, int(span * 2)), 2),
                )
            pygame.draw.circle(pantalla, TINTA, (int(px), int(py)), r, 2)
            pygame.draw.circle(pantalla, (255, 252, 240), (int(px - r * 0.35), int(py - r * 0.35)), max(2, r // 4))

    if p_adornos > 0.70:
        fase_e = suavizar((p_adornos - 0.70) / 0.30)
        dibujar_estrella(cx, cy - 12.0 * escala, escala, tiempo, fase_e)


# ---------------- BUCLE PRINCIPAL ----------------

def iniciar_animacion():
    return {
        "tiempo_anim": 0.0,
        "tiempo": 0.0,
        "angulo": 0.0,
        "pausado": False,
        "pantalla_completa": False,
        "ancho": ANCHO,
        "alto": ALTO,
    }


estado = iniciar_animacion()
musica_ok = cargar_musica()

while True:
    dt = reloj.tick(FPS) / 1000.0

    if not estado["pausado"]:
        estado["tiempo"] += dt
        estado["tiempo_anim"] += dt
        estado["angulo"] += dt * 0.14

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif evento.type == pygame.VIDEORESIZE and not estado["pantalla_completa"]:
            estado["ancho"] = max(420, evento.w)
            estado["alto"] = max(560, evento.h)
            pantalla = pygame.display.set_mode(
                (estado["ancho"], estado["alto"]), pygame.RESIZABLE
            )
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            elif evento.key == pygame.K_SPACE:
                estado["pausado"] = not estado["pausado"]
                if musica_ok:
                    pygame.mixer.music.pause() if estado["pausado"] else pygame.mixer.music.unpause()
            elif evento.key == pygame.K_f:
                estado["pantalla_completa"] = not estado["pantalla_completa"]
                pantalla = pygame.display.set_mode(
                    (0, 0) if estado["pantalla_completa"] else (ANCHO, ALTO),
                    pygame.FULLSCREEN if estado["pantalla_completa"] else pygame.RESIZABLE,
                )
                estado["ancho"], estado["alto"] = pantalla.get_size()
            elif evento.key == pygame.K_r:
                estado = iniciar_animacion()
                if musica_ok:
                    pygame.mixer.music.rewind()
                    pygame.mixer.music.play(-1)

    t = estado["tiempo_anim"]
    t1 = T_ARBOL
    t2 = t1 + T_LUCES
    t3 = t2 + T_ADORNOS
    t4 = t3 + T_REGALOS

    p_arbol = progreso_fase(t, 0.0, t1)
    p_luces = progreso_fase(t, t1, T_LUCES)
    p_adornos = progreso_fase(t, t2, T_ADORNOS)
    p_regalos = progreso_fase(t, t3, T_REGALOS)
    p_destellos = progreso_fase(t, t4, T_DESTELLOS)
    p_saludo = progreso_fase(t, t4 + 0.6, T_DESTELLOS)

    dibujar_fondo(estado["tiempo"], dt if not estado["pausado"] else 0.0, estado["ancho"], estado["alto"])

    escala = min(estado["ancho"] / 700.0, estado["alto"] / 850.0) * 0.90
    cx = estado["ancho"] / 2.0
    cy = estado["alto"] * 0.16
    base_y = cy + (ALTO_ARBOL + 22.0) * escala
    limite_y = cy + ALTO_ARBOL * escala

    if p_regalos > 0:
        dibujar_base_fija(cx, base_y + 18.0 * escala, escala, p_regalos)

    if p_arbol > 0.7:
        dibujar_tronco_plano(cx, limite_y + 10.0 * escala, escala, (p_arbol - 0.7) / 0.3)

    dibujar_arbol(
        estado["tiempo"],
        estado["angulo"],
        cx,
        cy,
        escala,
        p_arbol,
        p_luces,
        p_adornos,
        limite_y,
    )

    if p_regalos > 0:
        regalos = [
            (-235, -6, 66, 74, (214, 194, 162), (146, 22, 28)),
            (-145, 18, 94, 68, (226, 208, 178), (156, 26, 32)),
            (-42, 28, 68, 56, (204, 182, 148), (138, 20, 26)),
            (62, 22, 88, 66, (222, 204, 174), (152, 24, 30)),
            (198, 6, 102, 76, (212, 192, 160), (146, 22, 28)),
        ]
        for idx, (dx, dy, w, h, col, cinta) in enumerate(regalos):
            ap = limitar((p_regalos - idx * 0.08) / 0.55, 0.0, 1.0)
            if ap <= 0:
                continue
            dibujar_regalo_frente(
                cx + dx * escala,
                base_y + dy * escala,
                int(w * escala * ap),
                int(h * escala * ap),
                col,
                cinta,
            )

    if p_destellos > 0:
        for i in range(6):
            x = int(cx + math.sin(estado["tiempo"] * 0.45 + i * 2.2) * (220 * escala))
            y = int(cy + 30 * escala + ((i * 68 + estado["tiempo"] * 14) % (390 * escala)))
            pygame.draw.circle(pantalla, TINTA, (x, y), 4)
            pygame.draw.circle(pantalla, (255, 245, 180), (x, y), 2)

    dibujar_mensajes(estado["ancho"], estado["alto"], escala, p_destellos, p_saludo, estado["tiempo"])

    pygame.display.flip()

