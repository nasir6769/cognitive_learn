"""Small dependency-free printable PDF writer for local learning reports."""
import textwrap, datetime

def plain(s):
    return str(s).replace("μ","u").replace("µ","u").replace("²","^2").replace("³","^3").replace("—","-").replace("–","-").replace("→","->").replace("’","'").replace("“",'"').replace("”",'"').encode("latin-1","replace").decode("latin-1")

def esc(s):
    return plain(s).replace("\\","\\\\").replace("(","\\(").replace(")","\\)")

class Report:
    def __init__(self,title,subtitle):
        self.title=title
        self.subtitle=subtitle
        self.pages=[]
        self.new_page()
    def new_page(self):
        self.lines=[]
        self.pages.append(self.lines)
        self.y=710
    def line(self,text="",bold=False,size=10,color="0.13 0.21 0.29",indent=0):
        width=max(35,int((496-indent)/(size*0.53)))
        chunks=textwrap.wrap(plain(text),width=width,break_long_words=True,break_on_hyphens=False) or [""]
        for chunk in chunks:
            if self.y<70:self.new_page()
            self.lines.append(f"BT /{'F2' if bold else 'F1'} {size} Tf {color} rg 1 0 0 1 {49+indent} {self.y} Tm ({esc(chunk)}) Tj ET")
            self.y-=size+5
    def heading(self,text):
        if self.y<105:self.new_page()
        self.y-=9
        self.line(text,True,13,"0.08 0.42 0.39")
    def pdf(self):
        objs=[None,b"",b"",b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"]
        refs=[]
        for index,lines in enumerate(self.pages,1):
            pageid=len(objs);streamid=pageid+1;refs.append(f"{pageid} 0 R")
            header=[
              "0.09 0.25 0.35 rg 0 751 595 91 re f",
              "BT /F2 18 Tf 1 1 1 rg 1 0 0 1 49 808 Tm (CognitiveLearn DSA) Tj ET",
              f"BT /F2 13 Tf 1 1 1 rg 1 0 0 1 49 783 Tm ({esc(self.title)}) Tj ET",
              f"BT /F1 9 Tf 0.77 0.9 0.9 rg 1 0 0 1 49 766 Tm ({esc(self.subtitle[:100])}) Tj ET",
              "0.84 0.89 0.92 RG 49 46 m 546 46 l S",
              f"BT /F1 8 Tf 0.38 0.46 0.52 rg 1 0 0 1 49 32 Tm (Local learning prototype | {esc(datetime.datetime.now().strftime('%d %b %Y'))} | Page {index}/{len(self.pages)}) Tj ET"]
            content="\n".join(header+lines).encode("latin-1")
            objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {streamid} 0 R >>".encode())
            objs.append(f"<< /Length {len(content)} >>\nstream\n".encode()+content+b"\nendstream")
        objs[1]=b"<< /Type /Catalog /Pages 2 0 R >>"
        objs[2]=f"<< /Type /Pages /Kids [{' '.join(refs)}] /Count {len(refs)} >>".encode()
        out=bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets=[0]
        for i,obj in enumerate(objs[1:],1):
            offsets.append(len(out));out+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
        offset=len(out)
        out+=f"xref\n0 {len(objs)}\n0000000000 65535 f \n".encode()
        for x in offsets[1:]:out+=f"{x:010d} 00000 n \n".encode()
        out+=f"trailer\n<< /Size {len(objs)} /Root 1 0 R >>\nstartxref\n{offset}\n%%EOF\n".encode()
        return bytes(out)

def score(v):return "Not measured" if v is None else str(v)+"%"
def attempt_line(entry):
    a=entry["analysis"]
    t=a.get("runtime")
    return f'{entry["verdict"]} | {entry["passed"]}/{entry["total"]} tests | {"Hint used" if entry["hint"] else "No prior platform hint"}'+(f' | median {t["median_us"]:.3f} us' if t else "")
def question_pdf(d):
    r=Report("Question analysis",d["title"]+" | "+d["topic"])
    r.heading(d["title"])
    r.line("Concept: "+d["concept"],True)
    r.line("Reference complexity: "+d["reference_complexity"]+" (target only; not a measured Big-O).")
    r.line(f"Recorded submissions: {d['attempts']} | accepted: {d['accepted_attempts']} | best: {score(d['best_score'])}")
    latest=d.get("latest")
    if not latest:
        r.line("No consented submitted evidence exists for this question.")
    else:
        a=latest["analysis"]
        r.heading("Selected submission")
        r.line(attempt_line(latest),True)
        r.heading("Saved submitted function body")
        if latest.get("source_code") is not None:
            for line in latest["source_code"].splitlines():r.line(line,indent=8,size=9)
        else:r.line("Source was not saved when this older submission was made.")

        r.line(a["diagnosis"])
        r.line("Next step: "+a["next_step"])
        r.line("Reviewed guidance: "+a["reviewed_tip"])
        t=a.get("runtime")
        coach=a.get("coach")
        if coach:
            r.heading("Personalized solution coach")
            r.line(coach["status"],True);r.line(coach["headline"])
            r.line("Detected approach: "+coach["approach"])
            for finding in coach["findings"]:
                r.line(finding["title"]+" - "+finding["concept"],True)
                r.line("Evidence: "+finding["evidence"],indent=8)
                r.line("Improve: "+finding["change"],indent=8)
            if coach.get("ai"):r.line("Tutor priority: "+coach["ai"]["focus"]["change"]+" ("+coach["ai"]["source"]+")")
            if coach.get("benchmark"):
                r.line("Larger-input scaling observations:",True)
                for b in coach["benchmark"]:
                    duration="not measured" if b["runtime_ns"] is None else f"{b['runtime_ns']/1000000:.3f} ms"
                    r.line(f"n={b['size']}: {b['status']}; {duration}",indent=8)
            for step in coach["steps"]:r.line("- "+step)
            r.heading("Recommended practice")
            for q in coach["practice"]:r.line(q["title"]+" | "+q["difficulty"]+" | "+q["reason"])
            r.line(coach["limitation"])
        r.heading("Measured efficiency")
        if t:
            r.line(f"Median solve: {t['median_us']:.3f} us | maximum: {t['max_us']:.3f} us | completed: {t['count']} cases")
            r.line("Timing excludes compilation, input parsing, process startup and output. Small cases are noisy; wrong answers do not establish correct efficiency.")
        else:r.line("Runtime was not recorded for this attempt. Submit again using the current grader.")
        structure=a.get("structure")
        if structure:r.line(f"Submitted body: {structure['lines']} nonblank lines, {structure['loops']} loop keywords, {structure['branches']} if keywords, {structure['returns']} return keywords. These counts do not prove complexity.")
        r.heading("Case-by-case evidence")
        for c in a.get("cases",[]):
            duration="" if c.get("runtime_ns") is None else f" | {c['runtime_ns']/1000:.3f} us"
            r.line(f"Case {c['case']}: {c['status']}{duration}")
            if "data" in c:
                r.line("Public input: "+str(c["data"])+" | k: "+str(c["k"]),indent=10)
                r.line("Expected: "+str(c["expected"])+" | actual: "+str(c["output"]),indent=10)
        r.heading("Seven evidence dimensions")
        r.line("Conceptual understanding: "+score(latest["score"])+" executed-test accuracy, not mastery.")
        r.line("Retention: "+("Delayed task passed" if d["phase"]=="delayed" and d["accepted_attempts"] else "Requires a genuine delayed new task."))
        r.line("Application: "+("Independent transfer pass" if d["phase"]=="transfer" and d["independent_pass"] else "Requires an unfamiliar transfer task."))
        r.line("Efficiency: "+(f"median {t['median_us']:.3f} us; target {d['reference_complexity']}" if t else "Not yet timed."))
        r.line("Error handling: "+("Recovered after failure" if d["recovered"] else "No failure-to-pass recovery recorded."))
        r.line("Progression: "+(str(d["progression"])+" percentage points, first vs latest scored attempt" if d["progression"] is not None else "Needs at least two scored attempts."))
        r.line("Independence: "+("Pass with no prior platform hint" if d["independent_pass"] else "No independent pass recorded."))
        r.heading("Recent question history")
        for h in d["history"]:r.line(datetime.datetime.fromtimestamp(h["created"]).strftime("%d %b %H:%M")+" | "+attempt_line(h))
    r.heading("Interpretation")
    r.line("This is an educational record. Test results and platform evidence do not diagnose ability, motivation, or intelligence. Hidden inputs are not printed. Only a consented saved function body can appear in this individual report.")
    return r.pdf()

def overall_pdf(p):
    r=Report("Overall learning profile","Consented submissions only | Individual local learner")
    r.heading("Overview")
    r.line(f"Submissions: {p['attempts']} | Direct problems solved: {p['solved']}/40 | Independent passes: {p.get('independent',0)}",True)
    if not p["consent"]:r.line("Learning analytics is disabled; no personalized history is shown.")
    if p["attempts"]==0:r.line("No recorded evidence yet. Solve and submit problems with learning analytics enabled.")
    r.heading("Seven evidence indicators")
    for i in p["indicators"]:
        unit=" pp" if i["label"]=="Learning progression" else "%"
        val=i.get("display") or ("Insufficient evidence" if i["value"] is None else str(i["value"])+unit)
        r.line(i["label"]+": "+val,True)
        r.line(f"Evidence {i['count']}/{i['minimum']} minimum; {i['note']}",indent=8)
    r.heading("Topic-wise performance")
    for t in p["topics"]:
        r.line(f"{t['topic']}: {t['solved']}/{t['total']} solved | {t['attempted']} attempted | {t['independent']} independent | {t['attempts']} submissions",True)
    r.heading("Question-by-question record")
    for d in p["questions"]:
        if d["attempts"]:
            r.line(f"{d['title']} ({d['topic']}): {d['attempts']} tries | best {score(d['best_score'])}",True)
            if d["latest"]:
                r.line(attempt_line(d["latest"]),indent=8)
                r.line(d["latest"]["analysis"]["diagnosis"],indent=8)
                c=d["latest"]["analysis"].get("coach")
                if c:r.line("Coach: "+c["status"]+" | next focus: "+c["findings"][0]["concept"],indent=8)
    if not any(d["attempts"] for d in p["questions"]):r.line("No attempted problems are available.")
    if p.get("coaching"):
        c=p["coaching"];r.heading("Personal learning plan")
        r.line(f"Target-aligned latest coaching results: {c['target_aligned']}/{c['reviewed']} | challenge solves: {c['challenge_solved']}/10")
        for g in c["gaps"]:r.line(f"{g['concept']}: observed in {g['questions']} unresolved question(s).")
        if c["next"]:r.line("Recommended next: "+c["next"]["title"]+" - "+c["next"]["reason"])
    r.heading("Recommended next step")
    if p.get("recommendation"):
        r.line(p["recommendation"]["title"],True)
        r.line(p["recommendation"]["diagnostic"])
        r.line("Delayed reassessment due: "+p["recommendation"]["delayed_due"])
    else:r.line("Continue direct practice. A recurring same-index pattern requires evidence from two distinct problems.")
    r.heading("Interpretation")
    r.line("Efficiency times are shown within each question; do not compare unrelated tasks or infer Big-O from tiny inputs. Percentages reflect evidence only, not validated psychological measures. This is a local prototype, not a real student learning outcome study.")
    return r.pdf()
