# -*- coding: utf-8 -*-
"""
Created on Mon Feb 12 16:51:19 2024

@author: user
"""
def Funcion(Fichero):
    import sys
    import config_powerfactory  # ruta de PowerFactory: ver config_powerfactory.py
    import powerfactory as pf
    from hojas_excel import leer_hoja
    app = pf.GetApplication()
    red= app.GetCalcRelevantObjects('*.ElmNet')[1]
    Nodos = leer_hoja(Fichero, 'Nodos')
    if Nodos.empty:     # hoja sin datos: los nodos ya están en el proyecto
        return

    from pyproj import Transformer

    # Origen: Magna-Sirgas Origen Nacional (EPSG:3116) -> destino: lat/long WGS84 (EPSG:4326)
    # always_xy=True entrega (longitud, latitud); se convierten todas las filas en una sola llamada.
    conversor = Transformer.from_crs('EPSG:3116', 'EPSG:4326', always_xy=True)
    Longitudes, Latitudes = conversor.transform(Nodos['Cordenada X'].tolist(), Nodos['Cordenada Y'].tolist())


    with config_powerfactory.escritura_en_bloque(app):
        for posicion, (i, Nodo) in enumerate(Nodos.iterrows()):
            Nombre=Nodo['Nombre']
            Nuevo_Nodo= red.CreateObject('ElmTerm', Nombre)
            Nuevo_Nodo.uknom=Nodo['Tensión']
            Nuevo_Nodo.GPSlon=Longitudes[posicion]
            Nuevo_Nodo.GPSlat=Latitudes[posicion]
