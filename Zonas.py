def Funcion(Fichero):
    import sys
    import config_powerfactory  # ruta de PowerFactory: ver config_powerfactory.py
    import powerfactory as pf
    from hojas_excel import leer_hoja
    app = pf.GetApplication()
    Zonas = leer_hoja(Fichero, 'Zonas')
    Folder_Zonas = app.GetDataFolder('ElmZone')
    for i, Zona in Zonas.iterrows():
        Nombre=Zona['Nombre']
        Zona_pf=Folder_Zonas.GetContents(Nombre + '.ElmZone')            
        if not Zona_pf:
            Zona_pf=Folder_Zonas.CreateObject('ElmZone',Nombre)
            Zona_pf.curscale=Zona['Factor']
        else:
             Zona_pf=Zona_pf[0]
               
    with config_powerfactory.modo_rapido(app):
        Nodos=app.GetCalcRelevantObjects('*.ElmTerm')
        with config_powerfactory.escritura_en_bloque(app):
            for Nodo in Nodos:
                Nodo.cpZone=Zona_pf

