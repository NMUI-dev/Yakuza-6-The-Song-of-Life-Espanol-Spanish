# -*- coding: utf-8 -*-
r"""(25-12-2026) Pedido: «describe correctamente cuántos problemas de género se fueron resolviendo en
cada actualización con números exactos». Cuenta, desde los datos de corrección que hay EN LOS REPOSITORIOS, las
correcciones de género de cada versión de Yakuza 5 y Yakuza 6, y escribe GENERO_POR_VERSION.md en cada repositorio de
traducción. Las cifras salen siempre de aquí (no se escriben a mano).

Tipos:
  persona  = el texto trataba a un personaje con el sexo equivocado (habla de sí, le hablan, su nombre en pantalla).
  neutro   = el juego no dice el sexo de quien habla o escucha: se pasó a una forma que vale para los dos.
  objeto   = concordancia de una cosa (la barbacoa, ese debut): no es de personajes; se cuenta aparte.
  otro     = cambios de esa misma revisión que no son de género (anchos, cortes, imágenes...), para que la suma cuadre.
Una «corrección» = un texto distinto del juego (una fila); en el Yakuza 6, «lugares» = cuántas veces sale ese texto.

  python -X utf8 contar_genero.py           -> imprime las tablas
  python -X utf8 contar_genero.py --escribir -> además escribe <repo>/GENERO_POR_VERSION.md
"""
import json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
# Va copiado en herramientas/ de cada repositorio de traducción (allí cuenta solo ese juego, con ../trabajo) y en la
# carpeta que tiene los dos repositorios (allí cuenta los dos y escribe GENERO_POR_VERSION.md).
_REPO = os.path.join(AQUI, '..', 'trabajo')
Y5 = _REPO if os.path.isdir(os.path.join(_REPO, 'revision_v1011')) else os.path.join(AQUI, 'yakuza5-spanish', 'trabajo')
Y6 = _REPO if os.path.isdir(os.path.join(_REPO, 'revision_2911')) else os.path.join(AQUI, 'yakuza6-spanish', 'trabajo')


def carga(*p):
    j = json.load(open(os.path.join(*p), encoding='utf-8'))
    return {k: v for k, v in j.items() if not k.startswith('_')}


def nuevo():
    return {'persona': 0, 'neutro': 0, 'objeto': 0, 'otro': 0, 'lugares': None, 'total': 0}


# ------------------------------------------------------------------ Yakuza 5
# v1.0.7: la palabra «género» sale en 9 motivos sueltos; solo 2 son de personas (vistos uno a uno):
Y5_V107_PERSONA = {'42510',   # Suzuki es hombre: «Ni muerta» -> «Ni loco»
                   '31121'}   # Yui habla con Haruka: «juntos» -> «juntas»


def y5():
    out = {}
    for v, d in (('1.0.5', 'revision_v105'), ('1.0.6', 'revision_v106'), ('1.0.7', 'revision_v107'),
                 ('1.0.8', 'revision_v108'), ('1.0.9', 'revision_v109')):
        c = nuevo(); it = carga(Y5, d, 'correcciones.json'); c['total'] = len(it)
        for k, x in it.items():
            m = x.get('motivo', '')
            if 'género del artículo' in m:
                c['objeto'] += 1
            elif 'género' in m:
                if v == '1.0.7' and k not in Y5_V107_PERSONA:
                    c['objeto'] += 1
                elif re.search(r'neutr', m):
                    c['neutro'] += 1
                else:
                    c['persona'] += 1
        out[v] = c
    # v1.0.10 solo tocó 2 menús (sin género): no sale en la tabla, se explica en el texto
    # v1.0.11: una lista por archivo de arreglos
    c = nuevo(); R = os.path.join(Y5, 'revision_v1011')
    for f, tipo in (('arreglos_dialogos.json', 'persona'), ('arreglos_cortes.json', 'otro'), ('arreglos_imagenes.json', 'otro')):
        n = len(carga(R, f)); c[tipo] += n; c['total'] += n
    for k, x in carga(R, 'arreglos_escenas.json').items():
        c['total'] += 1; c['otro' if ('CORTE' in x[-1] or 'igual que la 82' in x[-1]) else 'persona'] += 1
    for k, x in carga(R, 'arreglos_nombres.json').items():
        c['total'] += 1; c['otro' if k == '65093' else 'persona'] += 1          # 65093: «Fecha» -> «Date» (apellido), no es género
    for f in ('arreglos_neutras.json', 'arreglos_extra_2911.json'):
        for k, x in carga(R, f).items():
            c['total'] += 1; c['neutro' if x[-1].startswith('neutro') else 'persona'] += 1
    out['1.0.11'] = c
    return out


