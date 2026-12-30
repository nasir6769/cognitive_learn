"""One FastAPI service: tasks, judge requests, consent, evidence, recommendations."""
import json, os, time, uuid, threading, urllib.request
from pathlib import Path
from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from bank import TASKS, BANK
from judge import judge, signature, expected
from question_analysis import guide, outcome_analysis, summarize
from report import question_pdf, overall_pdf
from coach import review_solution, level, level_name, digest, ai_focus
import re
ROOT=Path(__file__).resolve().parent
DB_URL=os.getenv("COGNITIVE_DB","sqlite:///"+str(ROOT/"learning.sqlite3"))
engine=create_engine(DB_URL,connect_args={"check_same_thread":False} if DB_URL.startswith("sqlite") else {})
# Existing anonymous tables, if present, remain unchanged and inaccessible to new accounts.
from accounts import install_accounts, student_id
app=FastAPI(title="CognitiveLearn Simple",description="Local student accounts, DSA practice and adaptive coaching.")
install_accounts(app,engine)
gate=threading.Lock()
def rows(sql,params=None):
    with engine.begin() as db:return [dict(r) for r in db.execute(text(sql),params or {}).mappings()]
def write(sql,params=None):
    with engine.begin() as db:db.execute(text(sql),params or {})
def owned(params=None):return dict(params or {},student=student_id())
def owned_rows(sql,params=None):return rows(sql,owned(params))
def owned_write(sql,params=None):return write(sql,owned(params))
def consent():return bool(owned_rows("SELECT consent FROM students WHERE id=:student")[0]["consent"])
def require_task(task):
    if task not in BANK:raise HTTPException(404,"Unknown problem")
    return BANK[task]
def feedback_rows():
    return owned_rows("SELECT * FROM student_attempts WHERE student_id=:student AND consent=1 ORDER BY created")
def direct(t):return BANK[t].phase=="direct"
class Consent(BaseModel):enabled:bool
class Request(BaseModel):
    task:str
    code:str=Field(min_length=1,max_length=4000)
    request_id:str=Field(default_factory=lambda:str(uuid.uuid4()),max_length=64)
    sample:bool=False
@app.get("/api/status")
def status():return {"database":"PostgreSQL" if DB_URL.startswith("postgresql") else "SQLite","consent":consent(),"bank":40,"prototype":True,"model":os.getenv("COGNITIVE_MODEL","qwen2.5:1.5b")}
@app.post("/api/consent")
def change_consent(req:Consent):
    # Serialize with submissions so code cannot be stored after consent is revoked.
    with gate, engine.begin() as db:
        db.execute(text("UPDATE students SET consent=:v WHERE id=:student"),owned({"v":int(req.enabled)}))
        if not req.enabled:
            db.execute(text("UPDATE student_attempts SET consent=0 WHERE student_id=:student"),owned())
            db.execute(text("DELETE FROM student_hints WHERE student_id=:student"),owned())
            db.execute(text("DELETE FROM student_sources WHERE student_id=:student"),owned())
    return {"consent":consent()}
@app.get("/api/tasks")
def tasks():
    return [{"id":t.id,"topic":t.topic,"title":t.title,"phase":t.phase,"level":level(t),"difficulty":level_name(t)} for t in TASKS]
@app.get("/api/task/{task_id}")
def task(task_id:str):
    t=require_task(task_id);data,k,answer=t.cases[0]
    return {"id":t.id,"title":t.title,"topic":t.topic,"description":t.description,"phase":t.phase,"difficulty":level_name(t),"level":level(t),
            "signature":signature(t),"starter":t.starter,"example":{"data":data,"k":k,"expected":expected(t,data,k,answer)},
            "tests":len(t.cases),"target":t.target}
@app.get("/api/hint/{task_id}")
def hint(task_id:str):
    t=require_task(task_id)
    with gate:
        if consent():owned_write("INSERT INTO student_hints(student_id,task) VALUES (:student,:t) ON CONFLICT(student_id,task) DO NOTHING",{"t":t.id})
    return {"hint":guide(t)[1]}
