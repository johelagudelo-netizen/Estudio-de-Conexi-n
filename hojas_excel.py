# -*- coding: utf-8 -*-
"""Lectura y escritura rápida de los libros de Excel."""
import functools
import math
import os
import re
import time


@functools.lru_cache(maxsize=16)
def _leer(fichero, hoja, fecha, tamaño):
    import pandas as pd
    return pd.read_excel(fichero, sheet_name=hoja).dropna(axis=1, how='all')


def leer_hoja(fichero, hoja):
    """Hoja como DataFrame, sin las columnas vacías. Mientras el archivo no cambie se lee una sola vez.

    Algunas hojas llegan hasta la columna 16.384 aunque solo usen unas pocas: leerlas es lento.
    """
    datos = os.stat(fichero)
    return _leer(fichero, hoja, datos.st_mtime_ns, datos.st_size).copy()


def _titulo_valido(titulo, usados):
    """Excel no admite títulos de más de 31 letras, repetidos ni con []:*?/\\"""
    titulo = re.sub(r'[\[\]:*?/\\]', '-', titulo)
    corto, n = titulo[:31], 1
    while corto.lower() in usados:
        n += 1
        corto = titulo[:31 - len(str(n)) - 1] + '~' + str(n)
    usados.add(corto.lower())
    return corto


def guardar_hojas(ruta, hojas):
    """Guarda [(título, DataFrame), ...] en un libro nuevo y devuelve la ruta usada.

    Escribe el mismo contenido que DataFrame.to_excel(index=False) en cerca de un tercio del tiempo.
    """
    import xlsxwriter
    libro = xlsxwriter.Workbook(ruta)
    usados = set()
    for titulo, datos in hojas:
        hoja = libro.add_worksheet(_titulo_valido(titulo, usados))
        for j, columna in enumerate(datos.columns):
            hoja.write_string(0, j, str(columna))
            for i, valor in enumerate(datos.iloc[:, j].tolist(), 1):
                if isinstance(valor, str):
                    hoja.write_string(i, j, valor)
                elif valor is None or valor != valor:       # sin dato (NaN): celda vacía
                    continue
                elif math.isinf(valor):
                    hoja.write_string(i, j, str(valor))
                else:
                    hoja.write_number(i, j, valor)
    try:
        libro.close()
    except xlsxwriter.exceptions.FileCreateError:
        # Casi siempre es que el archivo está abierto en Excel: se guarda con la hora en el nombre
        # para no perder el cálculo.
        base, extension = os.path.splitext(ruta)
        ruta = libro.filename = base + time.strftime(' %Y-%m-%d %H.%M.%S') + extension
        libro.close()
    return ruta
