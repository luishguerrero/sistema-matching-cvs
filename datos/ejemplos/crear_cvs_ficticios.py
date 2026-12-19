import sys
from pathlib import Path
from docx import Document
sys.path.insert(0, str(Path(__file__).parent))
from cvs_ficticios import CVS

def crear(carpeta, cvs=CVS):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    for cv in cvs:
        doc = Document()
        for linea in cv['lineas']:
            doc.add_paragraph(linea)
        doc.save(carpeta / cv['archivo'])
    return [carpeta / cv['archivo'] for cv in cvs]
if __name__ == '__main__':
    for ruta in crear('datos/cvs'):
        print(f'Creado: {ruta}')
