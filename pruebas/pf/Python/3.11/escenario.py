# Lo que el usuario prepara a mano en PowerFactory antes de los estudios (igual que en correr.py)
NODO = ''
def preparar(mockpf):
    global NODO
    O = mockpf.Obj; a = mockpf.APP; vis, a.visible = a.visible, False
    def diagrama(nombre):
        p = O('SetDeskPage', nombre, a.grafico); d = O('IntGrfnet', 'dia ' + nombre, p); object.__setattr__(p, 'cls', 'SetDeskPage'); p._d['diagrama'] = d
        c = O('IntFolder', 'Layers', d); O('IntGrflayer', 'Otro', c, layerId=1); O('IntGrflayer', 'Titulo', c, layerId=43, iVis=0)
        s = O('IntFolder', 'Settings', d); O('VisTitle', 'T', s, SetTit=O('SetTit', 'tit'))
    for n in ('Grid', 'Detalle'): diagrama(n)
    sch = O('IntScheme', 'Proyecto PGF', a.carpetas['scheme']); st = O('IntSstage', 'Etapa', sch); O('ElmGenstat', 'PGF', st, sgn=1.2)
    red = a.red
    def nuevo(cls, n, **k): return O(cls, n, red, variacion=sch, **k)
    mt = nuevo('ElmTerm', 'MT PGF', uknom=13.8); bt = nuevo('ElmTerm', 'BT PGF', uknom=0.8)
    lineas = [o for o in a.todos if o.cls == 'ElmLne'][:12]; n0 = lineas[0]._d['bus1'].parent; NODO = n0._d['loc_name']
    def cub(b, i): return O('StaCubic', 'C%s' % i, b, cterm=b)
    nuevo('ElmLne', 'Linea PGF', bus1=cub(n0, 'p1'), bus2=cub(mt, 'p2')); nuevo('ElmTr2', 'Trafo PGF', bushv=cub(mt, 'p3'), buslv=cub(bt, 'p4'))
    nuevo('ElmCoup', 'Int PGF', bus1=cub(mt, 'p5'), bus2=cub(n0, 'p6')); O('ElmXnet', 'Red Externa', red, bus1=cub(n0, 'p7'))
    for o in a.todos:
        if o.cls == 'StaCubic' and 'cterm' not in o._d: o._d['cterm'] = o.parent
    lineas[5]._d['outserv'] = 1
    def sel(n, objs): O('SetSelect', n, a.caso, _sel=objs)
    sel('Contingencias', lineas[1:3]); sel('Cargabilidades', lineas[:10]); sel('Nodos', [o for o in a.todos if o.cls == 'ElmTerm'][:25]); sel('Nodos_Corto', [o for o in a.todos if o.cls == 'ElmTerm'][:15])
    G = O('IntGrfnet', 'Grid', a.carpetas['dia']); [O('IntGrf', 'viejo%d' % i, G) for i in range(300)]
    al = [o for o in a.todos if o.cls == 'ElmTerm' and o._d['loc_name'] == 'Barra_34.5'][0]; O('StaCubic', 'Cub_x', al); al._d['_conectados'] = [o for o in a.todos if o.cls in ('ElmLod', 'ElmLne')][:3]
    O('IntGrfnet', 'Detalle', a.carpetas['dia']); a.visible = vis
def amplificar(mockpf):
    a = mockpf.APP; orig = a.resultado; a.resultado = lambda o, k: orig(o, k) * (1000 if k.startswith('m:Ikss') else 1)
