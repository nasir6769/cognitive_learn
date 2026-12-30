from pathlib import Path
from lxml import etree as E
import zipfile,io,posixpath,re,copy
BASE=Path.home()/"Downloads/mini project 2026"
SRC=BASE/"CognitiveLearn_DSA_Final_Architecture.pptx"
OUT=BASE/"CognitiveLearn_DSA_Final_Student_Tutor.pptx"
APP=BASE/"CognitiveLearn_Simple"
assert SRC.stat().st_size==9999701
P="http://schemas.openxmlformats.org/presentationml/2006/main"; A="http://schemas.openxmlformats.org/drawingml/2006/main"; C="http://schemas.openxmlformats.org/drawingml/2006/chart"; R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"; PR="http://schemas.openxmlformats.org/package/2006/relationships"; X="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS={"p":P,"a":A,"c":C,"r":R,"pr":PR,"x":X}
def Q(ns,name):return f"{{{ns}}}{name}"
def xml(data):return E.fromstring(data)
def serialize(root):return E.tostring(root,encoding="UTF-8",xml_declaration=True,standalone=True)
def shape(root,i):return root.find("p:cSld/p:spTree",NS)[i]
def paras(node):return node.xpath("./p:txBody/a:p|./a:txBody/a:p",namespaces=NS)
def set_paragraph(p,new):
    ts=p.xpath(".//a:t",namespaces=NS)
    if not ts:
        r=E.SubElement(p,Q(A,"r"));ts=[E.SubElement(r,Q(A,"t"))]
    ts[0].text=new
    for t in ts[1:]:t.text=""
def set_text(node,new):
    vals=new.split("\n") if isinstance(new,str) else new
    pp=paras(node)
    assert len(pp)==len(vals),(len(pp),len(vals),["".join(p.xpath(".//a:t/text()",namespaces=NS)) for p in pp],vals)
    for p,v in zip(pp,vals):set_paragraph(p,v)
def set_table(root,i,matrix):
    t=shape(root,i).find(".//a:tbl",NS)
    rows=t.findall("a:tr",NS)
    assert len(rows)==len(matrix)
    for row,data in zip(rows,matrix):
        cells=row.findall("a:tc",NS);assert len(cells)==len(data)
        for cell,value in zip(cells,data):set_text(cell,value)
