def Funcion(Fichero):
    import sys
    import config_powerfactory  # ruta de PowerFactory: ver config_powerfactory.py
    import powerfactory as pf
    from hojas_excel import leer_hoja
    app = pf.GetApplication()
    Nodo_Alimentador = leer_hoja(Fichero, 'Alimentador')
    Valor=Nodo_Alimentador['Nombre'][0]
    print(Valor)


    Folder_Feeder = app.GetDataFolder('ElmFeeder')

    Nodo=app.GetCalcRelevantObjects(Valor + '.ElmTerm')[0]
    Feeder=Folder_Feeder.CreateObject('ElmFeeder', 'Feeder_Proyecto')
    Feeder.irVolt=0
    Feeder.ilVolt=0
    Feeder.operRadial=1
    Nombre_Feeder=Feeder.loc_name


    Cub=Nodo.GetContents()[0]
    Feeder.obj_id=Cub
    Herramienta_Graficos=app.GetFromStudyCase('ComSgllayout')
    Herramienta_Graficos.iAction=0
    Herramienta_Graficos.iGenType=3
    Herramienta_Graficos.pFeeders=Feeder
    Herramienta_Graficos.Execute()
    Folder_Diagramas=app.GetProjectFolder('dia')
    Grafico_Feeder=Folder_Diagramas.GetContents(Nombre_Feeder + '.IntGrfnet')[0]
    Grafico_Grid=Folder_Diagramas.GetContents('Grid.IntGrfnet')[0]
    with config_powerfactory.modo_rapido(app):
        for i in Grafico_Grid.GetContents():
            i.Delete()
        Grafico_Grid.PasteCopy(Grafico_Feeder.GetContents())


    Conectados=Nodo.GetConnectedElements()
    Grafico_Nodo_AL=Grafico_Grid.GetContents(Valor + '_Graph.IntGrf')[0]
    X_Grafico_Nodo_AL=Grafico_Nodo_AL.GetAttribute('rCenterX')
    Y_Grafico_Nodo_AL=Grafico_Nodo_AL.GetAttribute('rCenterY')
    for i in Conectados:
        Tipo=i.GetClassName()
        Nombre=i.GetAttribute('loc_name')
        if Tipo == 'ElmLod':
            Nueva_Carga_grafico=Grafico_Grid.CreateObject('IntGrf',Nombre)
            Nueva_Carga_grafico.rCenterX=X_Grafico_Nodo_AL
            Nueva_Carga_grafico.rCenterY=Y_Grafico_Nodo_AL
            Nueva_Carga_grafico.pDataObj=i
            Nueva_Carga_grafico.sSymNam='d_load'
            Nueva_Carga_grafico.iRot=0




