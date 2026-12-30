"""Two distinct students: ownership, sessions, private PDFs, consent and legacy isolation."""
import os,tempfile,unittest,uuid
tmp=tempfile.TemporaryDirectory()
os.environ["COGNITIVE_DB"]=os.getenv("COGNITIVE_TEST_DB","sqlite:///"+tmp.name+"/accounts.sqlite3")
from fastapi.testclient import TestClient
from main import app,rows,write
from bank import BANK
from accounts import COOKIE
class AccountTests(unittest.TestCase):
    def test_isolation(self):
        a,b,anonymous=(TestClient(app) for _ in range(3))
        email_a=f"a-{uuid.uuid4().hex}@example.test"
        email_b=f"b-{uuid.uuid4().hex}@example.test"
        def register(c,email,name):
            r=c.post("/api/auth/register",json={"name":name,"email":email,"password":"test-password-123","save_progress":True})
            self.assertEqual(r.status_code,201,r.text)
            self.assertIn("HttpOnly",r.headers["set-cookie"])
            self.assertIn("SameSite=strict",r.headers["set-cookie"])
            self.assertNotIn("password",r.json());return r.json()
        for path in ["tasks","status","profile","question-analysis/two-sum","report/profile","report/question/two-sum"]:
            self.assertEqual(anonymous.get("/api/"+path).status_code,401)
        self.assertEqual(anonymous.post("/api/submit",json={"task":"two-sum","code":"return {-1,-1};"}).status_code,401)
        self.assertEqual(anonymous.post("/api/auth/register",json={"name":"C","email":"c@example.test","password":"short"}).status_code,400)
        aa=register(a,email_a,"Student A");bb=register(b,email_b,"Student B")
        self.assertNotEqual(aa["id"],bb["id"])
        self.assertEqual(anonymous.post("/api/auth/register",json={"name":"Duplicate","email":email_a.upper(),"password":"test-password-123"}).status_code,409)
        self.assertEqual(anonymous.post("/api/auth/login",json={"email":email_a,"password":"wrong"}).status_code,401)
        self.assertEqual(a.get("/api/auth/me").json()["id"],aa["id"])
        self.assertEqual(b.get("/api/auth/me").json()["id"],bb["id"])
        self.assertEqual(b.get("/api/profile",headers={"X-Student-ID":aa["id"]}).status_code,401)
        self.assertEqual(a.post("/api/consent",json={"enabled":False},headers={"Origin":"https://other.example"}).status_code,403)
        # Only A has submitted. B cannot retrieve A's attempt, even knowing its ID.
        id=uuid.uuid4().hex;body=BANK["two-sum"].reference
        data={"task":"two-sum","code":body,"request_id":id}
        result=a.post("/api/submit",json=data)
        self.assertEqual(result.json()["verdict"],"Accepted",result.text)
        self.assertEqual(a.get("/api/profile").json()["attempts"],1)
        self.assertEqual(b.get("/api/profile").json()["attempts"],0)
        self.assertEqual(b.get("/api/question-analysis/two-sum").json()["history"],[])
        self.assertEqual(b.get("/api/report/question/two-sum",params={"attempt_id":id}).status_code,404)
        self.assertEqual(b.post("/api/coach/ai",json=data).status_code,404)
        self.assertEqual(b.post("/api/question-history/recover",json={"drafts":[{"task":"two-sum","code":body}]}).json()["matched"],[])
        self.assertEqual(a.get("/api/question-analysis/two-sum").json()["latest"]["source_code"],body)
        self.assertTrue(a.get("/api/report/question/two-sum",params={"attempt_id":id}).content.startswith(b"%PDF"))
        # Same request ID is independent for each account.
        self.assertEqual(b.post("/api/submit",json=data|{"code":"return {-1,-1};"}).status_code,200)
        self.assertEqual(b.get("/api/question-analysis/two-sum").json()["latest"]["source_code"],"return {-1,-1};")
        self.assertEqual(a.get("/api/question-analysis/two-sum").json()["latest"]["source_code"],body)
        b.post("/api/consent",json={"enabled":False})
        self.assertEqual(b.get("/api/profile").json()["attempts"],0)
        self.assertEqual(a.get("/api/profile").json()["attempts"],1)
        a_token=a.cookies.get(COOKIE)
        self.assertEqual(a.post("/api/auth/logout",json={}).status_code,200)
        self.assertEqual(a.get("/api/profile").status_code,401)
        self.assertEqual(anonymous.get("/api/profile",cookies={COOKIE:a_token}).status_code,401)
        self.assertEqual(a.post("/api/auth/login",json={"email":email_a,"password":"test-password-123"}).status_code,200)
        self.assertEqual(a.get("/api/profile").json()["attempts"],1)
        passwords=rows("SELECT password_hash FROM students WHERE id IN (:a,:b)",{"a":aa["id"],"b":bb["id"]})
        self.assertEqual(len(set(r["password_hash"] for r in passwords)),2)
        self.assertTrue(all("test-password-123" not in r["password_hash"] for r in passwords))
if __name__=="__main__":unittest.main(verbosity=2)
