from pathlib import Path
from lxml import etree as E
import zipfile,posixpath
BASE=Path.home()/"Downloads/mini project 2026"
DIR=BASE/"CognitiveLearn_Simple/presentation_build"
SRC=BASE/"CognitiveLearn_DSA_Final_Student_Tutor.pptx"
OUT=DIR/"Student_Tutor_UseCase_Reviewed.pptx"
P="http://schemas.openxmlformats.org/presentationml/2006/main";A="http://schemas.openxmlformats.org/drawingml/2006/main";R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS={"p":P,"a":A,"r":R}
def Q(ns,name):return f"{{{ns}}}{name}"
def add(parent,ns,tag,**attrs):return E.SubElement(parent,Q(ns,tag),**{k:str(v) for k,v in attrs.items()})
def emu(v):return str(round(v*914400))
def ser(root):return E.tostring(root,encoding="UTF-8",xml_declaration=True,standalone=True)
with zipfile.ZipFile(SRC) as z:parts={n:z.read(n) for n in z.namelist()}
path="ppt/slides/slide12.xml"
r=E.fromstring(parts[path]);tree=r.find("p:cSld/p:spTree",NS)
old=list(tree)
# Preserve BIT header/footer artwork, institutional text and conceptual modeling title only.
for i,s in enumerate(old):
    if i not in (0,1,7,8,9,10,11,12,13):tree.remove(s)
pid=max(int(n.get("id")) for n in r.xpath(".//p:cNvPr",namespaces=NS))+1
def nextid():
    global pid
    i=pid;pid+=1;return str(i)
DARK="28563D";GREEN="377A4A";MINT="DCF2D8";BG="F0F8EB";TEXT="1C3D2D";WHITE="FFFFFF"
def solid(parent,color):
    if color:add(add(parent,A,"solidFill"),A,"srgbClr",val=color)
    else:add(parent,A,"noFill")
def txbody(sh,lines,font=14.5,bold=True,color=TEXT,align="ctr",margin=.04):
    tx=add(sh,P,"txBody")
    add(tx,A,"bodyPr",lIns=emu(margin),rIns=emu(margin),tIns="0",bIns="0",anchor="ctr",wrap="square")
    add(tx,A,"lstStyle")
    if isinstance(lines,str):lines=[lines]
    for line in lines:
        p=add(tx,A,"p");pp=add(p,A,"pPr",algn=align);add(pp,A,"lnSpc").append(E.Element(Q(A,"spcPct"),val="100000"))
        rr=add(p,A,"r");rp=add(rr,A,"rPr",lang="en-US",sz=round(font*100),b="1" if bold else "0");solid(rp,color);add(rp,A,"latin",typeface="Times New Roman")
        add(rr,A,"t").text=line
        add(p,A,"endParaRPr",lang="en-US",sz=round(font*100))
def box(name,x,y,w,h,geom="roundRect",fill=MINT,stroke=GREEN,text=None,font=14.5,bold=True,color=TEXT,linew=1):
    s=add(tree,P,"sp");nv=add(s,P,"nvSpPr");cid=nextid();add(nv,P,"cNvPr",id=cid,name=name);add(nv,P,"cNvSpPr",txBox="1" if geom=="rect" and not fill and not stroke else "0");add(nv,P,"nvPr")
    sp=add(s,P,"spPr");xf=add(sp,A,"xfrm");add(xf,A,"off",x=emu(x),y=emu(y));add(xf,A,"ext",cx=emu(w),cy=emu(h))
    add(add(sp,A,"prstGeom",prst=geom),A,"avLst");solid(sp,fill)
    ln=add(sp,A,"ln",w=round(linew*12700));solid(ln,stroke)
    if text is not None:txbody(s,text,font,bold,color)
    return cid
def label(name,x,y,w,h,text,size=13.5,bold=True,color=TEXT,fill=None):
    return box(name,x,y,w,h,"rect",fill,None,text,size,bold,color,0)
def line(name,x1,y1,x2,y2,dash=False,arrow=False,color=GREEN,width=1.2):
    s=add(tree,P,"cxnSp");nv=add(s,P,"nvCxnSpPr");add(nv,P,"cNvPr",id=nextid(),name=name);add(nv,P,"cNvCxnSpPr");add(nv,P,"nvPr")
    sp=add(s,P,"spPr");flags={}
    if x2<x1:flags["flipH"]="1"
    if y2<y1:flags["flipV"]="1"
    xf=add(sp,A,"xfrm",**flags);add(xf,A,"off",x=emu(min(x1,x2)),y=emu(min(y1,y2)));add(xf,A,"ext",cx=emu(abs(x2-x1)),cy=emu(abs(y2-y1)))
    add(add(sp,A,"prstGeom",prst="line"),A,"avLst")
    ln=add(sp,A,"ln",w=round(width*12700));solid(ln,color)
    if dash:add(ln,A,"prstDash",val="dash")
    if arrow:add(ln,A,"tailEnd",type="arrow",w="med",len="med")