@app.get("/api/solution/{task_id}")
def solution(task_id:str):
    t=require_task(task_id)
    if t.phase!="direct":raise HTTPException(403,"Reassessment solutions are not shown.")
    hint(task_id)
    return {"body":t.reference}
@app.post("/api/submit")
def submit(req:Request):
    t=require_task(req.task)
    if t.phase=="delayed" and not req.sample:
        ev=feedback_rows()
        origins={}
        for r in ev:
            if r["tag"]=="same_index" and direct(r["task"]): origins.setdefault(r["task"],r["created"])
        if len(origins)<2 or time.time()<sorted(origins.values())[1]+7*86400:
            raise HTTPException(403,"Delayed practice unlocks seven days after the two-task signal.")
    with gate:
        if not req.sample:
            old=owned_rows("SELECT result,task FROM student_attempts WHERE student_id=:student AND id=:id",{"id":req.request_id})
            if old:
                if old[0]["task"]!=req.task:raise HTTPException(409,"Request ID already used.")
                saved=json.loads(old[0]["result"]);saved["analysis"]=outcome_analysis(t,saved);return saved
        outcome=judge(t,req.code,req.sample)
        outcome["structure"]={"lines":len([line for line in req.code.splitlines() if line.strip()]),"loops":len(re.findall(r"\b(?:for|while|do)\b",req.code)),"branches":len(re.findall(r"\bif\b",req.code)),"returns":len(re.findall(r"\breturn\b",req.code))}
        solved={r["task"] for r in feedback_rows() if r["verdict"]=="Accepted"} if consent() else set()
        outcome["coach"]=review_solution(t,req.code,outcome,req.sample,solved)
        outcome["analysis"]=outcome_analysis(t,outcome)
        if not req.sample and outcome["verdict"] not in ("Invalid code","Judge unavailable"):
            enabled=consent()
            used=bool(owned_rows("SELECT task FROM student_hints WHERE student_id=:student AND task=:t",{"t":t.id})) if enabled else False
            # Only a consented submitted body is stored, never an unsaved editor draft or hidden inputs.
            with engine.begin() as db:
                db.execute(text("""INSERT INTO student_attempts(student_id,id,task,verdict,tag,hint,created,consent,result)
                      VALUES(:student,:id,:task,:v,:tag,:hint,:now,:consent,:result)"""),
                      dict(student=student_id(),id=req.request_id,task=t.id,v=outcome["verdict"],tag=outcome["tag"] if enabled else None,
                           hint=int(used),now=time.time(),consent=int(enabled),result=json.dumps(outcome)))
                if enabled:
                    db.execute(text("INSERT INTO student_sources(student_id,attempt_id,source_code) VALUES(:student,:id,:code)"),
                               owned({"id":req.request_id,"code":req.code}))
        # Corrective feedback is assistance for subsequent submissions, not the current one.
        if consent() and (outcome["verdict"] not in ("Accepted","Judge unavailable","Invalid code","Compile error") or (outcome["verdict"]=="Accepted" and not req.sample and not outcome["coach"]["advance"])):
            owned_write("INSERT INTO student_hints(student_id,task) VALUES (:student,:t) ON CONFLICT(student_id,task) DO NOTHING",{"t":t.id})
        return outcome

class CoachAIRequest(BaseModel):
    task:str
    request_id:str=Field(max_length=64)
    code:str=Field(min_length=1,max_length=4000)