# Each index points to the original editable shape; preserve its exact geometry and styling.
M={
3:{10:"CognitiveLearn is a personal tutor for learning Data Structures and Algorithms (DSA).",12:"A correct answer can still be inefficient. The app helps students understand both correctness and code quality.",14:"It analyses C++ submissions, finds weak concepts and explains how to improve the solution.",16:"Students practise similar questions or move to harder challenges based on their progress."},
4:{10:"Provide 54 C++ problems across Arrays, Strings, Linked Lists, Stacks and Trees.",12:"Find coding mistakes and guide students towards more efficient solutions.",14:"Track seven learning indicators using real, consented submission history.",16:"Recommend related practice or a harder question and generate personal PDF reports."},
6:{11:["• Test whether submitted code is correct.","• Passing tests alone does not prove efficiency."],14:["• Show completed tasks and attempt counts.","• A score alone may not explain what to improve."],17:["• Help students with a current problem.","• A hint does not prove independent learning."],18:"CognitiveLearn combines testing, code coaching and personalized next questions."},
7:{9:"How can a DSA platform help a student identify mistakes, improve code quality and choose the right next question?",12:["• Submitted C++ function","• Test results and runtime","• Code structure and errors","• Hint use and attempt history"],15:["• Personal learning profile","• Step-by-step improvement advice","• Recommended practice or challenge"]},
8:{10:"1. Submit",11:"The student submits a C++ function. The local judge checks it using test cases.",13:"2. Analyse",14:"The coach checks correctness, code patterns, efficiency and weak concepts.",16:"3. Recommend",17:"Rules select improvement steps. Local Qwen prioritizes a reviewed tip.",19:"4. Improve",20:"Retry the same question or move to harder practice. Saved attempts show progress."},
9:{11:"React, JavaScript and Vite; FastAPI, PostgreSQL and SQLAlchemy; Clang C++17; Ollama with Qwen2.5.",14:"A development laptop with macOS, Python, Node.js and Clang. The local model is optional.",17:"54 authored questions, sample and hidden test cases, reference solutions, saved code and attempt results.",20:"Local access, optional analytics, restricted code editor, execution limits and checked AI responses."},
10:{11:["React and Vite","Problem selection, code editor, coach and profile"],14:["FastAPI and local C++17 judge","Validate requests, compile, run and check tests"],17:["PostgreSQL and rule-based coach; local Qwen2.5","Save attempts, analyse code and suggest practice"],20:"AI explains and prioritizes guidance. It cannot change the judge's result."},
11:{19:["React code editor","C++ submission"],21:["Selected problem","Sample or submit"],23:["Consent and hints","Learning history"],27:["FastAPI / Pydantic","Validate input"],29:["Submission ID","Prevent duplicates"],31:["Clang + Mac sandbox","C++17 tests"],33:["Verdict and runtime","Verified errors"],38:["PostgreSQL","Database"],39:["Saved code","Attempts and hints","Test results","Analytics choice"],41:"AI / Rules",43:["Code pattern","and error analysis"],45:["Seven indicators","Difficulty ladder"],47:["Ollama / Qwen2.5","Select a tip"],49:["Validate the tip","Safe fallback"],53:["Judge verdict","Test results"],55:["Personal profile","Saved solutions"],57:["Optimization advice","Weak concepts"],59:["Next question","PDF reports"],62:"54 problems and tests",63:"Concept and error map",64:"Reviewed hints and tips",67:"New submissions update the personal profile when analytics is enabled."},
12:{14:"Student",15:"Tutor service",16:"Choose problem and submit code",17:"View result and improve",18:"Solve the next question",19:"Analyse code and test results",20:"Recommend practice",21:"Only the student’s own saved progress is used; a fresh practice session starts from the starter code."},
13:{11:["• Browse the 54 questions by topic.","• Submit code and view test results.","• Get optimization feedback and practice.","• Save submitted code with consent.","• View history and download PDF reports."],14:["• Local execution with restricted input.","• Limit code execution time and resources.","• Prevent duplicate submission records.","• Keep grading independent from AI.","• Clear UI; fresh practice on reload."]},
14:{70:"Planned four-month timeline (M1–M4)."},
15:{16:"Literature, project scope and requirements.",21:"UI, database, problem bank and code judge.",26:"Coaching rules, Qwen tips and adaptive practice.",31:"Integration, testing, fixes and documentation.",37:"React interface, code editor and profile.",40:"Learning indicators, error patterns and evaluation.",43:"Local Qwen feedback and adaptive practice.",46:"FastAPI, PostgreSQL and C++ judge."},
16:{10:"Student applications",11:["• Learn DSA individually and practise C++ problems.","• Understand why a solution fails or is inefficient.","• Revisit submitted code, feedback and personal progress."],13:"Future applications",14:["• Placement and interview preparation.","• Targeted revision of weak DSA concepts.","• Extend to more topics and evaluate student outcomes."]},
17:{10:"Problem Bank",11:"40 core questions, 4 follow-up tasks and 10 challenges with sample and hidden tests.",13:"Code Evaluation",14:"Compile C++17, check output, measure solve time and show the verdict.",16:"Learning Profile",17:"Save consented code, attempts and results; calculate seven indicators and export reports.",19:"Adaptive Coach",20:"Find code issues, suggest concepts, validate Qwen tips and recommend the next problem."},
18:{9:"1. Judge",10:"Compile and test the C++ solution; record correctness and measured solve time.",11:"2. Analyse",12:"Inspect code patterns and verified errors; compare with the reviewed target approach.",13:"3. Guide",14:"Suggest improvements and topics to practise. Qwen selects an approved tip.",15:"4. Progress",16:"Retry a weak solution or recommend a harder task when the target approach is met."},
19:{10:"If evidence is insufficient, show counts instead of inventing a score."},
20:{9:"Incorrect solution",10:"Two Sum may return the same index twice. The checker identifies the actual mistake.",11:"Correct but slow",12:"A nested loop can pass all five tests but usually needs O(n²) time.",13:"Optimization",14:"Use a hash map to check the complement before inserting the current value: expected O(n) time.",15:"Next challenge",16:"When the reviewed target is met, recommend Subarray Sum Equals K (prefix sum + hash map).",17:"Tested example: wrong answer → correct nested loops → hash map → harder question."},
21:{10:"Controlled local tests of the student-only prototype."},
22:{10:"These tests check prototype functions, not learning gains or guaranteed production performance."},
23:{11:"Results are from controlled local tests and authored problem content, not a student study."},
24:{9:"Problem bank by type",10:"54 executable problems: 40 core questions, 4 follow-up tasks and 10 harder challenges.",11:"Reference C++ solutions passed all 54 sets of regular tests. Browser tests confirmed the coaching flow and saved history.",12:"The results show functional behavior. Real student learning outcomes have not yet been measured."},
25:{10:"Practice and Code Verdict",14:"Learning Profile and Next Task",17:"Actual local browser screenshots from a controlled demonstration; not real student outcomes."},
26:{11:["• A student receives a real verdict and clear improvement steps.","• The tutor recommends suitable practice and harder tasks.","• 54 reference solutions passed; saved history and PDF reports work."],14:["• Test learning improvement with consenting students.","• Extend the problem bank to more DSA topics.","• Develop a secure hosted version with broader execution isolation."]}
}
TABLES={
5:{9:[["Sl.No","Published year & author","Title","Methodology / Relevance","Drawback / Gap"],["1","2018 • Keuning et al.","Automated Feedback Generation for Programming Exercises","Review of automatic programming feedback","Hints still need verification"],["2","2020 • Price et al.","ProgSnap2: A Flexible Format for Programming Process Data","Records programming actions and attempts","Events need interpretation"],["3","2020 • Ghosh et al.","Context-Aware Attentive Knowledge Tracing","Uses past responses to estimate learning","Does not directly find code errors"],["4","2020 • Wang et al.","Neural Cognitive Diagnosis for Intelligent Education Systems","Studies performance by concept","Needs accurate concept labels"],["5","2023 • Kasneci et al.","ChatGPT for good? On opportunities and challenges of LLMs for education","Studies benefits and risks of LLMs","AI feedback needs checking"]]},
19:{9:[["Indicator","What the dashboard measures","Minimum sample"],["Conceptual understanding","Core questions solved; hint use tracked separately","3 core tasks"],["Retention","Independent passes on new tasks after 7 days","2 delayed tasks"],["Application","Independent passes on new related variants","2 variants"],["Efficiency","Automatic target alignment; real runtime recorded","2 accepted coached tasks"],["Error handling","Tagged errors followed by an accepted solution","2 tagged tasks"],["Learning progression","Change in independent solve rate between groups","3 tasks per period"],["Consistency and independence","Weekly tasks solved without recorded hints","3 tasks per week"]]},
21:{9:[["Test ID","Test scenario","Expected result","Actual result","Status"],["T01","54 reference solutions","All accepted","54/54 accepted","Pass"],["T02","Two Sum with repeated index","Detect error","Error verified","Pass"],["T03","Correct nested-loop solution","Suggest optimization","Hash map advised","Pass"],["T04","Correct hash-map solution","Target aligned","Next challenge","Pass"],["T05","Harder problem","Recommend prefix sum","Subarray Sum","Pass"],["T06","Reload / return to practice","Clean workspace","Reset verified","Pass"],["T07","Question history and reports","Save code and analysis","PDFs verified","Pass"],["T08","Invalid AI response","Reject unsafe tip","Invalid ID rejected","Pass"]]},
22:{9:[["Component / scenario","Verified evidence","Status"],["C++17 judge","54 reference solutions passed the regular cases","54 / 54"],["Adaptive coach","Wrong → brute force → hash map → harder task","Passed"],["Local application","React, FastAPI, PostgreSQL, Qwen and PDF flows","Passed"],["Educational evaluation","No consenting student outcome study yet","Not measured"]]},
23:{9:[["Problem bank","Count"],["Core questions","40"],["Follow-up / reassessment","4"],["Harder challenges","10"],["Total questions","54"],["Accepted references","54 / 54"]],10:[["Demo workflow","Result"],["Repeated index","Detected"],["Brute force","5/5; optimize"],["Hash map","5/5; target met"],["Next challenge","Subarray Sum"],["Personal reports","PDFs verified"]]}
}
# Notes explain actual evidence and limits instead of obsolete queue, instructor or classifier claims.
NOTES={
1:"Present CognitiveLearn as a student-only personal DSA tutor and explain the difference between passing tests and improving a solution.",
2:"Follow the existing presentation order. The demo shows practice, coaching, history and the personal learning profile.",
3:"The app evaluates an actual C++ function. A correct brute-force solution can still receive optimization advice. The personal tutor recommends the next appropriate practice.",
4:"The current bank has exactly 54 problems: 40 direct, 4 follow-ups and 10 challenges. The seven indicators are descriptive learning evidence, not validated psychological measurements.",
6:"Ordinary judges provide correctness. The current project adds a code-pattern coach, measured timings and a difficulty ladder. AI tips are checked; correctness is independent.",
7:"Input is a submitted function body, task ID and the optional learning analytics preference. Outputs are computed from actual tests, recognized patterns and consented history.",
8:"The app returns correctness immediately. Local Qwen then chooses among reviewed suggestions. Its reply is validated, with a deterministic fallback if unavailable. No model can change the verdict.",
9:"The current local Mac implementation uses actual Clang compilation, a restricted teaching C++ editor and macOS sandbox execution. This is a local prototype rather than a secure public multi-user deployment. SQLite is an optional portable fallback.",
10:"React/Vite is the frontend, FastAPI/Pydantic handles inputs, Clang and the sandbox evaluate programs, SQLAlchemy persists to PostgreSQL, and the rule-based coach uses reviewed targets and local Qwen2.5 feedback selection.",
11:"Architecture reflects the working simplified project. The student submits a function using React. FastAPI validates it, associates a request ID and runs Clang C++17 in a restricted macOS sandbox. Every regular test is checked independently; steady_clock measures solve time. When analytics is enabled, PostgreSQL saves attempts, exact submitted code, hints and results; the task bank is authored in Python. Rule-based code review, difficulty levels and learning metrics select candidate advice, with optional Qwen2.5 choosing a reviewed tip. Invalid AI output falls back. The UI presents the verdict and coaching and exports individual or overall PDFs. New practice starts fresh; saved history is separate.",
12:"The two labelled roles are the student and the software tutor service. The student chooses and solves problems; the service analyzes code and supplies guidance. There is no external reviewer or class dashboard. Analytics is optional.",
13:"Submission identifiers deduplicate attempts. The app does not persist unsaved practice drafts or sample runs as history. Exact submitted bodies are saved locally only with consent. The local sandbox has restricted input, process timeout, CPU and file limits; it is not a security guarantee for hostile public users.",
14:"Four-month planning timeline preserved as proposed relative months, not claims of actual dates.",
15:"Team responsibilities are assigned project roles. Frontend: Himani. Learning indicators/error patterns: Suvidhya. Qwen and adaptive recommendations: Kushagrah. Backend API/database/judge: Nasir. These are role assignments, not evidence of individual contribution.",
16:"Students can practise DSA, revisit their own solution histories and work on weak concepts. Future deployment or formal educational impact evaluation is not completed.",
17:"The authored Python problem bank has 54 executable tasks; Clang and a local sandbox return the deterministic verdict. The coach uses observed code structure and actual output, not an unverified language-model grade. The profile stores optional consented records.",
18:"Each submission has test outcomes, timing and code features. A nested pair scan suggests a stronger hash approach; the model receives the exact submitted code only for local prioritization of approved findings. The JSON selection is checked. Correct and target-aligned solutions can advance.",
19:"Thresholds come from main.py: 3 core tasks, 2 delayed, 2 transfers, 2 accepted coached tasks for efficiency, 2 tagged tasks, 3 per progression group, 3 weekly tasks. Efficiency is automatic target alignment, not a proof of complexity; measured time is shown for individual questions. No unavailable measurement is invented. Delayed retention requires real elapsed time.",
20:"Verified browser flow on an isolated test database: a buggy Two Sum answer was flagged for repeated index; the corrected nested-loop body passed 5/5 but still received optimization advice. The hash-map body passed 5/5 and larger no-match checks; the adaptive ladder selected Subarray Sum Equals K. The expected O(n) time assumes hash-table operations are expected constant time. Timing does not mathematically prove optimality.",
21:"Evidence: all 54 reference bodies passed in the expanded bank test_app.py. test_coach.py checked wrong, accepted nested loops, optimized hash, stronger challenge and invalid model replies. browser_history_test.mjs verified navigation and reload reset, exact saved code, report downloads and historical coaching.",
22:"Functional tests in test_app.py, test_coach.py, test_saved_history.py and browser UI tests ran in isolated test databases. Live local Qwen selected an approved tip in prior browser test. No real student outcome, classifier accuracy, or secure production isolation is claimed.",
23:"Bank counts from bank.py. All 54 reference bodies passed regular tests. The wrong-answer to brute-force to hash-map recommendation path was tested on Mac; both individual and overall PDFs have been verified. These are prototype function checks, not a learning-outcome study.",
24:"Editable chart data: 40 core tasks plus 14 additional tasks (4 follow-up + 10 challenge) = 54 total. Source: bank.py and reference test suite. A chart of authored practice content is not evidence of student effectiveness.",
25:"Screenshots captured after the redesigned UI was built, using a separate PostgreSQL test database with synthetic example submissions. Left: correct brute-force Two Sum and 5/5 judge result. Right: personal profile after the hash-map solution and recommendation of a harder question. Cropped for readability. No private real student records appear.",
26:"The prototype is a personal tutor with a real judge, adaptive coaching and saved history. Future work: more topics, independent student evaluation, robust hosted isolation and security; no claim that these are completed.",
27:"The references inform the design. The working prototype uses a hand-authored question bank, deterministic rules and a local Qwen2.5 model; no student dataset was used to train a classifier. Literature sources: https://doi.org/10.1145/3231711 ; https://doi.org/10.1145/3341525.3387373 ; https://arxiv.org/abs/2007.12324 ; https://arxiv.org/abs/1908.08733 ; https://doi.org/10.1016/j.lindif.2023.102274"
}
def set_notes(i,content,parts):
    rel=xml(parts[f"ppt/slides/_rels/slide{i}.xml.rels"])
    target=next(n.get("Target") for n in rel if n.get("Type","").endswith("/notesSlide"))
    name=posixpath.normpath(posixpath.join("ppt/slides",target))
    root=xml(parts[name])
    body=root.xpath(".//p:sp[p:nvSpPr/p:nvPr/p:ph[@type='body']]/p:txBody",namespaces=NS)[0]
    pp=body.findall("a:p",NS)
    # preserve the notes placeholder and existing font/layout, replace outdated text.
    head=copy.deepcopy(pp[0]);set_paragraph(head,"Notes")
    line=copy.deepcopy(pp[1] if len(pp)>1 else pp[0]);set_paragraph(line,content)
    for p in pp:body.remove(p)
    body.append(head);body.append(line)
    parts[name]=serialize(root)