# Large light-green rounded system boundary, reference-like heading strap and clear actors.
box("UML system boundary",2.04,2.45,9.15,3.86,"roundRect",BG,GREEN,None,linew=1.45)
box("Use case diagram heading",4.02,2.02,5.24,.36,"roundRect",DARK,DARK,"CognitiveLearn DSA – Use Case Diagram",17,True,WHITE,1)
label("System label",2.15,2.49,8.92,.27,"Student learning system",15.5,True,DARK)
# Fan-out associations are behind use case shapes.
left_x,left_w=2.30,3.48;right_x,right_w=7.32,3.56;h=.46
ys=[2.81,3.38,3.95,4.52,5.09,5.66]
primary=[
 ("Browse DSA questions",ys[0]),("Submit C++ solution",ys[1]),("View coaching feedback",ys[2]),
 ("Try recommended task",ys[3]),("View history and profile",ys[4]),("Download PDF reports",ys[5])]
for name,y in primary:line("Student association – "+name,1.63,4.36,left_x,y+h/2,color=DARK,width=1.05)
# UML dependency directions: base includes required subtask; optional tip extends the base coaching case.
for i,sub in [(1,"Run C++ tests"),(2,"Analyse code and runtime"),(5,"Generate PDF report")]:
    y=ys[i]+h/2
    line("Include – "+sub,left_x+left_w,y,right_x,y,True,True,DARK,1.1)
    label("Include label "+sub,5.89,y-.22,1.29,.19,"«include»",10,False,DARK,BG)
# Optional approved-tip service; arrow points from extending use case to base use case.
tip_y=4.63
line("Extend – optional Qwen tip",right_x,tip_y+h/2,left_x+left_w,ys[2]+h/2,True,True,DARK,1.1)
label("Extend label",5.96,4.49,1.13,.19,"«extend»",10,False,DARK,BG)
# Qwen is a software actor external to the React/FastAPI tutor, not an instructor role.
line("Association – local AI service",right_x+right_w,tip_y+h/2,11.54,tip_y+h/2,color=DARK,width=1.1)
# Draw ovals over lines.
for name,y in primary:box("Use case – "+name,left_x,y,left_w,h,"ellipse",MINT,GREEN,name,14,True,TEXT,1)
for name,y in [("Run C++ tests",ys[1]),("Analyse code and runtime",ys[2]),("Select approved AI tip",tip_y),("Generate PDF report",ys[5])]:
    box("Use case – "+name,right_x,y,right_w,h,"ellipse",MINT,GREEN,name,14,True,TEXT,1)
# Condition and consent labels within the system.
label("Optional condition",7.60,5.10,3.0,.22,"Only when the local model is available",10.5,False,DARK)
label("Consent note",2.38,6.17,8.45,.12,"Submitted code and progress are saved only when learning analytics is enabled.",9.5,False,DARK)
# Student UML stick figure; head and line limbs are all editable PowerPoint shapes.
box("Student actor head",.97,3.75,.38,.38,"ellipse",None,DARK,linew=1.5)
line("Student actor body",1.16,4.13,1.16,4.72,color=DARK,width=1.7)
line("Student actor arms",.66,4.36,1.63,4.36,color=DARK,width=1.7)
line("Student actor left leg",1.16,4.72,.77,5.08,color=DARK,width=1.7)
line("Student actor right leg",1.16,4.72,1.54,5.08,color=DARK,width=1.7)
box("Student label",.45,5.14,1.42,.54,"roundRect",MINT,GREEN,["Student","(Learner)"],13,True,TEXT)
box("External software actor",11.54,4.48,1.46,.73,"roundRect",MINT,GREEN,["Ollama","Qwen2.5"],13.5,True,TEXT)
label("External role",11.48,5.24,1.58,.32,"Local AI service",10.5,False,DARK)
parts[path]=ser(r)
# Update the actual slide's notes, keep all other notes and slides byte-identical.
rel=E.fromstring(parts["ppt/slides/_rels/slide12.xml.rels"])
note=posixpath.normpath(posixpath.join("ppt/slides",next(n.get("Target") for n in rel if n.get("Type","").endswith("/notesSlide"))))
nr=E.fromstring(parts[note]);body=nr.xpath(".//p:sp[p:nvSpPr/p:nvPr/p:ph[@type='body']]/p:txBody",namespaces=NS)[0]
pp=body.findall("a:p",NS)
for p in pp:body.remove(p)
for content in ["Student use-case diagram: browse questions, submit code, view feedback, follow recommendations, see personal history and download reports.","The submit action includes deterministic C++ tests; coaching includes code and runtime analysis. Optional local Qwen2.5 tip selection extends coaching when the service is available. The model is a software service, not a second human role; it cannot alter the verdict. Reports and saved history use consented records."]:
    p=add(body,A,"p");run=add(p,A,"r");add(run,A,"t").text=content
parts[note]=ser(nr)
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as z:
    for name,content in parts.items():z.writestr(name,content)
with zipfile.ZipFile(OUT) as z:
    assert z.testzip() is None
    assert len([n for n in z.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml") and "/charts/" not in n])==27
    t=E.fromstring(z.read(path));print("Editable shapes:",len(t.xpath(".//p:sp",namespaces=NS)),"connectors:",len(t.xpath(".//p:cxnSp",namespaces=NS)))
    print("Output:",OUT,OUT.stat().st_size)