@app.post("/api/coach/ai")
def coach_ai(req:CoachAIRequest):
    t=require_task(req.task)
    old=owned_rows("SELECT result,task,consent FROM student_attempts WHERE student_id=:student AND id=:id",{"id":req.request_id})
    if not old or old[0]["task"]!=req.task:raise HTTPException(404,"No completed submission for AI review.")
    r=json.loads(old[0]["result"])
    coach=r.get("coach")
    if not coach or coach.get("code_hash")!=digest(req.code):raise HTTPException(409,"Review must use the exact submitted body.")
    if coach.get("ai"):return coach["ai"]
    selected=ai_focus(t,req.code,coach)
    coach["ai"]=selected
    r["analysis"]=outcome_analysis(t,r)
    if old[0]["consent"] and consent():owned_write("UPDATE student_attempts SET result=:r WHERE student_id=:student AND id=:id AND consent=1",{"r":json.dumps(r),"id":req.request_id})
    return selected

def metric(label, numerator, denominator, minimum, note=""):
    return {"label":label,"count":denominator,"minimum":minimum,"value":round(100*numerator/denominator,1) if denominator>=minimum else None,"note":note}
def profile_data():
    if not consent():return {"consent":False,"attempts":0,"solved":0,"patterns":[],"indicators":[],"recommendation":None}
    ev=feedback_rows()
    distinct={r["task"] for r in ev if direct(r["task"])}
    solved={r["task"] for r in ev if r["verdict"]=="Accepted" and direct(r["task"])}
    independent={r["task"] for r in ev if r["verdict"]=="Accepted" and not r["hint"]}
    tagged={r["task"] for r in ev if r["tag"]=="same_index" and direct(r["task"])}
    recur=sorted(tagged) if len(tagged)>=2 else []
    transfer={r["task"] for r in ev if BANK[r["task"]].phase=="transfer"}
    delayed={r["task"] for r in ev if BANK[r["task"]].phase=="delayed"}
    timed_tasks={r["task"] for r in ev if r["verdict"]=="Accepted" and any(c.get("runtime_ns") is not None for c in json.loads(r["result"]).get("cases",[]))}
    latest_coach={}
    for r in ev:
        c=json.loads(r["result"]).get("coach")
        if c:latest_coach[r["task"]]=(r["verdict"],c)
    accepted_coaches=[c for verdict,c in latest_coach.values() if verdict=="Accepted"]
    target_aligned=sum(bool(c.get("advance")) for c in accepted_coaches)
    efficiency=metric("Efficiency",target_aligned,len(accepted_coaches),2,
                      f"Automatic target alignment on latest accepted coached tasks; {len(timed_tasks)} tasks timed. Pattern checks do not prove exact Big-O.")
    efficiency["display"]=(f"{target_aligned}/{len(accepted_coaches)} aligned" if accepted_coaches else f"{len(timed_tasks)} timed") if efficiency["value"] is None else f"{efficiency['value']}% aligned"

    weekly_ev=[r for r in ev if r["created"]>=time.time()-7*86400]
    weekly={r["task"] for r in weekly_ev}
    weekly_independent={r["task"] for r in weekly_ev if r["verdict"]=="Accepted" and not r["hint"]}
    first_errors={t:min(r["created"] for r in ev if r["task"]==t and r["tag"]=="same_index") for t in tagged}
    recovered={r["task"] for r in ev if r["task"] in first_errors and r["verdict"]=="Accepted" and r["created"]>first_errors[r["task"]]}
    early=sorted(distinct,key=lambda t:next(r["created"] for r in ev if r["task"]==t))
    half=len(early)//2; first=set(early[:half]); later=set(early[half:])
    change=(round(100*(len(later&independent)/len(later)-len(first&independent)/len(first)),1) if len(first)>=3 and len(later)>=3 else None)
    ind=[metric("Conceptual understanding",len(solved),len(distinct),3,"Direct tasks solved; assistance tracked separately."),
         metric("Retention",len(delayed&independent),len(delayed),2,"New tasks unlocked after seven days."),
         metric("Application",len(transfer&independent),len(transfer),2,"Independent transfer tasks solved."),
         efficiency,
         metric("Error handling",len(recovered),len(tagged),2,"Previously tagged direct tasks later solved."),
         {"label":"Learning progression","count":min(len(first),len(later)),"minimum":3,"value":change,"note":"Percentage-point change between two distinct-task groups."},
         metric("Consistency & independence",len(weekly_independent),len(weekly),3,"Tasks solved without platform hints in the past seven days.")]
    recommendation=None
    if recur:
        next_id=next((i for i in ("pair-budget","pair-discount","pair-delayed","pair-delayed-2") if i not in independent),None)
        due=sorted(first_errors.values())[1]+7*86400
        if next_id is not None: recommendation={"task":next_id,"title":BANK[next_id].title,"pattern":"Same index reused","diagnostic":"Why can [3,3] make 6 but [3,4,5] cannot? Two values may match, but the positions must differ.","hint":"Check whether your two indices are different.","delayed_due":time.strftime("%Y-%m-%d",time.localtime(due))}
    return {"consent":True,"attempts":len(ev),"solved":len(solved),"independent":len(independent),"patterns":recur,"verified_count":len(tagged),"indicators":ind,"recommendation":recommendation}
