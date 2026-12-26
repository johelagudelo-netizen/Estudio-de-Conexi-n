from prueba import *
nuevo = [os.path.join(RAIZ, 'dist', 'AplicativoEDC', 'AplicativoEDC.exe')]; viejo = [os.path.join(RAIZ, 'viejo', 'dist', 'AplicativoEDC', 'AplicativoEDC.exe')]
modo = sys.argv[1]
if modo == 'nuevo':
    aviso('Segundos hasta ver la ventana', json.dumps(dict(exe_nuevo=abrir(nuevo)), ensure_ascii=False))
    r = recorrer('exe', nuevo, fotos=6); dlls = r.pop('dlls'); aviso('Recorrido .exe nuevo', json.dumps(r, ensure_ascii=False, indent=1))
    reg = os.path.join(SAL, 'exe', 'local', 'AplicativoEDC', 'registro.txt'); aviso('registro.txt', open(reg, encoding='utf-8').read() if os.path.exists(reg) else 'NO EXISTE')
    aviso('DLL cargadas por el .exe', '\n'.join(sorted({os.path.basename(d.strip()).lower() if '_internal' in d else '[sistema] ' + os.path.basename(d.strip()).lower() for d in dlls if d.strip() and ('_internal' in d or 'msvcp' in d.lower() or 'vcruntime' in d.lower() or 'ucrtbase' in d.lower()) and not d.strip().lower().endswith('.pyd')})))
    r = recorrer('exe2', nuevo); r.pop('dlls'); aviso('Segundo recorrido .exe nuevo', json.dumps(r['tiempos'], ensure_ascii=False))
elif modo == 'viejo':
    for n in ('viejo1', 'viejo2'):
        r = recorrer(n, viejo); r.pop('dlls'); aviso('Recorrido .exe anterior', json.dumps(r, ensure_ascii=False, indent=1))
elif modo == 'original':
    r = recorrer('original', [sys.executable, '-B', os.path.join(AQUI, 'original.py'), os.path.join(RAIZ, 'original')]); r.pop('dlls'); aviso('Recorrido código original', json.dumps(r, ensure_ascii=False, indent=1))
