"""Comprueba las celdas de respuesta con pruebas externas. Ejecutar solo código de confianza o en aislamiento."""
from pathlib import Path
import argparse, json, os, traceback, sys
import nbformat

def evaluar(ruta,privadas=False):
    raiz=Path(__file__).resolve().parents[1]
    publicas=json.loads((raiz/'utilidades/pruebas_publicas.json').read_text(encoding='utf-8'))
    slug=ruta.parent.name
    if slug not in publicas: raise ValueError(f'Carpeta de laboratorio no reconocida: {slug}')
    n=nbformat.read(ruta,as_version=4); espacio={'__name__':'__main__'}; resultados=[]
    prep=[c.source for c in n.cells if c.cell_type=='code' and 'preparacion' in c.metadata.get('tags',[])]
    # Usar preparación canónica de este repositorio, no una preparación alterada por el estudiante.
    canon=nbformat.read(raiz/'laboratorios'/slug/'laboratorio.ipynb',as_version=4)
    prep=[c.source for c in canon.cells if c.cell_type=='code' and 'preparacion' in c.metadata.get('tags',[])]
    anterior=Path.cwd(); os.chdir(raiz)
    try:
        for s in prep: exec(compile(s,'preparacion','exec'),espacio)
        errores={}
        for c in n.cells:
            tags=c.metadata.get('tags',[])
            if c.cell_type=='code' and 'respuesta' in tags:
                num=next((int(t.split('-')[1]) for t in tags if t.startswith('ejercicio-')),0)
                try: exec(compile(c.source,f'ejercicio-{num}','exec'),espacio)
                except Exception as e: errores[num]=str(e)
        privadas_cod={}
        if privadas:
            p=raiz/'laboratorios'/slug/'pruebas_privadas.json'; privadas_cod={r['ejercicio']:r['codigo'] for r in json.loads(p.read_text(encoding='utf-8'))}
        for j,pub in enumerate(publicas[slug],1):
            for tipo,codigo in [('publica',pub)]+([('privada',privadas_cod[j])] if privadas else []):
                try:
                    if j in errores: raise RuntimeError(errores[j])
                    exec(compile(codigo,f'{tipo}-{j}','exec'),espacio)
                    resultados.append(dict(ejercicio=j,tipo=tipo,ok=True))
                except Exception as e: resultados.append(dict(ejercicio=j,tipo=tipo,ok=False,error=f'{type(e).__name__}: {e}'))
    finally: os.chdir(anterior)
    return resultados

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('notebook',type=Path); p.add_argument('--privadas',action='store_true'); args=p.parse_args(); ruta=args.notebook.resolve(); r=evaluar(ruta,args.privadas)
    print(json.dumps(r,ensure_ascii=False,indent=2)); print(f'{sum(x["ok"] for x in r)}/{len(r)} bloques aprobados'); sys.exit(0 if all(x['ok'] for x in r) else 1)