@app.get("/api/question-analysis")
def all_question_analysis():
    ev=feedback_rows() if consent() else []
    result=[]
    for t in TASKS:
        p=summarize(t,[r for r in ev if r["task"]==t.id])
        result.append({k:p[k] for k in ("id","title","topic","phase","attempts","accepted_attempts","best_score","independent_pass","recovered")}|{"difficulty":level_name(t),"level":level(t)})
    return {"consent":consent(),"questions":result}

@app.get("/api/question-analysis/{task_id}")
def one_question_analysis(task_id:str):
    t=require_task(task_id)
    eligible=consent()
    ev=owned_rows("""SELECT a.*, s.source_code FROM student_attempts a LEFT JOIN student_sources s ON a.id=s.attempt_id AND a.student_id=s.student_id
               WHERE a.student_id=:student AND a.consent=1 AND a.task=:t ORDER BY a.created,a.id""",{"t":task_id}) if eligible else []
    p=summarize(t,ev,history_limit=None)
    # Merely browsing without consent shows only general problem information.
    p["consent"]=eligible
    return p

class LegacyDraft(BaseModel):
    task:str
    code:str=Field(min_length=1,max_length=4000)
class LegacyRecovery(BaseModel):
    drafts:list[LegacyDraft]=Field(max_length=54)
@app.post("/api/question-history/recover")
def recover_legacy(req:LegacyRecovery):
    # Previous versions held local browser drafts. Recover only exact hash matches
    # to existing consented submissions, not arbitrary unsaved source.
    matched=[]
    with gate:
        if not consent():return {"matched":[]}
        for draft in req.drafts:
            if draft.task not in BANK:continue
            for row in owned_rows("SELECT id,result FROM student_attempts WHERE student_id=:student AND consent=1 AND task=:t",{"t":draft.task}):
                saved=json.loads(row["result"])
                if saved.get("coach",{}).get("code_hash")!=digest(draft.code):continue
                owned_write("INSERT INTO student_sources(student_id,attempt_id,source_code) VALUES(:student,:id,:code) ON CONFLICT(student_id,attempt_id) DO NOTHING",
                      {"id":row["id"],"code":draft.code})
                matched.append(draft.task)
    return {"matched":sorted(set(matched))}

