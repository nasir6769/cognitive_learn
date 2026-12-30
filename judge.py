"""Local educational C++17 judge. Only the solve() body, not arbitrary programs.
Fixed harness, restricted tokens, macOS sandbox, per-process time/output limits.
Do not publish this demo or use it as a multi-user judge."""
import os, re, json, subprocess, tempfile, resource, sys
from pathlib import Path
from bank import BANK
# Deliberately limited educational C++ vocabulary. No preprocessor, I/O, OS APIs,
# arbitrary headers, casts, inline assembly, quoted strings or pointer arithmetic APIs.
WORDS=set("""int long bool char unsigned auto size_t const void true false nullptr NULL
for while if else return break continue do vector stack string pair
a k s st head root node slow fast next left right val i j n m x y z c p q r t
sum count best ans result tmp temp curr current prev first second
size empty push pop top back front push_back pop_back begin end at
min max abs sort reverse swap std ListNode TreeNode
unordered_map unordered_set map set queue find insert erase emplace clear reserve
mp it seen freq idx target depth len length start endIndex lo hi mid l r res answer key value prefix""".split())
TOKEN=re.compile(r"'[A-Za-z0-9(){}\[\] ]'|[A-Za-z_]\w*|\d+|->|::|==|!=|<=|>=|\+\+|--|\+=|-=|\*=|/=|&&|\|\||[+*/%<>=!&|?:;,.(){}\[\]\-]")
def validate(body):
    if not body.strip() or len(body)>4000: raise ValueError("Enter a solve body of 1–4000 characters.")
    if "//" in body or "/*" in body or "*/" in body: raise ValueError("Comments are not supported in this small editor.")
    pos=0
    while pos<len(body):
        if body[pos].isspace(): pos+=1; continue
        mt=TOKEN.match(body,pos)
        if not mt: raise ValueError("Unsupported token near "+body[pos:pos+20])
        token=mt.group()
        if token[0].isalpha() or token[0]=="_":
            if token not in WORDS: raise ValueError("Unsupported name: "+token+". Use the provided C++ vocabulary.")
        pos=mt.end()
    if body.count("{")!=body.count("}"): raise ValueError("Unbalanced braces.")
    depth=0
    for char in re.sub(r"'[^']'","",body):
        if char=="{": depth+=1
        if char=="}": depth-=1
        if depth<0: raise ValueError("Do not close the solve function.")
    if depth: raise ValueError("Unbalanced braces.")

def signature(task):
    return {"pair":"vector<int> solve(vector<int> a, int k)","array":"long long solve(vector<int> a, int k)","string":"long long solve(string s, int k)","list":"long long solve(ListNode* head, int k)","tree":"long long solve(TreeNode* root, int k)"}[task.kind]

def source(task,body):
    setup="int k,n; cin>>k>>n; vector<int>a(n); for(auto &x:a)cin>>x;"
    call="solve(a,k)"
    if task.kind=="string":
        setup="int k; string s; cin>>k; cin.ignore(); getline(cin,s);"
        call="solve(s,k)"
    if task.kind=="list":
        setup+="vector<ListNode> nodes(n); for(int i=0;i<n;i++){nodes[i].val=a[i];nodes[i].next=i+1<n?&nodes[i+1]:nullptr;}"
        call="solve(n?&nodes[0]:nullptr,k)"
    if task.kind=="tree":
        setup+="vector<TreeNode> nodes(n);for(int i=0;i<n;i++){nodes[i].val=a[i];nodes[i].left=2*i+1<n?&nodes[2*i+1]:nullptr;nodes[i].right=2*i+2<n?&nodes[2*i+2]:nullptr;}"
        call="solve(n?&nodes[0]:nullptr,k)"
    # Time ONLY the solve call (including value-argument copying), not compilation,
    # input parsing, sandbox startup, or printing output. The fixed harness emits a marker.
    timing=f"auto cl_start=chrono::steady_clock::now(); auto v={call}; auto cl_end=chrono::steady_clock::now(); cerr<<\"CL_RUNTIME_NS=\"<<chrono::duration_cast<chrono::nanoseconds>(cl_end-cl_start).count()<<endl;"
    output=timing+("cout<<v;" if task.kind!="pair" else "if(v.size()!=2)cout<<\"INVALID\"; else cout<<v[0]<<\" \"<<v[1];")
    return "#include <iostream>\n#include <vector>\n#include <string>\n#include <stack>\n#include <algorithm>\n#include <chrono>\n#include <unordered_map>\n#include <unordered_set>\n#include <map>\n#include <set>\n#include <queue>\nusing namespace std;\nstruct ListNode{int val;ListNode*next;};struct TreeNode{int val;TreeNode*left;TreeNode*right;};\n"+signature(task)+"{\n"+body+"\n}\nint main(){"+setup+output+"}\n"

def limits():
    resource.setrlimit(resource.RLIMIT_CPU,(3,3))
    resource.setrlimit(resource.RLIMIT_FSIZE,(1024*1024,1024*1024))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_NOFILE,(32,32))

def relation(task,x,y,k):
    return y-x==k if "difference" in task.id or task.id in ("pair-discount","pair-delayed-2") else x+y==k

def expected(task,data,k,answer):
    if task.kind!="pair": return str(answer)
    pairs=[(i,j) for i in range(len(data)) for j in range(i+1,len(data)) if relation(task,data[i],data[j],k)]
    return " or ".join(f"{i} {j}" for i,j in pairs) if pairs else "NONE"

