import os,tempfile,unittest,uuid
tmp=tempfile.TemporaryDirectory()
os.environ["COGNITIVE_DB"]="sqlite:///"+tmp.name+"/coach.sqlite3"
from fastapi.testclient import TestClient
from main import app
from bank import BANK,TASKS
from coach import review_solution,level,select_ai,loop_depth
client=TestClient(app)
assert client.post("/api/auth/register",json={"name":"Test Student","email":"student@example.test","password":"test-password-123"}).status_code==201
BUG="for(int i=0;i<a.size();i++)for(int j=i;j<a.size();j++)if(a[i]+a[j]==k)return {i,j};return {-1,-1};"
BRUTE=BUG.replace("j=i;","j=i+1;")
def submit(t,body,sample=False):
    id=str(uuid.uuid4())
    response=client.post("/api/submit",json={"task":t,"code":body,"sample":sample,"request_id":id})
    assert response.status_code==200,response.text
    return response.json(),id
class CoachTests(unittest.TestCase):
    def test_review_structure_and_ladder(self):
        self.assertEqual(loop_depth(BRUTE),2)
        self.assertEqual(loop_depth(BANK["two-sum"].reference),1)
        for t in TASKS:
            simulated={"verdict":"Accepted","passed":3,"total":3,"cases":[]}
            if t.kind=="pair":simulated["benchmark"]=[{"size":128,"status":"Accepted","runtime_ns":1000}]
            c=review_solution(t,t.reference,simulated)
            self.assertTrue(c["advance"],(t.id,c))
            if level(t)<4 and t.phase=="direct":self.assertGreater(c["practice"][0]["level"],level(t),t.id)
    def test_actual_two_sum_coaching(self):
        client.post("/api/consent",json={"enabled":True})
        r,_=submit("two-sum",BUG)
        self.assertEqual(r["tag"],"same_index");self.assertEqual(r["coach"]["status"],"Fix and practice")
        r,_=submit("two-sum",BRUTE)
        self.assertEqual(r["verdict"],"Accepted");self.assertFalse(r["coach"]["advance"])
        self.assertTrue(any("nested" in f["title"].lower() for f in r["coach"]["findings"]))
        self.assertEqual(len(r["benchmark"]),3)
        optimal=BANK["two-sum"].reference
        r,id=submit("two-sum",optimal)
        self.assertEqual(r["verdict"],"Accepted");self.assertTrue(r["coach"]["advance"])
        self.assertGreater(r["coach"]["practice"][0]["level"],level(BANK["two-sum"]))
        self.assertEqual(r["coach"]["practice"][0]["id"],"array-subarray-sum")
        bad=client.post("/api/coach/ai",json={"task":"two-sum","request_id":id,"code":"return {-1,-1};"})
        self.assertEqual(bad.status_code,409)
        self.assertTrue(client.get("/api/report/question/two-sum").content.startswith(b"%PDF"))
        self.assertTrue(client.get("/api/report/profile").content.startswith(b"%PDF"))
    def test_ai_validation(self):
        f=[{"title":"One"},{"title":"Two"}]
        self.assertEqual(select_ai('{"focus_id":1}',f),1)
        for raw in ('{"focus_id":99}','{"focus_id":true}','{"focus_id":0,"verdict":"Accepted"}','not JSON'):self.assertIsNone(select_ai(raw,f))
if __name__=="__main__":unittest.main(verbosity=2)
