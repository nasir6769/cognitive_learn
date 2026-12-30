import os,tempfile,unittest,uuid
tmp=tempfile.TemporaryDirectory()
os.environ["COGNITIVE_DB"]="sqlite:///"+tmp.name+"/history.sqlite3"
from fastapi.testclient import TestClient
from main import app,write,rows
from bank import BANK
client=TestClient(app)
assert client.post("/api/auth/register",json={"name":"Test Student","email":"student@example.test","password":"test-password-123"}).status_code==201
def submit(body,sample=False):
    id=str(uuid.uuid4())
    r=client.post("/api/submit",json={"task":"two-sum","code":body,"sample":sample,"request_id":id})
    assert r.status_code==200,r.text
    return id,r.json()
class HistoryTests(unittest.TestCase):
    def test_history(self):
        client.post("/api/consent",json={"enabled":True})
        first="return {-1,-1};"
        last=BANK["two-sum"].reference
        a,_=submit(first)
        b,r=submit(last);self.assertEqual(r["verdict"],"Accepted")
        submit("return {0,1};",sample=True)
        d=client.get("/api/question-analysis/two-sum").json()
        self.assertEqual(d["attempts"],2)
        self.assertEqual([h["id"] for h in d["history"]],[b,a])
        self.assertEqual([h["source_code"] for h in d["history"]],[last,first])
        self.assertEqual(d["latest"]["source_code"],last)
        # No code in aggregate profile endpoint.
        self.assertIsNone(client.get("/api/report/overview").json()["questions"][0]["latest"]["source_code"])
        self.assertTrue(client.get("/api/report/question/two-sum",params={"attempt_id":a}).content.startswith(b"%PDF"))
        # Legacy recovery only attaches exactly hash-matched code.
        write("DELETE FROM student_sources WHERE attempt_id=:id",{"id":b})
        self.assertIsNone(client.get("/api/question-analysis/two-sum").json()["latest"]["source_code"])
        self.assertEqual(client.post("/api/question-history/recover",json={"drafts":[{"task":"two-sum","code":"return {2,3};"}]}).json()["matched"],[])
        self.assertEqual(client.post("/api/question-history/recover",json={"drafts":[{"task":"two-sum","code":last}]}).json()["matched"],["two-sum"])
        self.assertEqual(client.get("/api/question-analysis/two-sum").json()["latest"]["source_code"],last)
        client.post("/api/consent",json={"enabled":False})
        submit(last)
        self.assertEqual(rows("SELECT * FROM student_sources"),[])
        self.assertEqual(client.get("/api/question-analysis/two-sum").json()["attempts"],0)
        self.assertEqual(client.post("/api/question-history/recover",json={"drafts":[{"task":"two-sum","code":last}]}).json()["matched"],[])
if __name__=="__main__":unittest.main(verbosity=2)
