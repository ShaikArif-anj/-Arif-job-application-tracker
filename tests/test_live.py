"""Run against localhost. Each pass creates and cleans up its own test records."""
import unittest
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4
import httpx

ROOT=Path(__file__).resolve().parents[1]/"test_data"/"resumes"
BASE="http://127.0.0.1:8002"
class LiveTests(unittest.TestCase):
    def test_complete_flow(self):
        with httpx.Client(base_url=BASE,timeout=30) as c:
            self.assertEqual(c.get("/health").status_code,200)
            before=c.get("/dashboard").json()
            ids=[]
            name="TEST-"+uuid4().hex
            data=dict(company=name,role="Tester",date_applied=str(date.today()),status="Applied")
            try:
                for invalid in [{**data,"status":"Maybe"},{**data,"company":""},{**data,"date_applied":str(date.today()+timedelta(days=1))}]:
                    self.assertEqual(c.post("/applications",json=invalid).status_code,422)
                self.assertEqual(c.get("/dashboard").json(),before)
                for _ in range(2):
                    r=c.post("/applications",json=data);self.assertEqual(r.status_code,201,r.text);ids.append(r.json()["id"])
                a,b=ids
                self.assertEqual(c.get(f"/applications/{a}").json()["company"],name)
                self.assertEqual(len(c.get("/applications",params={"company":name[5:],"status":"Applied"}).json()),2)
                self.assertEqual(c.get("/dashboard").json()["total"],before["total"]+2)
                self.assertEqual(c.get("/dashboard").json()["Applied"],before["Applied"]+2)
                for id,fn in [(a,"resume_01.pdf"),(b,"resume_02.pdf")]:
                    body=(ROOT/"valid"/fn).read_bytes()
                    r=c.post(f"/applications/{id}/resume",files={"file":("resume.pdf",body,"application/pdf")})
                    self.assertEqual(r.status_code,200,r.text)
                    self.assertEqual(c.get(f"/applications/{id}/resume").content,body)
                for fn,mime,expected in [("resume.docx","application/vnd.openxmlformats-officedocument.wordprocessingml.document",400),("corrupt.pdf","application/pdf",400),("big_resume.pdf","application/pdf",400),("scanned_resume.pdf","application/pdf",200)]:
                    r=c.post(f"/applications/{a}/resume",files={"file":(fn,(ROOT/"edge_cases"/fn).read_bytes(),mime)})
                    self.assertEqual(r.status_code,expected,r.text)
                self.assertEqual(c.get(f"/applications/{b}/resume").content,(ROOT/"valid"/"resume_02.pdf").read_bytes())
                self.assertEqual(c.put(f"/applications/{a}",json={**data,"status":"Offer"}).status_code,200)
                self.assertEqual(c.get("/dashboard").json()["Offer"],before["Offer"]+1)
                self.assertEqual(c.delete(f"/applications/{a}").status_code,200)
                self.assertEqual(c.get(f"/applications/{a}").status_code,404)
                self.assertEqual(c.get(f"/applications/{a}/resume").status_code,404)
                ids.remove(a)
            finally:
                for id in ids:c.delete(f"/applications/{id}")
            self.assertEqual(c.get("/dashboard").json(),before)

if __name__=="__main__":
    unittest.main(verbosity=2)
