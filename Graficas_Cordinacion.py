# -*- coding: utf-8 -*-
"""Gráficas de coordinación (tiempo-corriente) guardadas como FiguraN.png.

Todas las figuras comparten ejes, rejilla y rótulos. Ese fondo se dibuja una sola vez y sobre
él se pinta lo que cambia (curvas, etiquetas y título); los PNG se comprimen en paralelo.
No se usa pyplot: dentro de la ventana Tk crearía una ventana oculta por figura, y si alguna
quedara abierta el programa no terminaría al cerrarlo.
"""


#------- Tipo de Curvas------
    # [a , n , b]
Diccionario_Curvas={
            'VI_IEC':[13.5,1,0],\
            'NI_IEC':[0.14,0.02,0],\
            'EI_IEC':[80,2,0],\
            'VI_IEEE':[19.61,2,0.491],\
            'NI_IEEE':[0.0515,0.02,0.114],\
            'EI_IEEE':[28.2,2,0.1217],\
            'EI_ANSI':[6.407, 2, 0.025],\
            'VI_ANSI': [2.855, 2,0.0712],\
            'NI_ANSI': [0.0086, 0.02,0.00185],\
            'TLI_ANSI': [0.086, 0.02, 0.185],\
            'TLVI_ANSI': [28.55,2,0.712],\
            'TLEI_ANSI': [64.07,2,0.25],\
            'ITC_ANSI': [0.00172,0.02,0.0037],
            'EITC_ANSI': [1.281,2,0.005]}

Estandar={'VI_IEC':'IEC Muy Inversa',
            'NI_IEC':'IEC Normalmente Inversa',
            'EI_IEC':'IEC Extremadamente Inversa',
            'NI_IEEE':'IEEE Normalmente Inversa',
            'EI_IEEE':'IEEE Extremadamente Inversa',
            'VI_IEEE':'IEEE Muy Inversa',
            'EI_ANSI':'ANSI Extremadamente Inversa',
            'VI_ANSI': 'ANSI Muy Inversa',
            'NI_ANSI': 'ANSI Normalmente Inversa',
            'TLI_ANSI': 'ANSI Tiempo Largo Inversa',
            'TLVI_ANSI': 'ANSI Tiempo Largo Muy Inversa',
            'TLEI_ANSI': 'ANSI Tiempo Largo Extremadamente Inversa',
            'ITC_ANSI': 'ANSI Inversa Tiempo Corto',
            'EITC_ANSI': 'ANSI Extremadametbte Inversa Tiempo Corto' }


