import os, tempfile, unittest, uuid
tmp=tempfile.TemporaryDirectory()
os.environ["COGNITIVE_DB"]="sqlite:///"+tmp.name+"/qa.sqlite3"
from fastapi.testclient import TestClient
from main import app
from bank import BANK,TASKS
from question_analysis import GUIDE
client=TestClient(app)
assert client.post("/api/auth/register",json={"name":"Test Student","email":"student@example.test","password":"test-password-123"}).status_code==201
def submit(t,body,sample=False):
    r=client.post("/api/submit",json={"task":t,"code":body,"sample":sample,"request_id":str(uuid.uuid4())})
    assert r.status_code==200,r.text
    return r.json()
class QuestionTests(unittest.TestCase):
    def test_guide_coverage(self):
        self.assertEqual(set(GUIDE),set(BANK))
        self.assertEqual(len(client.get("/api/question-analysis").json()["questions"]),54)
    def test_single_question(self):
        client.post("/api/consent",json={"enabled":True})
        wrong="for(int i=0;i<a.size();i++)for(int j=i;j<a.size();j++)if(a[i]+a[j]==k)return {i,j};return {-1,-1};"
        r=submit("two-sum",wrong)
        self.assertEqual(r["analysis"]["confidence"],"Verified same-index error")
        self.assertGreater(r["analysis"]["pass_percent"],0)
        self.assertIsNone(client.get("/api/profile").json()["recommendation"])
        detail=client.get("/api/question-analysis/two-sum").json()
        self.assertEqual(detail["attempts"],1)
        self.assertEqual(detail["latest"]["analysis"]["concept"],"Distinct indices and pair sums")
        self.assertEqual(client.get("/api/question-analysis/array-sum").json()["attempts"],0)
        r=submit("two-sum",BANK["two-sum"].reference)
        detail=client.get("/api/question-analysis/two-sum").json()
        self.assertEqual(detail["attempts"],2)
        self.assertEqual(detail["latest"]["score"],100)
        self.assertTrue(detail["recovered"])
        self.assertGreater(detail["progression"],0)
        self.assertFalse(detail["independent_pass"]) # corrective feedback assisted retry
        r=submit("array-sum","return 0;",True)
        self.assertEqual(r["analysis"]["concept"],"Accumulator")
        self.assertEqual(client.get("/api/question-analysis/array-sum").json()["attempts"],0)
        r=submit("list-length",BANK["list-length"].reference)
        self.assertEqual(r["analysis"]["pass_percent"],100)
        self.assertTrue(client.get("/api/question-analysis/list-length").json()["independent_pass"])
        client.post("/api/consent",json={"enabled":False})
        self.assertEqual(client.get("/api/question-analysis/two-sum").json()["attempts"],0)
        self.assertEqual(submit("array-sum","return 0;")["analysis"]["concept"],"Accumulator")
        self.assertEqual(client.get("/api/question-analysis/array-sum").json()["attempts"],0)
if __name__=="__main__":unittest.main(verbosity=2)