def check(task,data,k,answer,out):
    if task.kind!="pair": return out.strip()==str(answer),None
    try:
        i,j=map(int,out.split())
    except (ValueError,TypeError): return False,None
    if i==j and 0<=i<len(data) and relation(task,data[i],data[j],k):
        return False,"same_index"
    if (i,j)==(-1,-1):
        seen=set()
        diff=task.id in ("pair-difference","pair-discount","pair-delayed-2")
        for x in data:
            if (x-k if diff else k-x) in seen:return False,None
            seen.add(x)
        return True,None
    return 0<=i<j<len(data) and relation(task,data[i],data[j],k),None

def judge(task,body,only_sample=False):
    try: validate(body)
    except ValueError as e:return {"verdict":"Invalid code","message":str(e),"passed":0,"total":0,"tag":None,"cases":[]}
    if sys.platform!="darwin" or not Path("/usr/bin/sandbox-exec").exists():
        return {"verdict":"Judge unavailable","message":"Mac sandbox required. No unsandboxed fallback.","passed":0,"total":0,"tag":None,"cases":[]}
    with tempfile.TemporaryDirectory(prefix="coglearn-") as d:
        path=Path(d)
        (path/"solution.cpp").write_text(source(task,body))
        try:
            cp=subprocess.run(["/usr/bin/clang++","-std=c++17","-O0",str(path/"solution.cpp"),"-o",str(path/"solution")],capture_output=True,text=True,timeout=12,env={"PATH":"/usr/bin:/bin","HOME":d,"TMPDIR":d})
            if cp.returncode:return {"verdict":"Compile error","message":cp.stderr[:600],"passed":0,"total":0,"tag":None,"cases":[]}
        except (OSError,subprocess.TimeoutExpired) as e:
            return {"verdict":"Judge unavailable","message":"Compiler unavailable or timed out.","passed":0,"total":0,"tag":None,"cases":[]}
        # Fixed harness does not expose operating-system APIs; sandbox also blocks network,
        # home and volume reads, writes and child creation. Fail closed if sandbox fails.
        policy='(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)(deny file-read* (subpath "/Users") (subpath "/Volumes"))'
        results=[]; tags=[]; passed=0; cases=task.cases[:1] if only_sample else task.cases
        for index,(data,k,answer) in enumerate(cases):
            runtime_ns=None
            stdin=(str(k)+"\n"+data+"\n") if task.kind=="string" else f"{k} {len(data)} "+ " ".join(map(str,data))+"\n"
            try:
                proc=subprocess.run(["/usr/bin/sandbox-exec","-p",policy,str(path/"solution")],input=stdin,text=True,capture_output=True,timeout=2,preexec_fn=limits,env={"PATH":"/usr/bin:/bin","HOME":d,"TMPDIR":d})
                output=proc.stdout.strip()[:150]
                if proc.returncode==0:
                    measured=re.fullmatch(r"CL_RUNTIME_NS=(\d+)\s*",proc.stderr)
                    if measured: runtime_ns=int(measured.group(1))
                ok,tag=check(task,data,k,answer,output) if proc.returncode==0 else (False,None)
                status="Accepted" if ok else ("Wrong answer" if proc.returncode==0 else "Runtime error")
            except subprocess.TimeoutExpired:ok,tag,output,status=False,None,"","Time limit"
            except OSError:ok,tag,output,status=False,None,"","Judge unavailable"
            if tag:tags.append(tag)
            passed+=ok
            result={"case":index+1,"status":status,"runtime_ns":runtime_ns,"input_size":len(data)}
            if index==0:result.update(data=data,k=k,expected=expected(task,data,k,answer),output=output)
            results.append(result)
        benchmark=[]
        if task.kind=="pair" and not only_sample and passed==len(cases):
            for n in (128,1024,4096):
                data=[2*i for i in range(n)]
                k=1 # all values even; odd sum/difference is impossible
                stdin=f"{k} {n} "+" ".join(map(str,data))+"\n"
                try:
                    proc=subprocess.run(["/usr/bin/sandbox-exec","-p",policy,str(path/"solution")],input=stdin,text=True,capture_output=True,timeout=2,preexec_fn=limits,env={"PATH":"/usr/bin:/bin","HOME":d,"TMPDIR":d})
                    ok,_=check(task,data,k,None,proc.stdout.strip()) if proc.returncode==0 else (False,None)
                    measured=re.fullmatch(r"CL_RUNTIME_NS=(\d+)\s*",proc.stderr) if proc.returncode==0 else None
                    benchmark.append({"size":n,"status":"Accepted" if ok else "Wrong output or runtime error","runtime_ns":int(measured.group(1)) if measured else None})
                except subprocess.TimeoutExpired:benchmark.append({"size":n,"status":"Time limit","runtime_ns":None})
                except OSError:benchmark.append({"size":n,"status":"Unavailable","runtime_ns":None})
        verdict="Accepted" if passed==len(cases) else next((r["status"] for r in results if r["status"]!="Accepted"),"Wrong answer")
        return {"verdict":verdict,"message":"All cases passed." if passed==len(cases) else "Inspect the sample, then revise your code.","passed":passed,"total":len(cases),"tag":"same_index" if tags else None,"cases":results,"benchmark":benchmark}
