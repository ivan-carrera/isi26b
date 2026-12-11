"""Utilidades compartidas. No contienen soluciones de los laboratorios."""
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from tempfile import TemporaryDirectory
from copy import deepcopy
import csv, json, math, os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from IPython.display import display

def leer_registros(ruta,nombre):
    with open(ruta+'/'+nombre+'.csv',encoding='utf-8',newline='') as f: return list(csv.DictReader(f))

def leer_tabla_pandas(ruta,nombre,fechas=None):
    return pd.read_csv(ruta/(nombre+'.csv'),parse_dates=fechas)

def dinero(valor):
    return Decimal(str(valor)).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)

def lanza(tipo,funcion,*args,**kwargs):
    try: funcion(*args,**kwargs)
    except tipo: return True
    return False