# ------------------------------------------------------------------ Yakuza 6
# v1.0.5: 11 con «género» en el tipo; 4 pasan a forma neutra (vistos uno a uno)
Y6_V105_NEUTRO = {'15304', '15267', '15853', '9546'}


def y6():
    out = {}
    c = nuevo(); it = carga(Y6, 'revision_steam_0511', 'correcciones.json'); c['total'] = len(it); c['lugares'] = 0
    for x in it.values():
        if 'género' in x.get('tipo', ''):
            c['neutro' if 'neutra' in x['motivo'] else 'persona'] += 1; c['lugares'] += x.get('veces', 1)
        else:
            c['otro'] += 1
    out['1.0.4'] = c
    c = nuevo(); it = carga(Y6, 'revision_contexto_0611', 'correcciones.json'); c['total'] = len(it); c['lugares'] = 0
    for k, x in it.items():
        if 'género' in x.get('tipo', ''):
            c['neutro' if k in Y6_V105_NEUTRO else 'persona'] += 1; c['lugares'] += x.get('veces', 1)
    c['otro'] = c['total'] - c['persona'] - c['neutro']
    out['1.0.5'] = c
    c = nuevo(); R = os.path.join(Y6, 'revision_2911')
    for f in ('arreglos_y6.json', 'arreglos_neutras_y6_otros.json', 'arreglos_neutras_y6_resto.json',
              'arreglos_neutras_y6_sub.json', 'arreglos_extra_y6.json'):
        for k, x in carga(R, f).items():
            c['total'] += 1; m = x[-1]
            c['otro' if m.startswith('ANCHO') else 'neutro' if m.startswith('neutro') else 'persona'] += 1
    n = len(carga(R, 'arreglos_saltos_y6.json')); c['otro'] += n; c['total'] += n
    cambios = len(json.load(open(os.path.join(R, 'cambios_v106.json'), encoding='utf-8')))
    assert cambios == c['total'], (cambios, c['total'])     # las 92 filas que de verdad cambió la v1.0.6
    out['1.0.6'] = c
    return out


def tabla(datos, con_lugares):
    cab = '| Versión | Sexo equivocado corregido | Pasadas a forma neutra | Total de género | Concordancia de cosas (aparte) | Resto de la revisión | Correcciones de la versión |'
    filas = [cab, '|' + '---|' * 7]
    tg = 0
    for v, c in datos.items():
        g = c['persona'] + c['neutro']; tg += g
        lug = f' ({c["lugares"]} lugares)' if con_lugares and c['lugares'] else ''
        filas.append(f'| v{v} | {c["persona"]} | {c["neutro"]} | **{g}**{lug} | {c["objeto"]} | {c["total"] - g - c["objeto"]} | {c["total"]} |')
    filas.append(f'| **Total** | {sum(c["persona"] for c in datos.values())} | {sum(c["neutro"] for c in datos.values())} | **{tg}** | '
                 f'{sum(c["objeto"] for c in datos.values())} | | {sum(c["total"] for c in datos.values())} |')
    return '\n'.join(filas)


def main():
    d5 = y5() if os.path.isdir(Y5) else None
    d6 = y6() if os.path.isdir(Y6) else None
    t5 = tabla(d5, False) if d5 else ''; t6 = tabla(d6, True) if d6 else ''
    if d5: print('YAKUZA 5\n' + t5 + '\n')
    if d6: print('YAKUZA 6\n' + t6)
    if '--escribir' in sys.argv:
        for repo, t, txt in (('yakuza5-spanish', t5, 'TEXTO_Y5'), ('yakuza6-spanish', t6, 'TEXTO_Y6')):
            plantilla = open(os.path.join(AQUI, 'genero_textos', txt + '.md'), encoding='utf-8').read()
            open(os.path.join(AQUI, repo, 'GENERO_POR_VERSION.md'), 'w', encoding='utf-8', newline='\n').write(plantilla.replace('{{TABLA}}', t))
            print('escrito', repo + '/GENERO_POR_VERSION.md')
    return d5, d6


if __name__ == '__main__':
    main()