def add_capture(root,rel,parts,key,path,frame,crop):
    tree=root.find("p:cSld/p:spTree",NS)
    used=[int(x.get("id")) for x in root.xpath(".//p:cNvPr",namespaces=NS)]
    pid=max(used)+1
    rid="rIdCognitive"+key
    media=f"ppt/media/cognitive_ui_{key}.png"
    parts[media]=path.read_bytes()
    E.SubElement(rel,Q(PR,"Relationship"),Id=rid,Type=R+"/image",Target="../media/"+Path(media).name)
    pic=E.SubElement(tree,Q(P,"pic"))
    n=E.SubElement(pic,Q(P,"nvPicPr"))
    E.SubElement(n,Q(P,"cNvPr"),id=str(pid),name="Actual local screenshot "+key)
    e=E.SubElement(n,Q(P,"cNvPicPr"));E.SubElement(e,Q(A,"picLocks"),noChangeAspect="1")
    E.SubElement(n,Q(P,"nvPr"))
    bf=E.SubElement(pic,Q(P,"blipFill"))
    b=E.SubElement(bf,Q(A,"blip"));b.set(Q(R,"embed"),rid)
    E.SubElement(bf,Q(A,"srcRect"),**{k:str(v) for k,v in zip(("l","t","r","b"),crop)})
    E.SubElement(E.SubElement(bf,Q(A,"stretch")),Q(A,"fillRect"))
    sp=E.SubElement(pic,Q(P,"spPr"));xf=E.SubElement(sp,Q(A,"xfrm"))
    x,y,w,h=(round(a*914400) for a in frame)
    E.SubElement(xf,Q(A,"off"),x=str(x),y=str(y));E.SubElement(xf,Q(A,"ext"),cx=str(w),cy=str(h))
    E.SubElement(E.SubElement(sp,Q(A,"prstGeom"),prst="rect"),Q(A,"avLst"))
