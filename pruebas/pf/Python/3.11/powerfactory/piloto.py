# Maneja la ventana como lo haria una persona: pulsa los botones reales, elige en las listas y escribe en las casillas.
import json, os, sys, time, traceback, tkinter as tk
from tkinter import filedialog, messagebox
SALIDA, EXCEL = os.environ['PILOTO_SALIDA'], os.environ.get('PILOTO_EXCEL', '')
info = {'pasos': [], 'avisos': [], 'errores': []}; T0 = time.time()
def anotar(paso, **k):
    info['pasos'].append(dict(paso=paso, t=round(time.time() - T0, 2), **k)); json.dump(info, open(os.path.join(SALIDA, 'piloto.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def programar(mockpf):
    os.makedirs(SALIDA, exist_ok=True)
    P = sys.modules['__main__']; ap = P.Aplicacion; raiz = ap.root
    for n in ('showinfo', 'showwarning', 'showerror'):
        setattr(messagebox, n, lambda t, m='', _n=n, **k: (info['avisos'].append([_n, t, m]), info['errores'].append(m) if _n == 'showerror' else None)[0])
    filedialog.askopenfile = lambda **k: open(EXCEL, 'rb')
    def carpeta(n): r = os.path.join(SALIDA, n).replace('\\', '/'); os.makedirs(r, exist_ok=True); filedialog.askdirectory = lambda **k: r
    def widgets(w):
        for h in w.winfo_children(): yield h; yield from widgets(h)
    def boton(v, texto, n=0):
        b = [w for w in widgets(v) if isinstance(w, tk.Button) and w.cget('text') == texto][n]; t = time.perf_counter(); b.invoke(); raiz.update_idletasks()
        anotar(texto, s=round(time.perf_counter() - t, 3), estado=ap.Estado.get() if hasattr(ap, 'Estado') else raiz.title())
    def listas(v): return [w for w in widgets(v) if isinstance(w, tk.Listbox)]
    def ventana(n): return [w for w in raiz.winfo_children() if isinstance(w, tk.Toplevel)][n]
    def elegir(l, *idx): l.selection_clear(0, tk.END); [l.selection_set(i) for i in idx]
    def foto(nombre):      # quien lanza la prueba toma la captura al ver este archivo
        raiz.update(); open(os.path.join(SALIDA, 'foto_' + nombre), 'w').close(); f = time.time()
        while os.path.exists(os.path.join(SALIDA, 'foto_' + nombre)) and time.time() - f < float(os.environ.get('PILOTO_FOTOS', '0')): raiz.update(); time.sleep(.05)
    def pasos():
        while hasattr(ap, 'Estado') and not ap.Estado.get().startswith('Listo'): yield 100
        anotar('conectado', estado=ap.Estado.get() if hasattr(ap, 'Estado') else raiz.title()); foto('1_principal'); yield 50
        boton(raiz, 'Agregar Archivo'); boton(raiz, 'Power Factory Desatendido'); yield 50
        boton(raiz, 'Construir Red'); foto('2_red'); yield 50
        import escenario; escenario.preparar(mockpf)
        boton(raiz, 'Generar Grafico'); boton(raiz, 'Flujo Carga'); yield 200
        v = ventana(0); h, d, a = listas(v)[:3]
        elegir(h, 0, 6, 12, 18); boton(v, 'Aceptar', 0); elegir(d, 0); boton(v, 'Aceptar', 1); elegir(a, 0, 1); boton(v, 'Aceptar', 2)
        boton(v, 'Actualizar Diagramas'); boton(v, 'Actualizar Variaciones'); l = listas(v)[3:]
        ops = l[0].get(0, tk.END); elegir(l[0], *[i for i, x in enumerate(ops) if x in ('Grid', 'Detalle')]); boton(v, 'Seleccionar Diagramas'); elegir(l[1], 0); boton(v, 'Seleccionar Variaciones')
        carpeta('flujos_pdf'); boton(v, 'Agregar Carpeta PDFs'); carpeta('flujos_excel'); boton(v, 'Agregar Carpeta Excel')
        boton(v, 'Crear Carácteristicas'); boton(v, 'Asignar Carácteristicas'); boton(v, 'Asignar Zona'); yield 50
        boton(v, 'Ejecutar Flujo'); foto('3_flujo'); yield 50
        boton(raiz, 'CortoCircuito'); yield 200
        v = ventana(1); l = listas(v); elegir(l[0], 0, 3); boton(v, 'Aceptar', 0); boton(v, 'Actualizar Variaciones'); elegir(l[1], 0); boton(v, 'Seleccionar Variaciones')
        boton(v, 'Actualizar Diagramas'); ops = l[2].get(0, tk.END); elegir(l[2], *[i for i, x in enumerate(ops) if x in ('Grid', 'Detalle')]); boton(v, 'Seleccionar Diagramas')
        carpeta('corto_pdf'); boton(v, 'Agregar Carpeta PDFs'); carpeta('corto_excel'); boton(v, 'Agregar Carpeta Excel'); boton(v, 'Ejecutar CortoCircuito'); foto('4_corto'); yield 50
        boton(raiz, 'Cordinación Protecciones'); yield 200
        v = ventana(2); n0 = escenario.NODO
        for e, x in ((ap.entry_TC_P_p, 400), (ap.entry_TC_S_p, 5), (ap.entry_Pick_up_p, 200), (ap.entry_Dial_p, 0.2), (ap.entry_Pick_up2_p, 40), (ap.entry_Dial2_p, 0.3), (ap.entry_Pick_up4_p, 900), (ap.entry_delay_Instantanea_Fase_p, 0.05),
                     (ap.entry_Pick_up3_p, 700), (ap.entry_delay_Instantanea_Tierra_p, 0.05), (ap.Nodo_Cabecera_p, n0), (ap.Elemento_Sensado_Cabecera_p, 'Red Externa'), (ap.entry_Barra_OR_MT_p, n0), (ap.entry_Barra_PGF_MT_p, 'MT PGF'), (ap.entry_Barra_PGF_BT_p, 'BT PGF'),
                     (ap.entry_Falla1_p, 0), (ap.entry_Falla2_p, 10), (ap.entry_Falla3_p, 40), (ap.Elemento_Sensado_PGF_p, 'Int PGF'), (ap.Variacion_p, 'Proyecto PGF'), (ap.entry_Delta_PGF_OR_Fase_p, 0.2), (ap.entry_Delta_PGF_OR_Tierra_p, 0.2)):
            e.delete(0, tk.END); e.insert(0, str(x))
        l = listas(v); elegir(l[0], 0); boton(v, 'Seleccionar', 0); elegir(l[1], 1); boton(v, 'Seleccionar', 1)
        ap.opcion_p.set('.ElmXnet'); ap.opcion2_p.set('.ElmCoup'); [x.set(1) for x in (ap.Proteccion_Fase_p, ap.Proteccion_Tierra_p, ap.Proteccion_Fase_I_p, ap.Proteccion_Tierra_I_p, ap.opcion_Cortos1_p, ap.opcion_Cortos2_p, ap.opcion_Cortos3_p)]
        escenario.amplificar(mockpf); boton(v, 'Guardar Protección'); boton(v, 'Evaluar Corto'); carpeta('coord'); boton(v, 'Guardar Cordinación'); boton(v, 'Generar Resultados'); foto('5_coordinacion'); yield 100
        anotar('fin'); raiz.destroy()
    g = pasos()
    def avanzar():
        try: raiz.after(next(g), avanzar)
        except StopIteration: pass
        except Exception:
            info['errores'].append(traceback.format_exc()); anotar('FALLO DEL PILOTO'); raiz.destroy()
    raiz.after(300, avanzar)
