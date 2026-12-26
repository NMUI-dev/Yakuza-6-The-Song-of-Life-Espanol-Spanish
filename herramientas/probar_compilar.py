# -*- coding: utf-8 -*-
r"""(25-12-2026) Pedido: «verifica que la gente puede compilar el .bat para jugarlo ellos mismos».
Hace lo mismo que una persona que sigue el README del repositorio de herramientas, pero sin tocar Steam:
  1. baja de GitHub el zip de la ÚLTIMA versión de la traducción y lo descomprime;
  2. clona el repositorio de herramientas DENTRO, en «Herramientas para traduccion» (como dice su README);
  3. herramienta_traduccion.py extraer  (inglés original = el respaldo que dejó el instalador, solo se lee)
  4. herramienta_traduccion.py aplicar  -> salida/
  5. compara salida/ con archivos/ del zip: los archivos que salen tienen que ser IGUALES byte a byte a los publicados.
Todo en una carpeta temporal que se borra al acabar. Hace falta: Python 3, git y gh (GitHub CLI) para bajar el zip.
  python -X utf8 probar_compilar.py y5|y6 [--ingles <carpeta con los originales en inglés>]
  (en el PC del proyecto: --ingles E:\Mods\yakuza5\entrega_en_curso\respaldo_original  |  E:\Mods\yakuza6\instalado_v1.0.6\respaldo_original)
"""
import filecmp, glob, hashlib, os, shutil, subprocess, sys, tempfile, zipfile

JUEGOS = {
    'y5': dict(trad='NMUI-dev/Yakuza-5-Remastered-Espanol-Spanish', herr='NMUI-dev/Yakuza-5-Herramientas-de-traduccion'),
    'y6': dict(trad='NMUI-dev/Yakuza-6-The-Song-of-Life-Espanol-Spanish', herr='NMUI-dev/Yakuza-6-Herramientas-de-traduccion'),
}
SCRATCH = os.environ.get('PROBAR_TMP') or None   # carpeta para el temporal (por defecto, la del sistema)


def corre(cmd, cwd=None):
    print('$', ' '.join(cmd), flush=True)
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace',
                       env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    salida = (r.stdout or '') + (r.stderr or '')
    print('\n'.join(salida.strip().splitlines()[-15:]), flush=True)
    if r.returncode:
        sys.exit(f'FALLO (código {r.returncode}): {" ".join(cmd)}')
    return salida


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def compara_par(partool, a, b, tmp, nivel):
    """Abre los dos .par y compara archivo a archivo; si un archivo de dentro es otro .par y no es igual, baja a él.
    Devuelve (archivos comparados, lista de los que tienen contenido distinto). La fecha de armado del .par no cuenta."""
    da, db = os.path.join(tmp, f'a{nivel}'), os.path.join(tmp, f'b{nivel}')
    for src, dst in ((a, da), (b, db)):
        shutil.rmtree(dst, ignore_errors=True)
        subprocess.run([partool, 'extract', src, dst], capture_output=True, stdin=subprocess.DEVNULL)
    dentro = sorted(os.path.relpath(x, da) for x in glob.glob(os.path.join(da, '**', '*'), recursive=True) if os.path.isfile(x))
    fuera = sorted(os.path.relpath(x, db) for x in glob.glob(os.path.join(db, '**', '*'), recursive=True) if os.path.isfile(x))
    n, malas = 0, ([f'lista de archivos distinta ({len(dentro)} / {len(fuera)})'] if dentro != fuera else [])
    for x in dentro:
        pa, pb = os.path.join(da, x), os.path.join(db, x)
        if not os.path.exists(pb):
            continue
        if filecmp.cmp(pa, pb, shallow=False):
            n += 1
        elif x.endswith('.par') and nivel < 4:
            k, m = compara_par(partool, pa, pb, os.path.join(tmp, f'n{nivel}'), nivel + 1); n += k; malas += [x + '/' + y for y in m]
        else:
            n += 1; malas.append(x)
    for d in (da, db):
        shutil.rmtree(d, ignore_errors=True)
    return n, malas


