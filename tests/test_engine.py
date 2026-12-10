import unittest,io,base64,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import fitz,cv2,numpy as np
from takeoff_engine import run
class EngineTest(unittest.TestCase):
 def test_pdf_template_count(self):
  d=fitz.open();p=d.new_page(width=300,height=300)
  for x,y in [(70,70),(180,180)]:
   p.draw_rect(fitz.Rect(x,y,x+20,y+20),color=(0,0,0),width=2)
   p.draw_line((x,y),(x+20,y+20),color=(0,0,0),width=2)
  pdf=d.tobytes();d.close()
  d=fitz.open(stream=pdf,filetype='pdf');pix=d[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5),colorspace=fitz.csGRAY,alpha=False)
  image=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width)
  # Crop one example; the detector should find at least its original position.
  crop=image[100:140,100:140];ok,encoded=cv2.imencode('.png',crop);self.assertTrue(ok)
  result=run({'pdfBase64':base64.b64encode(pdf).decode(),'drawingName':'test.pdf','templates':[{'itemCode':'X','description':'Symbol','pngBase64':base64.b64encode(encoded).decode()}]})
  self.assertGreaterEqual(result['countsByItemCode'].get('X',0),1)
  self.assertEqual(result['status'],'PROPOSED_NOT_APPROVED')
  self.assertTrue(base64.b64decode(result['excelBase64']).startswith(b'PK'))
if __name__=='__main__':unittest.main()