def Nueva_Figura(Tamaño, Posicion=None):
    """Figura de matplotlib con ejes logarítmicos y rejilla, sin ventana."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    fig=Figure(figsize=Tamaño)
    FigureCanvasAgg(fig)
    ax=fig.add_subplot(111) if Posicion is None else fig.add_axes(Posicion)
    ax.set_xlabel('Corriente (A)')
    ax.set_ylabel('Tiempo(s)')
    ax.grid(True,which='both')
    ax.set_xscale('log')
    ax.set_yscale('log')
    return(fig,ax)


def Trazar(ax, Curvas):
    """Agrega curvas y etiquetas a los ejes. Curvas: lista de (I, t, color, x, y, etiqueta)."""
    lineas=[ax.plot(I,t,color=Color)[0] for I,t,Color,x,y,Etiqueta in Curvas]
    textos=[ax.text(x,y,Etiqueta,color=Color,fontsize=8) for I,t,Color,x,y,Etiqueta in Curvas]
    return(lineas,textos)


class Lienzo:
    """Guarda figuras de 10x12 pulgadas recortadas (como bbox_inches='tight') reutilizando el fondo."""
    Tamaño=(10,12)

    def __init__(self):
        import concurrent.futures, os
        self.Fondos={}
        self.Pendientes=[]
        self.Hilos=concurrent.futures.ThreadPoolExecutor(min(4, os.cpu_count() or 1))
        self.fig,self.ax=self.Figura_Coordinacion(self.Tamaño)
        self.render=self.fig.canvas.get_renderer()
        self.Marco=self.fig.get_tightbbox(self.render)    # ejes y rótulos, en pulgadas

    @staticmethod
    def Figura_Coordinacion(Tamaño, Posicion=None):
        fig,ax=Nueva_Figura(Tamaño,Posicion)
        ax.set_xlim(10, 1e4)
        ax.set_ylim(0.005, 1e2)
        return(fig,ax)

    def Recorte(self, Curvas, Titulo):
        """Rectángulo (en pulgadas) que contiene ejes, título y etiquetas, más el margen de matplotlib."""
        import numpy as np
        from matplotlib import rcParams
        from matplotlib.transforms import Bbox
        self.ax.set_title(Titulo)
        textos=[self.ax.text(x,y,Etiqueta,fontsize=8) for I,t,Color,x,y,Etiqueta in Curvas]
        cajas=[self.ax.title.get_window_extent(self.render)]+[a.get_tightbbox(self.render) for a in textos]
        for a in textos:
            a.remove()
        pulgadas=self.fig.dpi_scale_trans.inverted()
        # matplotlib ignora las etiquetas en posiciones no válidas (p. ej. tiempo negativo en escala logarítmica)
        cajas=[c.transformed(pulgadas) for c in cajas if c is not None and np.isfinite(c.extents).all()]
        return(Bbox.union([self.Marco,*cajas]).padded(rcParams['savefig.pad_inches']))

    def Fondo(self, caja):
        """Figura con los ejes ya dibujados cuyo origen y alto son los de 'caja'.

        Lo único que suele cambiar entre figuras es cuánto sobresalen las etiquetas por la derecha:
        el fondo se hace más ancho de lo necesario y Guardar lo recorta."""
        clave=(caja.x0,caja.y0,caja.y1)
        if clave not in self.Fondos or self.Fondos[clave][0].get_figwidth()<caja.width:
            ejes=self.ax.get_position()
            ancho,alto=self.Tamaño
            total=max(caja.width,ancho)+3
            fig,ax=self.Figura_Coordinacion((total,caja.height),
                [(ejes.x0*ancho-caja.x0)/total,(ejes.y0*alto-caja.y0)/caja.height,\
                 ejes.width*ancho/total,ejes.height*alto/caja.height])
            bordes=list(ax.spines.values())
            for b in bordes:
                b.set_visible(False)
            fig.canvas.draw()
            for b in bordes:
                b.set_visible(True)
            self.Fondos[clave]=(fig,ax,bordes,fig.canvas.copy_from_bbox(fig.bbox))
        return(self.Fondos[clave])

    def Guardar(self, Curvas, Titulo, Ruta):
        import numpy as np
        from matplotlib.image import imsave
        caja=self.Recorte(Curvas,Titulo)
        fig,ax,bordes,fondo=self.Fondo(caja)
        fig.canvas.restore_region(fondo)
        lineas,textos=Trazar(ax,Curvas)
        ax.set_title(Titulo)
        for a in (*lineas,*bordes,*textos,ax.title):    # mismo orden (zorder) que usa matplotlib
            ax.draw_artist(a)
        for a in (*lineas,*textos):
            a.remove()
        imagen=np.array(np.asarray(fig.canvas.buffer_rgba())[:,:int(caja.width*fig.dpi)])
        self.Pendientes.append(self.Hilos.submit(imsave,Ruta,imagen,format='png',dpi=fig.dpi))
        if len(self.Pendientes)>12:       # no acumular imágenes en memoria
            self.Pendientes.pop(0).result()

    def Terminar(self):
        """Espera a que todos los PNG queden escritos (y avisa si alguno falló)."""
        try:
            for p in self.Pendientes:
                p.result()
        finally:
            self.Hilos.shutdown()


def Curva(Valor):
    """(I, t, color, x, y, etiqueta) a partir de [t, I, color, nombre, dial, pick-up, tipo]."""
    t,I,Color,Nombre,dial,pik_up,Tipo=Valor
    if Tipo=='Corto':
        dial=round(dial,2)
        pik_up=round(pik_up,2)
        Etiqueta=f" ICC: {pik_up} A \n {Nombre} {dial} s"
        return(I,t,Color,pik_up,dial,Etiqueta)
    tipo_curva=Estandar[Tipo]
    Etiqueta = f"{Nombre}\n{tipo_curva}\n Pik-up: {pik_up}\n Dial: {dial}"
    return(I,t,Color,I[10],t[10],Etiqueta)


def Funcion(Lista_Frames_Fase,Lista_Frames_Tierra,\
                                    Proteccion_Cabecera,Nombre_Directorio_Protecciones,\
                                        Diccionario_Curvas_PGF):
    import numpy as np

    def Curva_OR(Tipo,Pick_up,Dial,Instantanea,Delay,Nombre):
        """Curva temporizada de la cabecera seguida del escalón instantáneo."""
        a,n,b=Diccionario_Curvas[Tipo]
        Pick_up,Dial,Instantanea,Delay=float(Pick_up),float(Dial),float(Instantanea),float(Delay)
        I=np.arange(Pick_up + 1, Instantanea)
        t=((Dial * a)   / (((I / Pick_up) ** n) - 1)) + b
        I_Inst=np.array([Instantanea,Instantanea,1E4])
        t_Inst=np.array([t[-1],Delay,Delay])
        return(Curva([np.concatenate((t, t_Inst)),np.concatenate((I, I_Inst)),'red',Nombre,Dial,Pick_up,Tipo]))

    def Curva_Planta(Tipo,Pick_up,Dial,Nombre):
        a,n,b=Diccionario_Curvas[Tipo]
        Pick_up,Dial=float(Pick_up),float(Dial)
        I=np.arange(Pick_up + 1, 10000)
        t=((Dial * a)  / (((I / Pick_up) ** n) - 1)) + b
        return(Curva([t,I,'green',Nombre,Dial,Pick_up,Tipo]))

    P=Proteccion_Cabecera
    Fase_OR=Curva_OR(P.Curva51F,P.Pick_up51F,P.Dial51F,P.Pick_up50F,P.Delay_Instantanea_Fase,'Curva de Fase OR')
    Tierra_OR=Curva_OR(P.Curva51N,P.Pick_up51N,P.Dial51N,P.Pick_up50N,P.Delay_Instantanea_Tierra,'Curva de Tierra OR')
    Fase_PGF=Curva_Planta(P.Curva51F,Diccionario_Curvas_PGF['Pick_up51F_PGF'],Diccionario_Curvas_PGF['Dial51F_PGF'],'Curva de Fase PGF')
    Tierra_PGF=Curva_Planta(P.Curva51N,Diccionario_Curvas_PGF['Pick_up51N_PGF'],Diccionario_Curvas_PGF['Dial51N_PGF'],'Curva de Tierra PGF')

    ruta_excel = Nombre_Directorio_Protecciones
    def Ruta(m):
        return(ruta_excel + '\\Figura' + str(m) + '.png')

    lienzo=Lienzo()
    if P.V51F==1:
        lienzo.Guardar([Fase_OR,Fase_PGF],'Coordinación Protecciones de Fase',Ruta(1))
    else:
        # Solo la curva de la planta, con los límites automáticos
        fig,ax=Nueva_Figura((6,8))
        Trazar(ax,[Fase_PGF])
        ax.set_title('Coordinación Protecciones de Sobrecorriente de Fase PGF')
        fig.savefig(Ruta(1), bbox_inches='tight')
    if P.V51N==1:
        lienzo.Guardar([Tierra_OR,Tierra_PGF],'Coordinación Protecciones de Tierra',Ruta(2))
    else:
        lienzo.Guardar([Tierra_PGF,Tierra_PGF],'Coordinación Protecciones de Sobrecorriente de Tierra PGF',Ruta(2))

    Lista_Fallas=['Trifásica','Bifásica','Monofásica']
    m=2
    # (tablas, curva OR, curva PGF, tolerancia para considerar que ambos relés ven la misma corriente, unidad)
    for Lista_Frames,Curva_1,Curva_2,Tolerancia,Unidad in (\
            (Lista_Frames_Fase,Fase_OR,Fase_PGF,(0.975,1.025),''),\
            (Lista_Frames_Tierra,Tierra_OR,Tierra_PGF,(0.99,1.01),'Ohm')):
        for i,Tipo in zip(Lista_Frames,Lista_Fallas):
            for Indice, j in i.iterrows():
                T_OR=j['Tiempo Actuación Rele Cabecera (S)']
                I_OR=j['Corriente Falla Relé Cabecera(A)']
                T_PGF=j['Tiempo Actuación Rele Parque Solar(S)']
                I_PGF=j['Corriente Falla Relé Parque Solar(A)']
                Descripcion=' - Falla ' + Tipo + ' - Nodo ' + str(j['Nodo Bajo Falla']) +\
                                ' - Resistencia Falla: ' + str(j['Resistencia (Ohm)']) + Unidad
                Figuras=[]
                for T,I,Curva_Rele,Rele in ((T_OR,I_OR,Curva_1,'OR'),(T_PGF,I_PGF,Curva_2,'PGF')):
                    if T!='No Opera':
                        Disparo=Curva([np.array([0,100]),np.array([I,I]),'magenta','Disparo ' + Rele,round(T, 2),I,'Corto'])
                        Figuras.append(([Disparo,Curva_Rele],'Disparo Relé ' + Rele + Descripcion))
                if len(Figuras)==2 and I_PGF>(Tolerancia[0]*I_OR) and I_PGF<(Tolerancia[1]*I_OR):
                    Figuras=[(Figuras[0][0]+Figuras[1][0],'Disparos Sistema Cordinación de Protección' + Descripcion)]
                for Curvas,Titulo in Figuras:
                    m=m+1
                    lienzo.Guardar(Curvas,Titulo,Ruta(m))
    lienzo.Terminar()
