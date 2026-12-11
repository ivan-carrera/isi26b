"""Exporta únicamente preparación y respuestas etiquetadas; no exporta las pruebas."""
import sys
from pathlib import Path
import nbformat
p=Path(sys.argv[1]).resolve(); n=nbformat.read(p,as_version=4)
celdas=[c.source for c in n.cells if c.cell_type=='code' and set(c.metadata.get('tags',[]))&{'preparacion','respuesta'}]
# La preparación busca la raíz desde el directorio de trabajo del IDE/terminal.
(p.parent/'implementacion.py').write_text('\n\n'.join(celdas)+'\n',encoding='utf-8')
print(p.parent/'implementacion.py')
