#!/usr/bin/env python3
"""Read-only 2D PDF symbol template matching; quantities are proposed, not verified."""
import sys,json,base64,io,math
import fitz,cv2,numpy as np
from openpyxl import Workbook

def fail(message):
 print(json.dumps({'error':str(message)}));sys.exit(1)

def run(req):
 data=base64.b64decode(req['pdfBase64'],validate=True)
 if len(data)>12_000_000 or not data.startswith(b'%PDF-'):raise ValueError('PDF must be valid and at most 12 MB')
 doc=fitz.open(stream=data,filetype='pdf')
 if len(doc)>40:raise ValueError('Maximum 40 PDF pages per analysis')
 templates=req.get('templates',[])
 if not isinstance(templates,list) or len(templates)>20:raise ValueError('Maximum 20 symbol templates')
 if not templates:raise ValueError('Provide at least one PNG symbol template cropped from the drawing legend')
 prepared=[]
 for t in templates:
  code=str(t.get('itemCode','')).strip()[:80];label=str(t.get('description','')).strip()[:200]
  if not code or not label:raise ValueError('Every template needs itemCode and description')
  blob=base64.b64decode(t['pngBase64'],validate=True)
  if len(blob)>200_000:raise ValueError('Template PNG too large')
  img=cv2.imdecode(np.frombuffer(blob,np.uint8),cv2.IMREAD_GRAYSCALE)
  if img is None or min(img.shape)<8 or max(img.shape)>300:raise ValueError('Template must be a PNG between 8 and 300 pixels per dimension')
  prepared.append((code,label,img))
 rows=[];warnings=[]
 for page_no,page in enumerate(doc,1):
  scale=1.5
  pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=fitz.csGRAY,alpha=False)
  if pix.width*pix.height>18_000_000:raise ValueError('Drawing page too large for prototype processing')
  image=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width)
  for code,label,templ in prepared:
   if templ.shape[0]>image.shape[0] or templ.shape[1]>image.shape[1]:continue
   # Multi-scale correlation. A cropped symbol from the SAME PDF at the same render scale is most reliable.
   candidates=[]
   for factor in (0.9,1.0,1.1):
    tw=max(8,round(templ.shape[1]*factor));th=max(8,round(templ.shape[0]*factor))
    sample=cv2.resize(templ,(tw,th))
    if np.std(sample)<5:continue
    scores=cv2.matchTemplate(image,sample,cv2.TM_CCOEFF_NORMED)
    ys,xs=np.where(scores>=0.88)
    for y,x in zip(ys.tolist(),xs.tolist()):candidates.append((float(scores[y,x]),x,y,tw,th))
   candidates.sort(reverse=True)
   selected=[]
   for conf,x,y,w,h in candidates:
    cx=x+w/2;cy=y+h/2
    if all(abs(cx-(a[1]+a[3]/2))>max(w,a[3])*0.65 or abs(cy-(a[2]+a[4]/2))>max(h,a[4])*0.65 for a in selected):
     selected.append((conf,x,y,w,h))
    if len(selected)>=3000:break
   for conf,x,y,w,h in selected:
    rows.append({'drawing':req.get('drawingName','drawing.pdf'),'page':page_no,'item_code':code,'description':label,'quantity':1,'unit':'No.','confidence':round(conf,3),'x_pdf_points':round(x/scale,1),'y_pdf_points':round(y/scale,1),'approved':'NO','method':'PNG template correlation'})
   if not selected:warnings.append(f'No matches: {code} on page {page_no}')
 wb=Workbook();ws=wb.active;ws.title='Proposed Takeoff';columns=['drawing','page','item_code','description','quantity','unit','confidence','x_pdf_points','y_pdf_points','approved','method'];ws.append(columns)
 for row in rows:ws.append([row.get(c,'') for c in columns])
 note=wb.create_sheet('READ ME');note.append(['UNVERIFIED PROPOSED COUNTS - NOT PROEST IMPORT READY']);note.append(['Human estimator must review every detection and remove legend/title-block duplicates.']);note.append(['No automatic length/area measurement; no assembly matching; no Autodesk writes.']);note.append(['Template images should be cropped from the same drawing and rendered at comparable scale.'])
 out=io.BytesIO();wb.save(out)
 summary={}
 for r in rows:
  key=r['item_code'];summary[key]=summary.get(key,0)+1
 return {'status':'PROPOSED_NOT_APPROVED','pages':len(doc),'detections':len(rows),'countsByItemCode':summary,'warnings':warnings[:50],'sampleDetections':rows[:30],'excelBase64':base64.b64encode(out.getvalue()).decode(),'excelFilename':'Takeoff_Proposed_Review.xlsx','limitations':'Template correlation only. Legend/title blocks may be counted; false positives and misses possible. No automatic measurement or ProEst import.'}

if __name__=='__main__':
 try:print(json.dumps(run(json.load(sys.stdin))))
 except Exception as e:fail(e)
