# -*- coding: utf-8 -*-
"""PowerFactory simulado: guarda objetos, cuenta llamadas y da resultados deterministas que
dependen del estado (variacion activa, fecha, hora, contingencia, escenario, tipo de falla)."""
import fnmatch, zlib, os, time
CALLS = {}
ESCRITURAS = {'n': 0, 'visible': 0, 'cache': 0}
def cuenta(n): CALLS[n] = CALLS.get(n, 0) + 1

class ExitError(Exception):
    def __init__(self, code): super().__init__(code); self.code = code

def num(*claves):
    return zlib.crc32('|'.join(map(str, claves)).encode()) / 0xffffffff

class Obj:
    _propios = ('cls', 'parent', 'kids', '_d', 'variacion')
    def __init__(self, cls, name, parent=None, variacion=None, **atr):
        object.__setattr__(self, '_d', dict(atr, loc_name=str(name)))
        object.__setattr__(self, 'cls', cls); object.__setattr__(self, 'parent', parent)
        object.__setattr__(self, 'kids', []); object.__setattr__(self, 'variacion', variacion)
        if parent is not None: parent.kids.append(self)
        APP.todos.append(self) if APP is not None else None
    # --- atributos
    def __getattr__(self, k):
        d = object.__getattribute__(self, '_d')
        if k in d: return d[k]
        raise AttributeError(k)
    def __setattr__(self, k, v):
        ESCRITURAS['n'] += 1
        if APP.visible: ESCRITURAS['visible'] += 1
        if APP.cache: ESCRITURAS['cache'] += 1
        self._d[k] = v
    def GetAttribute(self, k):
        cuenta('GetAttribute')
        if k in self._d: return self._d[k]
        if k[:2] in ('m:', 'c:'): return APP.resultado(self, k)
        if k == 'outserv': return 0
        raise AttributeError(k)
    def SetAttribute(self, k, v): setattr(self, k, v)
    def GetClassName(self): cuenta('GetClassName'); return self.cls
    # --- arbol
    def CreateObject(self, cls, *partes):
        cuenta('CreateObject')
        if APP.visible: ESCRITURAS['visible'] += 1
        o = Obj(cls, ''.join(map(str, partes)), self); return o
    def GetContents(self, patron=None, rec=0):
        cuenta('GetContents')
        if patron is None: return list(self.kids)
        return [k for k in self.kids if coincide(k, patron)]
    def Delete(self):
        cuenta('Delete')
        if self.parent and self in self.parent.kids: self.parent.kids.remove(self)
        if self in APP.todos: APP.todos.remove(self)
    def GetConnectedElements(self): return list(self._d.get('_conectados', []))
    def PasteCopy(self, objs):
        cuenta('PasteCopy')
        for o in objs:
            c = Obj(o.cls, o._d['loc_name'], self); c._d.update(o._d)
    def GetParent(self): return self.parent
    # --- SetSelect
    def All(self): cuenta('All'); return list(self._d.get('_sel', []))
    # --- activar / ejecutar
    def Activate(self):
        cuenta('Activate:' + self.cls)
        if self.cls == 'IntScheme': APP.variaciones.add(self)
        elif self.cls == 'IntScensched': APP.reloj = self
        elif self.cls == 'IntScenario': APP.escenario = self
        elif self.cls == 'IntCase': APP.res = None
        return 0
    def Deactivate(self):
        cuenta('Deactivate:' + self.cls)
        if self.cls == 'IntScheme': APP.variaciones.discard(self)
        elif self.cls == 'IntScensched': APP.reloj = None
        elif self.cls == 'IntCase': APP.res = None
        return 0
    def Show(self): cuenta('Show:' + self.cls); APP.pagina = self
    def Execute(self):
        cuenta('Execute:' + self.cls)
        if self.cls == 'ComLdf': APP.res = ('ldf', APP.estado())
        elif self.cls == 'ComShc':
            o = self._d.get('shcobj')
            APP.res = ('shc', APP.estado(), self._d.get('iopt_shc'), self._d.get('Rf'), o._d['loc_name'] if o else None)
        elif self.cls == 'ComSgllayout':
            g = Obj('IntGrfnet', self._d['pFeeders']._d['loc_name'], APP.carpetas['dia'])
            for t in [o for o in APP.todos if o.cls == 'ElmTerm' and o.variacion is None]:
                Obj('IntGrf', t._d['loc_name'] + '_Graph', g, rCenterX=num(t._d['loc_name'], 'x'), rCenterY=num(t._d['loc_name'], 'y'))
        elif self.cls == 'ComWr':
            tit = APP.pagina.diagrama.GetContents('Settings.IntFolder')[0].GetContents('*.VisTitle')[0]._d['SetTit']
            with open(self._d['f'], 'w', encoding='utf-8') as fh:
                fh.write(repr((APP.pagina._d['loc_name'], APP.res, sorted((k, str(v)) for k, v in tit._d.items()))))
        return 0