def overview_data():
    p=profile_data()
    ev=feedback_rows() if p["consent"] else []
    qs=[summarize(t,[r for r in ev if r["task"]==t.id]) for t in TASKS]
    topics=[]
    for topic in ("Arrays","Strings","Linked Lists","Stacks","Trees"):
        ds=[d for d in qs if d["topic"]==topic and d["phase"]=="direct"]
        topics.append({"topic":topic,"total":len(ds),"attempted":sum(d["attempts"]>0 for d in ds),"solved":sum(d["accepted_attempts"]>0 for d in ds),"independent":sum(d["independent_pass"] for d in ds),"attempts":sum(d["attempts"] for d in ds)})
    active=[d for d in qs if d["latest"] and d["latest"]["analysis"].get("coach")]
    unresolved=[d for d in active if not d["latest"]["analysis"]["coach"]["advance"]]
    gaps={}
    for d in unresolved:
        c=d["latest"]["analysis"]["coach"]
        for f in c["findings"][:2]:
            concept=f["concept"]
            gaps.setdefault(concept,set()).add(d["id"])
    p["coaching"]={"target_aligned":len(active)-len(unresolved),"reviewed":len(active),
                    "gaps":[{"concept":k,"questions":len(v)} for k,v in sorted(gaps.items(),key=lambda kv:-len(kv[1]))],
                    "challenge_solved":sum(d["accepted_attempts"]>0 for d in qs if d["phase"]=="challenge"),
                    "next":None}
    pick=next(iter(sorted(unresolved,key=lambda d:d["latest"]["verdict"]=="Accepted")),None)
    if pick:
        c=pick["latest"]["analysis"]["coach"]
        p["coaching"]["next"]={"id":pick["id"],"title":pick["title"],"reason":c["findings"][0]["change"],"status":c["status"]}
    elif active:
        last=max(active,key=lambda d:d["latest"]["created"])
        c=last["latest"]["analysis"]["coach"]
        if c["practice"]:
            q=c["practice"][0];p["coaching"]["next"]={"id":q["id"],"title":q["title"],"reason":q["reason"],"status":"Next challenge"}
    p["topics"]=topics
    p["questions"]=qs
    return p

@app.get("/api/report/overview")
def report_overview():
    p=overview_data()
    p["questions"]=[{k:d[k] for k in ("id","title","topic","attempts","accepted_attempts","best_score","independent_pass","latest")} for d in p["questions"] if d["attempts"]]
    return p

@app.get("/api/report/profile")
def download_profile():
    return Response(overall_pdf(overview_data()),media_type="application/pdf",headers={"Content-Disposition":"attachment; filename=CognitiveLearn_Overall_Profile.pdf"})

@app.get("/api/report/question/{task_id}")
def download_question(task_id:str,attempt_id:str|None=None):
    d=one_question_analysis(task_id)
    if attempt_id:
        selected=next((h for h in d["history"] if h["id"]==attempt_id),None)
        if selected is None:raise HTTPException(404,"Saved submission not found.")
        d["latest"]=selected
    return Response(question_pdf(d),media_type="application/pdf",headers={"Content-Disposition":f"attachment; filename=CognitiveLearn_{task_id}_Report.pdf"})

@app.get("/api/profile")
def profile():return profile_data()
APPROVED=["Check whether your two indices are different.","Start the inner loop at i + 1 so it cannot reuse the first index."]
def validate_model_reply(raw):
    try:
        r=json.loads(raw);i=r["tip_id"]
        if type(i) is int and 0<=i<len(APPROVED) and set(r)=={"tip_id"}:return APPROVED[i]
    except (ValueError,KeyError,TypeError):pass
    return None
@app.post("/api/explain")
def explain():
    p=profile_data()
    if not p["recommendation"]:raise HTTPException(400,"Two distinct verified errors are required.")
    prompt="Choose one reviewed tip for repeated same-index errors. Return only JSON {\"tip_id\":0} or {\"tip_id\":1}. 0: "+APPROVED[0]+" 1: "+APPROVED[1]
    try:
        request=urllib.request.Request("http://127.0.0.1:11434/api/generate",data=json.dumps({"model":os.getenv("COGNITIVE_MODEL","qwen2.5:1.5b"),"prompt":prompt,"stream":False,"format":"json","options":{"temperature":0,"num_predict":40}}).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(request,timeout=30) as res:
            msg=validate_model_reply(json.load(res)["response"])
        if msg:return {"hint":msg,"source":"Ollama Qwen2.5 (approved tip)"}
    except (OSError,ValueError,KeyError):pass
    return {"hint":APPROVED[0],"source":"Reviewed fallback"}
@app.get("/health")
def health():return {"status":"ok"}
if (ROOT/"dist").exists():app.mount("/",StaticFiles(directory=ROOT/"dist",html=True),name="frontend")