def main():
    j = sys.argv[1] if len(sys.argv) > 1 else ''
    if j not in JUEGOS:
        sys.exit(__doc__)
    J = JUEGOS[j]
    # sin --ingles, la herramienta busca sola los originales (respaldo del instalador o el juego de Steam sin traducir)
    ingles = ['--ingles', sys.argv[sys.argv.index('--ingles') + 1]] if '--ingles' in sys.argv else []
    if SCRATCH:
        os.makedirs(SCRATCH, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=SCRATCH, prefix=f'compilar_{j}_') as T:
        corre(['gh', 'release', 'download', '-R', J['trad'], '--pattern', '*.zip', '--dir', T])
        z = glob.glob(os.path.join(T, '*.zip'))[0]
        print('zip:', os.path.basename(z), os.path.getsize(z) // 1048576, 'MB', flush=True)
        with zipfile.ZipFile(z) as zf:
            zf.extractall(os.path.join(T, 'zip'))
        os.remove(z)
        # carpeta del paquete = la que tiene «INSTALAR o QUITAR.bat»
        bats = glob.glob(os.path.join(T, 'zip', '**', 'INSTALAR o QUITAR.bat'), recursive=True)
        if not bats:
            sys.exit('FALLO: el zip no trae «INSTALAR o QUITAR.bat»')
        PAQ = os.path.dirname(bats[0])
        HERR = os.path.join(PAQ, 'Herramientas para traduccion')
        if os.path.exists(HERR):
            print('el zip ya trae «Herramientas para traduccion»: se aparta para usar la del repositorio', flush=True)
            shutil.rmtree(HERR)
        corre(['git', '-c', 'core.longpaths=true', 'clone', '--depth', '1', f'https://github.com/{J["herr"]}.git', HERR])
        for b in ('EXTRAER textos.bat', 'APLICAR textos.bat'):
            if not os.path.exists(os.path.join(HERR, b)):
                sys.exit(f'FALLO: el repositorio de herramientas no trae «{b}»')
        py = [sys.executable, '-X', 'utf8', 'herramienta_traduccion.py']
        corre(py + ['extraer'] + ingles, cwd=HERR)
        corre(py + ['aplicar'] + ingles, cwd=HERR)
        SAL, ARC = os.path.join(HERR, 'salida'), os.path.join(PAQ, 'archivos')
        hechos = [os.path.relpath(p, SAL) for p in glob.glob(os.path.join(SAL, '**', '*'), recursive=True) if os.path.isfile(p)]
        publicados = [os.path.relpath(p, ARC) for p in glob.glob(os.path.join(ARC, '**', '*'), recursive=True) if os.path.isfile(p)]
        iguales, distintos, sin_par, por_dentro = [], [], [], []
        for r in sorted(hechos):
            a = os.path.join(ARC, r)
            if not os.path.exists(a):
                sin_par.append(r)
            elif filecmp.cmp(os.path.join(SAL, r), a, shallow=False):
                iguales.append(r)
            else:
                distintos.append(r)
        print(f'\nRESULTADO {j}: {len(hechos)} archivos armados; {len(iguales)} iguales byte a byte a los publicados; '
              f'{len(distintos)} distintos; {len(sin_par)} sin pareja en el zip; el zip trae {len(publicados)} archivos '
              f'(los que no arma la herramienta son imágenes y la fuente, que van ya hechas en el zip).', flush=True)
        partool = os.path.join(HERR, 'programas', 'ParTool', 'ParTool.exe')
        for r in distintos:   # todos (antes solo los 20 primeros: los demás contaban como distintos sin mirarlos)
            print('  DISTINTO:', r, os.path.getsize(os.path.join(SAL, r)), os.path.getsize(os.path.join(ARC, r)), flush=True)
            if r.endswith('.par') and os.path.exists(partool):   # qué hay distinto DENTRO del .par (y de los .par que lleva dentro)
                n_hojas, malas = compara_par(partool, os.path.join(SAL, r), os.path.join(ARC, r), os.path.join(T, 'dif'), 0)
                print(f'    dentro (con los .par de dentro): {n_hojas} archivos, {len(malas)} con contenido distinto', flush=True)
                for x in malas[:5]:
                    print('      ', x, flush=True)
                if n_hojas and not malas:
                    print('    -> mismo contenido; solo cambia la fecha de armado que guarda el .par', flush=True); por_dentro.append(r)
        malos = [r for r in distintos if r not in por_dentro]
        print(f'FINAL {j}: {len(iguales)} idénticos + {len(por_dentro)} con el mismo contenido = {len(iguales) + len(por_dentro)} de {len(hechos)}; '
              f'{len(malos)} con contenido distinto; {len(sin_par)} sin pareja', flush=True)
        return 0 if not malos and not sin_par and hechos else 1


if __name__ == '__main__':
    sys.exit(main())
