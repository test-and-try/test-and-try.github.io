"""Affiches Résultats de TEST & TRY LAB. Dépendances : reportlab et PyMuPDF.
Lancer avec LATO_DIR pointant vers le dossier des fontes Lato.
Importer ce module, appeler start(), composer la zone centrale, puis finish().
"""
from pathlib import Path
import os
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A3
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
for n,w in [('L','400Regular'),('B','700Bold')]:fm.registerFont(TTFont(n,str(Path(os.getenv('LATO_DIR','/usr/share/fonts/truetype/artifacts/lato')) / ('Lato_'+w+'.ttf'))))
W,H=A3
ink='#123438';jade='#21695B';rust='#21695B';paper='#FBF5E9';white='#FFFFFF'
def rect(x,y,w,h,k):
 c.setFillColor(k);c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def line(x,y,X,Y,k,d=[]):
 c.setStrokeColor(k);c.setDash(d);c.setLineWidth(2);c.line(x,H-y,X,H-Y);c.setDash([])
def t(x,y,txt,z=16,k=ink,f='L',w=755):
 c.setFillColor(k);c.setFont(f,z)
 for l in simpleSplit(txt,f,z,w):
  c.drawString(x,H-y,l);y+=z*1.23
 return y
import fitz
from reportlab.lib.utils import ImageReader
root=os.getenv('RESULTATS_DIR','assets/posters/resultats')+'/'
def start(name,theme,title,sub,info):
 global c,path
 Path(root).mkdir(parents=True,exist_ok=True)
 path=root+name+'.pdf'
 c=Canvas(path,pagesize=A3);c.setTitle(title);c.setAuthor('TEST & TRY LAB')
 rect(0,0,W,H,paper);rect(0,0,W,183,jade)
 def row(y,txt,z,font='L'):
  if fm.stringWidth(txt,font,z)>755: raise ValueError(txt)
  t(42,y,txt,z,white,font)
 row(26,'TEST & TRY LAB     /     RÉSULTATS DE RECHERCHE     •     '+theme,13,'B')
 lines=title.split('|') if '|' in title else simpleSplit(title,'B',38,755)
 if len(lines)>2: raise ValueError(title)
 c.setTitle(title.replace('|',' '))
 for j,txt in enumerate(lines):row((88 if len(lines)==1 else 67)+40*j,txt,38,'B')
 row(140,sub,21)
 row(167,info,16)
def finish(title,note,source,link=None):
 rect(0,965,W,H-965,jade)
 assert t(42,1006,title,24,white,'B')<1040
 assert t(42,1036,note,17,white)<1099
 line(42,1091,798,1091,'#6DA696')
 t(42,1116,'SOURCES' if '1998' in source else 'SOURCE',12,'#D6F1E9','B')
 assert t(42,1139,source,14.5,white)<1191
 if link:c.linkURL(link,(42,7,800,93),relative=0)
 c.save()

def verifier(pdf):
 doc=fitz.open(pdf)
 if len(doc)!=1: raise ValueError('Une page A3 par affiche')
 p=doc[0]
 if abs(p.rect.width-W)>1 or abs(p.rect.height-H)>1: raise ValueError('Format A3 portrait requis')
 spans=[s for b in p.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].strip()]
 for lo,hi,size in [(19,32,13),(55,115,38),(137,144,21),(163,171,16),(998,1010,24),(1030,1086,17),(1110,1120,12),(1135,1185,14.5)]:
  selected=[s for s in spans if lo<=s['origin'][1]<=hi]
  if not selected or any(abs(s['size']-size)>.05 or 'Lato' not in s['font'] or (size in (38,24) and 'Bold' not in s['font']) for s in selected):
   raise ValueError(f'{pdf} — vérifier le niveau {size} pt')
 if not any(s['text'] in ('SOURCE','SOURCES') for s in spans): raise ValueError('Source absente')
 for s in spans:
  if s['bbox'][2]>W-18 or s['bbox'][3]>H: raise ValueError(s['text'])
 return p.get_pixmap(matrix=fitz.Matrix(1.25,1.25))

if __name__=='__main__':
 import sys
 for pdf in sys.argv[1:]:
  pix=verifier(pdf)
  pix.save(str(Path(pdf).with_suffix('.jpg')),jpg_quality=91)
  print('OK',pdf)
