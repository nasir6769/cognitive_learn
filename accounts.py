"""Local student authentication: salted PBKDF2 passwords and revocable sessions."""
import hashlib, hmac, secrets, re, time, uuid
from contextvars import ContextVar
from fastapi import HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool

student_context = ContextVar("student_id")
COOKIE = "cl_student_session"
SESSION_SECONDS = 7 * 86400
ROUNDS = 600_000

def student_id():
    return student_context.get()

def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + ":" + hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ROUNDS).hex()

def verify_password(password, stored):
    return hmac.compare_digest(password_hash(password, stored.split(":")[0]), stored)

def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()

class Login(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)

class Register(Login):
    name: str = Field(min_length=1, max_length=80)
    save_progress: bool = False

def install_accounts(app, engine):
    with engine.begin() as db:
        db.execute(text("""CREATE TABLE IF NOT EXISTS students (
            id VARCHAR(64) PRIMARY KEY, name VARCHAR(80) NOT NULL,
            email VARCHAR(254) UNIQUE NOT NULL, password_hash TEXT NOT NULL,
            consent INTEGER NOT NULL DEFAULT 0, created DOUBLE PRECISION NOT NULL)"""))
        db.execute(text("""CREATE TABLE IF NOT EXISTS student_sessions (
            token_hash VARCHAR(64) PRIMARY KEY, student_id VARCHAR(64) NOT NULL REFERENCES students(id),
            expires DOUBLE PRECISION NOT NULL)"""))
        db.execute(text("""CREATE TABLE IF NOT EXISTS student_attempts (
            student_id VARCHAR(64) NOT NULL REFERENCES students(id), id VARCHAR(64) NOT NULL,
            task VARCHAR(64) NOT NULL, verdict TEXT NOT NULL, tag TEXT, hint INTEGER NOT NULL,
            created DOUBLE PRECISION NOT NULL, consent INTEGER NOT NULL, result TEXT NOT NULL,
            PRIMARY KEY(student_id,id))"""))
        db.execute(text("""CREATE TABLE IF NOT EXISTS student_sources (
            student_id VARCHAR(64) NOT NULL, attempt_id VARCHAR(64) NOT NULL, source_code TEXT NOT NULL,
            PRIMARY KEY(student_id,attempt_id),
            FOREIGN KEY(student_id,attempt_id) REFERENCES student_attempts(student_id,id))"""))
        db.execute(text("""CREATE TABLE IF NOT EXISTS student_hints (
            student_id VARCHAR(64) NOT NULL REFERENCES students(id), task VARCHAR(64) NOT NULL,
            PRIMARY KEY(student_id,task))"""))
        db.execute(text("CREATE INDEX IF NOT EXISTS student_attempts_lookup ON student_attempts(student_id,consent,task,created)"))
    def public(row):
        return {"id":row["id"],"name":row["name"],"email":row["email"]}
    def who(token):
        if not token or len(token)>128:return None
        with engine.begin() as db:
            row=db.execute(text("""SELECT s.id,s.name,s.email FROM students s JOIN student_sessions t ON s.id=t.student_id
                WHERE t.token_hash=:t AND t.expires>:now"""),{"t":token_hash(token),"now":time.time()}).mappings().first()
            return dict(row) if row else None
    def create_session(user, request, response):
        token=secrets.token_urlsafe(32)
        with engine.begin() as db:
            db.execute(text("DELETE FROM student_sessions WHERE expires<=:now"),{"now":time.time()})
            previous=request.cookies.get(COOKIE)
            if previous:db.execute(text("DELETE FROM student_sessions WHERE token_hash=:t"),{"t":token_hash(previous)})
            db.execute(text("INSERT INTO student_sessions(token_hash,student_id,expires) VALUES(:t,:s,:e)"),
                       {"t":token_hash(token),"s":user["id"],"e":time.time()+SESSION_SECONDS})
        response.set_cookie(COOKIE,token,max_age=SESSION_SECONDS,httponly=True,samesite="strict",secure=request.url.scheme=="https",path="/")
        return public(user)
    @app.middleware("http")
    async def student_auth(request, call_next):
        if not request.url.path.startswith("/api/"):return await call_next(request)
        # Local same-origin application; reject browser cross-origin requests, including login CSRF.
        origin=request.headers.get("origin")
        if request.headers.get("sec-fetch-site")=="cross-site" or (origin and origin != str(request.base_url).rstrip("/")):
            return JSONResponse({"detail":"Cross-origin requests are not permitted."},status_code=403,headers={"Cache-Control":"no-store"})
        public_path=request.url.path in ("/api/auth/register","/api/auth/login")
        user=await run_in_threadpool(who,request.cookies.get(COOKIE))
        if not public_path and not user:
            return JSONResponse({"detail":"Please sign in to continue."},status_code=401,headers={"Cache-Control":"no-store"})
        if user and request.headers.get("x-student-id") not in (None,user["id"]):
            return JSONResponse({"detail":"Your account changed. Sign in again."},status_code=401,headers={"Cache-Control":"no-store"})
        mark=student_context.set(user["id"] if user else None)
        try:
            response=await call_next(request)
            response.headers["Cache-Control"]="no-store"
            return response
        finally:student_context.reset(mark)
    @app.post("/api/auth/register",status_code=201)
    def register(data:Register,request:Request,response:Response):
        email=data.email.strip().lower();name=data.name.strip()
        if not name or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",email):
            raise HTTPException(400,"Enter your name and a valid email address.")
        if len(data.password)<8:raise HTTPException(400,"Use at least 8 characters for your password.")
        user={"id":uuid.uuid4().hex,"name":name,"email":email}
        try:
            with engine.begin() as db:
                db.execute(text("INSERT INTO students(id,name,email,password_hash,consent,created) VALUES(:id,:name,:email,:pw,:c,:now)"),
                           user|{"pw":password_hash(data.password),"c":int(data.save_progress),"now":time.time()})
        except IntegrityError:raise HTTPException(409,"This email already has an account. Sign in instead.")
        return create_session(user,request,response)
    @app.post("/api/auth/login")
    def login(data:Login,request:Request,response:Response):
        with engine.begin() as db:
            row=db.execute(text("SELECT * FROM students WHERE email=:e"),{"e":data.email.strip().lower()}).mappings().first()
        # Perform a hash even for an unknown email, avoiding obvious timing differences.
        valid=verify_password(data.password,row["password_hash"] if row else "00"*16+":"+"00"*32)
        if not row or not valid:raise HTTPException(401,"Incorrect email or password.")
        return create_session(dict(row),request,response)
    @app.get("/api/auth/me")
    def me(request:Request):
        user=who(request.cookies.get(COOKIE))
        if not user:raise HTTPException(401,"Please sign in to continue.")
        return public(user)
    @app.post("/api/auth/logout")
    def logout(request:Request,response:Response):
        token=request.cookies.get(COOKIE)
        if token:
            with engine.begin() as db:db.execute(text("DELETE FROM student_sessions WHERE token_hash=:t"),{"t":token_hash(token)})
        response.delete_cookie(COOKIE,path="/",httponly=True,samesite="strict")
        return {"signed_out":True}
