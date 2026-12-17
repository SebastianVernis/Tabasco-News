#!/usr/bin/env python3
"""Genera la marca de cada sitio sin depender de servicios externos: emblema
(favicon y PWA) y tarjeta social og.jpg, derivados de la paleta y del nombre.

Cuatro estilos de emblema y tres familias tipograficas rotan por indice para
que dos sitios no compartan la misma marca aunque compartan paleta.
"""
import json
import subprocess
import sys
from pathlib import Path

BASE = Path('/home/sebastianvernis/projects/Tabasco-News')
CMS = BASE / 'tabasco-cms' / 'sites'
OUT = BASE / 'reportes' / 'diseno'

FUENTES = [
    '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
]
GLIFOS = ['●', '◆', '▲', '■', '✦', '❖']
STOP = {'el', 'la', 'los', 'las', 'de', 'del', 'un', 'una'}


def hexc(c):
    return '0x' + c.lstrip('#').upper()


def inicial(nombre):
    for palabra in nombre.split():
        if palabra.lower().strip(',.') not in STOP:
            return palabra[0].upper()
    return nombre[0].upper()


def ff(args):
    r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + args,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:400])


def emblema(t, i):
    p = t['paleta']
    letra = inicial(t['nombre'])
    fuente = FUENTES[i % len(FUENTES)]
    estilo = i % 4
    d = CMS / t['slug']

    if estilo == 0:
        fondo, color_letra = hexc(p['accent']), hexc(p['accent_ink'])
        vf = (f"drawtext=fontfile={fuente}:text='{letra}':fontcolor={color_letra}:"
              f"fontsize=300:x=(w-text_w)/2:y=(h-text_h)/2-26,"
              f"drawbox=x=156:y=392:w=200:h=12:color={hexc(p['band'])}@1:t=fill")
    elif estilo == 1:
        fondo, color_letra = hexc(p['ink']), hexc(p['bg'])
        vf = (f"drawbox=x=4:y=4:w=504:h=504:color={hexc(p['accent'])}@1:t=6,"
              f"drawtext=fontfile={fuente}:text='{letra}':fontcolor={color_letra}:"
              f"fontsize=320:x=(w-text_w)/2:y=(h-text_h)/2")
    elif estilo == 2:
        fondo, color_letra = hexc(p['bg']), hexc(p['ink'])
        glifo = GLIFOS[i % len(GLIFOS)]
        vf = (f"drawtext=fontfile={fuente}:text='{glifo}':fontcolor={hexc(p['accent'])}:"
              f"fontsize=430:x=(w-text_w)/2:y=(h-text_h)/2-16,"
              f"drawtext=fontfile={fuente}:text='{letra}':fontcolor={color_letra}:"
              f"fontsize=150:x=(w-text_w)/2:y=(h-text_h)/2")
    else:
        fondo, color_letra = hexc(p['surface']), hexc(p['ink'])
        vf = (f"drawbox=x=0:y=392:w=512:h=120:color={hexc(p['accent'])}@1:t=fill,"
              f"drawtext=fontfile={fuente}:text='{letra}':fontcolor={color_letra}:"
              f"fontsize=290:x=(w-text_w)/2:y=(h-text_h)/2-38,"
              f"drawtext=fontfile={fuente}:text='{t['region'].upper()}':"
              f"fontcolor={hexc(p['accent_ink'])}:fontsize=52:x=(w-text_w)/2:y=428")

    ff(['-f', 'lavfi', '-i', f'color=c={fondo}:s=512x512',
        '-vf', vf, '-frames:v', '1', str(d / 'logo-512.png')])
    ff(['-i', str(d / 'logo-512.png'), '-vf', 'scale=192:192',
        str(d / 'logo-192.png')])
    ff(['-i', str(d / 'logo-512.png'), '-vf', 'scale=180:180',
        str(d / 'apple-touch-icon.png')])
    ff(['-i', str(d / 'logo-512.png'), '-vf', 'scale=64:64',
        str(d / 'favicon.png')])
    ff(['-i', str(d / 'logo-512.png'), '-vf', 'scale=32:32',
        str(d / 'favicon-32x32.png')])
    return d


def lineas(nombre, maximo=18):
    if len(nombre) <= maximo:
        return [nombre]
    partes, actual = [], ''
    for palabra in nombre.split():
        if len(actual) + len(palabra) + 1 <= maximo:
            actual = (actual + ' ' + palabra).strip()
        else:
            partes.append(actual)
            actual = palabra
    if actual:
        partes.append(actual)
    return partes[:2]


def og(t, i):
    p = t['paleta']
    fuente = FUENTES[i % len(FUENTES)]
    d = CMS / t['slug']
    ls = lineas(t['nombre'])
    vf = [f"drawbox=x=0:y=0:w=26:h=630:color={hexc(p['accent'])}@1:t=fill"]
    y = 200 if len(ls) == 2 else 240
    for n, linea in enumerate(ls):
        vf.append(f"drawtext=fontfile={fuente}:text='{linea}':fontcolor={hexc(p['ink'])}:"
                  f"fontsize=96:x=90:y={y + n * 118}")
    vf.append(f"drawtext=fontfile={FUENTES[1]}:text='{t['lema']}':fontcolor={hexc(p['muted'])}:"
              f"fontsize=38:x=92:y={y + len(ls) * 118 + 30}")
    vf.append(f"drawtext=fontfile={FUENTES[1]}:text='{t['dominio']}':"
              f"fontcolor={hexc(p['accent'])}:fontsize=32:x=92:y=540")
    ff(['-f', 'lavfi', '-i', f'color=c={hexc(p["bg"])}:s=1200x630',
        '-vf', ','.join(vf), '-frames:v', '1', '-q:v', '3', str(d / 'og.jpg')])
    return d


def main():
    ids = json.loads((OUT / 'identidades.json').read_text(encoding='utf-8'))
    for i, t in enumerate(ids):
        emblema(t, i)
        og(t, i)
        print(f"{t['slug']:<26} emblema estilo {i % 4} · {t['fuentes']['display']}")


if __name__ == '__main__':
    main()
