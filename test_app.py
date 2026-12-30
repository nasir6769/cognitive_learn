import os,tempfile,unittest,uuid
temp=tempfile.TemporaryDirectory()
os.environ["COGNITIVE_DB"]="sqlite:///"+temp.name+"/test.sqlite3"
from fastapi.testclient import TestClient
from bank import TASKS,BANK
from judge import judge,validate,check
from main import app,validate_model_reply
client=TestClient(app)
assert client.post("/api/auth/register",json={"name":"Test Student","email":"student@example.test","password":"test-password-123"}).status_code==201
def submit(task,body,id=None,sample=False):
    return client.post("/api/submit",json={"task":task,"code":body,"request_id":id or str(uuid.uuid4()),"sample":sample}).json()
class TestDemo(unittest.TestCase):
    def test_01_bank(self):
        self.assertEqual(len(TASKS),54)
        for topic in ["Arrays","Strings","Linked Lists","Stacks","Trees"]:
            self.assertEqual(len([t for t in TASKS if t.topic==topic and t.phase=="direct"]),8)
    def test_02_references(self):
        for t in TASKS:
            with self.subTest(t=t.id):
                r=judge(t,t.reference)
                self.assertEqual(r["verdict"],"Accepted",r)
    def test_03_unsupported(self):
        for code in ["#include <fstream>","system(0);","return 0; // hello","} int main(){ return 0; {"]:
            with self.assertRaises(ValueError):validate(code)
    def test_04_profile(self):
        client.post("/api/consent",json={"enabled":True})
        a="for(int i=0;i<a.size();i++)for(int j=i;j<a.size();j++)if(a[i]+a[j]==k)return {i,j};return {-1,-1};"
        b=a.replace("a[i]+a[j]","a[j]-a[i]")
        self.assertEqual(submit("two-sum",a,sample=True)["total"],1)
        self.assertEqual(client.get("/api/profile").json()["attempts"],0)
        id=str(uuid.uuid4());r=submit("two-sum",a,id);self.assertEqual(r["tag"],"same_index")
        self.assertEqual(submit("two-sum",a,id),r)
        self.assertEqual(client.get("/api/profile").json()["attempts"],1)
        submit("two-sum",a)
        self.assertIsNone(client.get("/api/profile").json()["recommendation"])
        self.assertEqual(submit("pair-difference",b)["tag"],"same_index")
        p=client.get("/api/profile").json();self.assertEqual(len(p["patterns"]),2);self.assertEqual(p["recommendation"]["task"],"pair-budget")
        self.assertEqual(len(p["indicators"]),7)
        self.assertEqual(submit("pair-budget",BANK["pair-budget"].reference)["verdict"],"Accepted")
        self.assertEqual(client.get("/api/profile").json()["recommendation"]["task"],"pair-discount")
        self.assertEqual(client.post("/api/submit",json={"task":"pair-delayed","code":BANK["pair-delayed"].reference}).status_code,403)
        client.post("/api/consent",json={"enabled":False})
        self.assertEqual(client.get("/api/question-analysis/two-sum").json()["attempts"],0)
        self.assertEqual(client.get("/api/profile").json()["attempts"],0)
    def test_05_model_validation(self):
        self.assertIsNotNone(validate_model_reply('{"tip_id":0}'))
        for raw in ('{"tip_id":5}','{"tip_id":0,"grade":"Accepted"}','{"tip_id":true}','nonsense'):
            self.assertIsNone(validate_model_reply(raw))
if __name__=="__main__":unittest.main(verbosity=2)