with zipfile.ZipFile(SRC) as z:parts={name:z.read(name) for name in z.namelist()}
for i in range(1,28):
    name=f"ppt/slides/slide{i}.xml";root=xml(parts[name])
    for j,v in M.get(i,{}).items():set_text(shape(root,j),v)
    for j,m in TABLES.get(i,{}).items():set_table(root,j,m)
    if i==25:
        tree=root.find("p:cSld/p:spTree",NS)
        for idx in (16,15,12,11):tree.remove(tree[idx])
        relname="ppt/slides/_rels/slide25.xml.rels";rel=xml(parts[relname])
        add_capture(root,rel,parts,"practice",APP/"evidence/ppt-practice.png",(0.84,2.95,5.62,2.75),(18700,27700,2050,15700))
        add_capture(root,rel,parts,"profile",APP/"evidence/ppt-profile.png",(7.01,2.95,5.62,2.75),(2100,27700,2100,2780))
        parts[relname]=serialize(rel)
    if i in M or i in TABLES or i==25:parts[name]=serialize(root)
    if i in NOTES:set_notes(i,NOTES[i],parts)
# Update native chart cache AND embedded workbook, keeping the chart editable.
chartpath="ppt/slides/charts/chart1.xml";chart=xml(parts[chartpath])
chart.xpath(".//c:ser/c:tx//c:v",namespaces=NS)[0].text="Questions"
for e,v in zip(chart.xpath(".//c:ser/c:cat//c:v",namespaces=NS),["Core exercises","Additional tasks"]):e.text=v
for e,v in zip(chart.xpath(".//c:ser/c:val//c:v",namespaces=NS),["40","14"]):e.text=v
chart.xpath(".//c:valAx/c:scaling/c:max",namespaces=NS)[0].set("val","50")
chart.xpath(".//c:valAx/c:majorUnit",namespaces=NS)[0].set("val","10")
chart.xpath(".//c:dLbls/c:showVal",namespaces=NS)[0].set("val","1")
parts[chartpath]=serialize(chart)
wbpath="ppt/slides/charts/embeddings/package.xlsx"
with zipfile.ZipFile(io.BytesIO(parts[wbpath])) as z:wb={n:z.read(n) for n in z.namelist()}
s=xml(wb["xl/sharedStrings.xml"])
for e,v in zip(s.xpath(".//x:t",namespaces=NS),["Questions","Core exercises","Additional tasks"]):e.text=v
wb["xl/sharedStrings.xml"]=serialize(s)
s=xml(wb["xl/worksheets/sheet1.xml"])
for cell,val in [("B2","40"),("B3","14")]:s.xpath(f".//x:c[@r='{cell}']/x:v",namespaces=NS)[0].text=val
wb["xl/worksheets/sheet1.xml"]=serialize(s)
buf=io.BytesIO()
with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
    for n,b in wb.items():z.writestr(n,b)
parts[wbpath]=buf.getvalue()
# PNG is already declared in the original content types; all non-edited parts unchanged.
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as z:
    for n,b in parts.items():z.writestr(n,b)
with zipfile.ZipFile(OUT) as z:
 assert z.testzip() is None
 slide_names=[n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml",n)]
 assert len(slide_names)==27
 for n in slide_names:
    r=xml(z.read(n))
    texts=" ".join(r.xpath(".//a:t/text()",namespaces=NS))
    for bad in ["LIVE CAPTURE PENDING","Instructor","Judge0","Monaco","Random Forest","optional RF","508 / 508","queue submission"]:
        assert bad.lower() not in texts.lower(),(n,bad)
 print("Wrote",OUT.name,OUT.stat().st_size,"bytes, 27 slides.")
