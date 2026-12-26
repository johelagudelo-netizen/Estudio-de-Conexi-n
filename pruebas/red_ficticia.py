# Crea un Excel de entrada con una red inventada del tamaño de un estudio real (2.100 líneas, 2.177 nodos, 150 cargas)
import random, sys, openpyxl
random.seed(1); w = openpyxl.Workbook(); w.remove(w.active)
def hoja(titulo, *filas):
    h = w.create_sheet(titulo); [h.append(f) for f in filas]; return h
hoja('Tipo_Líneas', ('Nombre','Voltaje Nominal','Corriente Nominal','Tipo','R1','X1','R0','X0','Fases'), *[('Cable %d' % i, 13.8, .2+i/50, 1, .5/i, .68, .5/i, .68, 3) for i in range(1, 20)])
hoja('Tipo_Transformadores', ('Nombre','Tecnología','Potencia','Tensión Alta','Tensión Baja','Vcc','Pérdidas Cobre','Vcc0','Conexión Alta','Conexión Baja','Desfase Horario'), ('Tipo 6 MVA',3,6.4,34.5,13.8,7.9,30,7.1,'D','YN',5), ('Tipo Planta',3,1.5,13.8,.8,3,.1,3,'D','YN',5))
def ancha(h): h.cell(1, 16384).number_format = '0.0'     # como en los libros reales: la hoja llega hasta la última columna
ancha(hoja('Escenarios', ('Hora','Nombre Escenario'), *[(h, 'Con Sol' if 6 <= h < 18 else 'Sin Sol') for h in range(24)]))
ancha(hoja('Char_Tiempo', ('Hora','PA NORTE','PR NORTE','PA SUR','PR SUR'), *[(h, 1+h/24, .3+h/90, 6-h/10, 1.5-h/50) for h in range(24)]))
nodos = ['Barra_34.5', 'Barra_13.8'] + ['N%05d' % i for i in range(2175)]
hoja('Transformadores', ('Nombre','Tipo','Nodo Alta','Nodo Baja','Tensión Alta','Tensión Baja','Transformadores Paralelo'), ('Trafo Principal','Tipo 6 MVA','Barra_34.5','Barra_13.8',34.5,13.8,1))
hoja('Líneas', ('NOMBRE','NODO1','NODO2','CONDUCTOR','LONGITUD'), *[('L%05d' % i, nodos[1 + int(i*random.random()) if i else 1], nodos[i+2], 'Cable %d' % random.randint(1, 19), random.randint(1, 900)) for i in range(2100)])
hoja('Zonas', ('Nombre','Factor'), ('Zona Ficticia', 1))
hoja('Nodos', ('Nombre','Cordenada X','Cordenada Y','Tensión'), *[(n, 1040000+random.random()*9000, 1260000+random.random()*9000, 34.5 if i == 0 else 13.8) for i, n in enumerate(nodos)])
hoja('Cargas', ('NOMBRE','Nodo','Circuito_Activa','Circuito_Reactiva','%_Activa','%_Reactiva'), *[(70000+i, random.choice(nodos[2:]) if i % 3 else 90000+i, 'PA '+c, 'PR '+c, 1/150, 1/150) for i, c in ((i, random.choice(('NORTE','SUR'))) for i in range(150))])
hoja('Alimentador', ('Nombre',), ('Barra_34.5',))
hoja('Proyecciones_Demanda', ('AÑO','Media'), *[(a, (a-2024)*.015) for a in range(2024, 2029)])
w.save(sys.argv[1])
