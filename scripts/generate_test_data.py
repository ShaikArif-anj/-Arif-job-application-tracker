"""Generate fictional resumes and job data; never uses real personal information."""
from pathlib import Path
from datetime import date, timedelta
import csv, random, zipfile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]/"test_data"
valid=ROOT/"resumes"/"valid"; edge=ROOT/"resumes"/"edge_cases"; jd=ROOT/"job_descriptions"
for p in [valid,edge,jd]: p.mkdir(parents=True,exist_ok=True)
rng=random.Random(42)
roles=["Python Developer","Data Analyst","QA Tester","Frontend Developer","IT Support Engineer"]
skills=[["Python","FastAPI","SQL"],["SQL","Excel","Python"],["Testing","API testing","Python"],["HTML","CSS","JavaScript"],["Windows","ITIL","PowerShell"]]
for i in range(1,21):
    role=roles[(i-1)%len(roles)]; s=skills[(i-1)%len(roles)]
    out=valid/f"resume_{i:02d}.pdf"; c=canvas.Canvas(str(out),pagesize=A4)
    w,h=A4
    c.setFillColorRGB(.15,.20,.35); c.setFont("Helvetica-Bold",22); c.drawString(40,h-55,f"Fictional Candidate {i:02d}")
    c.setFont("Helvetica",13); c.drawString(40,h-80,role)
    c.setFont("Helvetica",9);c.drawString(40,h-102,"TEST DATA ONLY - fictional identity; not a real resume")
    c.line(40,h-117,w-40,h-117)
    if i%2==0:
        c.setFillColorRGB(.92,.94,.98);c.rect(40,h-410,170,276,fill=1,stroke=0)
        c.setFillColorRGB(.15,.20,.35);c.setFont("Helvetica-Bold",12);c.drawString(52,h-155,"SKILLS")
        for n,t in enumerate(s):c.setFont("Helvetica",11);c.drawString(52,h-180-n*22,t)
        x=230
    else:
        x=40;c.setFont("Helvetica-Bold",12);c.drawString(x,h-155,"SKILLS")
        c.setFont("Helvetica",11);c.drawString(x,h-178,", ".join(s))
    c.setFont("Helvetica-Bold",12);c.drawString(x,h-220,"EXPERIENCE")
    c.setFont("Helvetica",11)
    for n,t in enumerate([f"{i%5+1} years simulated experience","Fictional Example Studio",f"Practice project using {s[0]}"]):
        c.drawString(x,h-246-n*21,t)
    c.setFont("Helvetica-Bold",12);c.drawString(x,h-330,"EDUCATION");c.setFont("Helvetica",11);c.drawString(x,h-355,"Example Institute - fictional qualification")
    c.save()
with (ROOT/"applications.csv").open("w",newline="",encoding="utf-8") as f:
    writer=csv.DictWriter(f,fieldnames=["company","role","date_applied","status","resume_file"]);writer.writeheader()
    for i in range(30):
        writer.writerow(dict(company=f"Fictional Company {i+1:02d}",role=roles[i%5],date_applied=date.today()-timedelta(days=rng.randint(0,89)),status=["Applied","Interview","Offer","Rejected"][i%4],resume_file=f"resume_{i%20+1:02d}.pdf"))
for i in range(10):
    (jd/f"jd_{i+1:02d}.txt").write_text(f"FICTIONAL JOB DESCRIPTION\nRole: {roles[i%5]}\nSkills: {', '.join(skills[i%5])}\nResponsibilities: build, test, document and collaborate.\n",encoding="utf-8")
(edge/"corrupt.pdf").write_bytes(b"%PDF-1.4\nBroken test document.")
with zipfile.ZipFile(edge/"resume.docx","w") as z:
    z.writestr("[Content_Types].xml",'<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
    z.writestr("_rels/.rels",'<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
    z.writestr("word/document.xml",'<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Fictional invalid upload test</w:t></w:r></w:p></w:body></w:document>')
image=Image.new("RGB",(900,1200),"white");d=ImageDraw.Draw(image)
d.text((90,90),"FICTIONAL SCANNED RESUME\n\nCandidate Scan 01\nRole: Data Analyst\nSkills: SQL, Excel, Python\n\nTest data only.",fill="black",spacing=15)
image.save(edge/"scanned_resume.pdf","PDF",resolution=120)
# Oversized valid PDF: insert a large PDF comment before the final EOF, preserving earlier xref offsets.
raw=(valid/"resume_01.pdf").read_bytes()
last=raw.rfind(b"%%EOF")
(edge/"big_resume.pdf").write_bytes(raw[:last]+b"%"+b"x"*(5*1024*1024)+b"\n"+raw[last:])
(ROOT/"bad_status.csv").write_text("company,role,date_applied,status\nFictional Bad Status,Tester,"+str(date.today())+",Maybe\n",encoding="utf-8")
print("Generated 20 valid resumes, 30 applications, 10 JDs and edge cases.")