def coincide(o, patron):
    n, _, c = patron.rpartition('.')
    return fnmatch.fnmatchcase(o.cls, c) and fnmatch.fnmatchcase(o._d['loc_name'], n.replace('[', '[[]'))

class Aplicacion:
    def __init__(self):
        self.todos = []; self.carpetas = {}; self.variaciones = set(); self.reloj = None; self.escenario = None
        self.res = None; self.pagina = None; self.visible = False; self.cache = False; self.com = {}; self.eco = 0; self.gui = 1
        self.registro = []; self.proyecto = None; self.caso = None; self.grafico = None
    def estado(self):
        t = self.com.get('SetTime')
        return (tuple(sorted(v._d['loc_name'] for v in self.variaciones)), t._d.get('cDate') if t else None, t._d.get('cTime') if t else None,
                self.reloj._d['loc_name'] if self.reloj else None,
                tuple(sorted(o._d['loc_name'] for o in self.todos if o._d.get('outserv') == 1)))
    def resultado(self, o, k):
        if self.res is None: raise AttributeError(k)
        tipo = k[2:].split(':')[0]
        lado = {'ElmLne': ('bus1', 'bus2'), 'ElmTr2': ('bushv', 'buslv'), 'ElmTr3': ('bushv',), 'ElmXnet': ('bus1',), 'ElmCoup': ('bus1', 'bus2')}.get(o.cls, ())
        partes = k.split(':')
        if len(partes) > 2 and partes[2].startswith('bus') and partes[2] not in lado: raise AttributeError(k)
        x = num(o._d['loc_name'], k, self.res)
        escala = {'u': 1.0, 'Ul': 34.5, 'loading': 90, 'Ploss': 5, 'Losses': 3, 'P': 4, 'Ikss': 1.2, 'Skss': 90, 'Ip': 3, 'phii': 360, 'u0': 0.4}.get(tipo, 1)
        base = {'u': 0.55, 'Ul': 30, 'Ikss': 0.02}.get(tipo, 0)
        return base + x * escala
    # --- API
    def GetProjectFolder(self, k): cuenta('GetProjectFolder'); return self.carpetas[k]
    def GetDataFolder(self, k): cuenta('GetDataFolder'); return self.carpetas[k]
    def GetActiveProject(self): return self.proyecto
    def GetActiveStudyCase(self): cuenta('GetActiveStudyCase'); return self.caso
    def GetActiveScenarioScheduler(self): return self.reloj
    def GetFromStudyCase(self, patron):
        cuenta('GetFromStudyCase')
        if patron not in self.com:
            n, _, c = patron.rpartition('.'); self.com[patron] = Obj(c, n or c, self.caso)
        return self.com[patron]
    def GetCalcRelevantObjects(self, patron):
        cuenta('GetCalcRelevantObjects')
        return [o for o in self.todos if (o.variacion is None or o.variacion in self.variaciones) and coincide(o, patron)]
    def GetGraphicsBoard(self): cuenta('GetGraphicsBoard'); return self.grafico
    def GetCurrentDiagram(self): cuenta('GetCurrentDiagram'); return self.pagina.diagrama
    def PrintPlain(self, x): cuenta('PrintPlain'); self.registro.append(str(x._d['loc_name']) if isinstance(x, Obj) else str(x))
    def EchoOff(self): cuenta('EchoOff'); self.eco -= 1
    def EchoOn(self): cuenta('EchoOn'); self.eco += 1
    def SetGuiUpdateEnabled(self, v): cuenta('SetGuiUpdateEnabled'); a = self.gui; self.gui = v; return a
    def SetWriteCacheEnabled(self, v): cuenta('SetWriteCacheEnabled'); self.cache = bool(v)
    def IsWriteCacheEnabled(self): return int(self.cache)
    def WriteChangesToDb(self): cuenta('WriteChangesToDb')
    def Show(self): cuenta('App.Show'); self.visible = True; return 0
    def Hide(self): cuenta('App.Hide'); self.visible = False; return 0

APP = None
def reiniciar():
    """Crea un proyecto minimo: 2 redes, carpetas, caso de estudio, diagramas y una variacion con la planta."""
    global APP
    APP = None; APP = Aplicacion(); CALLS.clear(); ESCRITURAS.update(n=0, visible=0, cache=0)
    a = APP
    a.proyecto = Obj('IntPrj', 'Proyecto'); a.caso = Obj('IntCase', 'Caso', a.proyecto)
    Obj('ElmNet', 'Summary Grid', a.proyecto); a.red = Obj('ElmNet', 'Grid', a.proyecto)
    for k in ('equip', 'chars', 'scen', 'scheme', 'dia', 'ElmZone', 'ElmFeeder'): a.carpetas[k] = Obj('IntPrjfolder', k, a.proyecto)
    a.grafico = Obj('SetDesktop', 'Graficos', a.caso)
    CALLS.clear(); return a

def GetApplication(*_):
    cuenta('GetApplication')
    if APP is None: reiniciar()
    return APP
def GetApplicationExt(*a):
    cuenta('GetApplicationExt'); return GetApplication()
