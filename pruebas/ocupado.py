# PowerFactory ocupado (código 4002): el .exe debe explicarlo en una ventana y cerrarse al aceptar
from prueba import *
from PIL import ImageGrab
loc = os.path.join(SAL, 'ocupado'); p, t = lanzar([os.path.join(RAIZ, 'dist', 'AplicativoEDC', 'AplicativoEDC.exe')], POWERFACTORY_PATH=os.path.join(AQUI, 'pf'), PILOTO_FALLA=4002, LOCALAPPDATA=loc); d = []
while not d and time.perf_counter() - t < 30: time.sleep(.1); d = [v for v in ventanas(p.pid) if v[2] == '#32770']
s = round(time.perf_counter() - t, 1); time.sleep(1); ImageGrab.grab().save(os.path.join(SAL, 'ocupado.png')); u32.PostMessageW(d[0][0], 0x0010, 0, 0) if d else None; time.sleep(2)
aviso('PowerFactory ocupado', 'mensaje a los %s s: %s; el programa terminó al aceptar: %s\n%s' % (s, d, p.poll() is not None, open(os.path.join(loc, 'AplicativoEDC', 'registro.txt'), encoding='utf-8').read()[-700:]))
if p.poll() is None: p.kill()
