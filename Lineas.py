# -*- coding: utf-8 -*-
"""
Created on Mon Feb 12 16:50:15 2024

@author: user
"""
def Funcion(Fichero):
    import sys
    import config_powerfactory  # ruta de PowerFactory: ver config_powerfactory.py
    import powerfactory as pf
    from hojas_excel import leer_hoja
    app = pf.GetApplication()
    Lineas = leer_hoja(Fichero, 'Líneas')
    Folder_Tipos = app.GetProjectFolder('equip')
    red= app.GetCalcRelevantObjects('*.ElmNet')[1]
    # Se consultan los tipos y nodos una sola vez (antes se buscaban en toda la base por cada línea)
    Tipos = config_powerfactory.indexar_por_nombre(Folder_Tipos.GetContents('*.TypLne'))
    Buses = config_powerfactory.indexar_por_nombre(app.GetCalcRelevantObjects('*.ElmTerm'))
    Contadores = {}
    def Buscar_Tipo(Nombre): return Folder_Tipos.GetContents(Nombre + '.TypLne')
    def Buscar_Bus(Nombre): return app.GetCalcRelevantObjects(Nombre + '.ElmTerm')
    Creadas = []
    with config_powerfactory.escritura_en_bloque(app):
        for i, Linea in Lineas.iterrows():
            Tipo=Linea['CONDUCTOR']
            Tipo_Linea=config_powerfactory.buscar(Tipos, str(Tipo), Buscar_Tipo, 'el tipo de línea')
            Nueva_Linea= red.CreateObject('ElmLne', Linea['NOMBRE'])
            Nueva_Linea.dline=Linea['LONGITUD']/1000
            Nueva_Linea.typ_id=Tipo_Linea
            Bus1=config_powerfactory.buscar(Buses, str(Linea['NODO1']), Buscar_Bus, 'el nodo')
            Bus2=config_powerfactory.buscar(Buses, str(Linea['NODO2']), Buscar_Bus, 'el nodo')
            texto1 = config_powerfactory.siguiente_cubiculo(Bus1, Contadores)
            texto2 = config_powerfactory.siguiente_cubiculo(Bus2, Contadores)
            Cub1_Linea=Bus1.CreateObject('StaCubic',texto1)
            Cub2_Linea=Bus2.CreateObject('StaCubic',texto2)
            Nueva_Linea.bus1=Cub1_Linea
            Nueva_Linea.bus2=Cub2_Linea
            Creadas.append(Nueva_Linea)
    # Comprobación de que la escritura en bloque guardó la topología
    Sueltas = [Linea.loc_name for Linea in Creadas if not (Linea.typ_id and Linea.bus1 and Linea.bus2)]
    if Sueltas:
        raise RuntimeError('PowerFactory no guardó la conexión de %d de %d líneas (p. ej. %s). Defina la variable de '
                           'entorno EDC_MODO_SEGURO=1 y construya la red de nuevo.' % (len(Sueltas), len(Creadas), Sueltas[0]))
    app.PrintPlain('Lineas Creadas')

