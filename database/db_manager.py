"""
Database Manager — Smart Resume AI
Supports MongoDB (primary) with SQLite fallback
"""

import os
import json
import sqlite3
import datetime
import hashlib
from typing import Optional, Dict, Any, List

# ─── Try to import pymongo ───────────────────────────────────────────────────
try:
    from pymongo import MongoClient
    from pymongo.errors import ConnectionFailure
    MONGO_AVAILABLE = True
except ImportError:
    MONGO_AVAILABLE = False


class DatabaseManager:
    """Unified database interface supporting MongoDB or SQLite."""

    def __init__(self):
        self.db_type = "sqlite"
        self.db = None
        self._try_mongo()
        if self.db_type == "sqlite":
            self._init_sqlite()

    # ── Connection ───────────────────────────────────────────────────────────
    def _try_mongo(self):
        mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
        if not MONGO_AVAILABLE:
            return
        try:
            client = MongoClient(mongo_uri, serverSelectionTimeoutMS=2000)
            client.admin.command("ping")
            self.db = client["smart_resume_ai"]
            self.db_type = "mongodb"
            print("✅ Connected to MongoDB")
        except Exception:
            print("⚠️  MongoDB unavailable — using SQLite fallback")

    def _init_sqlite(self):
        db_path = os.path.join(os.path.dirname(__file__), "resume_ai.db")
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()
        print("✅ SQLite initialized")

    def _create_tables(self):
        cur = self.conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id         TEXT PRIMARY KEY,
                email      TEXT UNIQUE NOT NULL,
                name       TEXT,
                password   TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS resumes (
                id              TEXT PRIMARY KEY,
                user_id         TEXT,
                filename        TEXT,
                content_text    TEXT,
                raw_data        TEXT,
                uploaded_at     TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS analyses (
                id              TEXT PRIMARY KEY,
                resume_id       TEXT,
                user_id         TEXT,
                job_title       TEXT,
                job_description TEXT,
                ats_score       REAL,
                keyword_score   REAL,
                skills_score    REAL,
                overall_score   REAL,
                result_json     TEXT,
                created_at      TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(resume_id) REFERENCES resumes(id)
            );

            CREATE TABLE IF NOT EXISTS built_resumes (
                id          TEXT PRIMARY KEY,
                user_id     TEXT,
                title       TEXT,
                template    TEXT,
                content     TEXT,
                created_at  TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at  TEXT DEFAULT CURRENT_TIMESTAMP
            );
        """)
        self.conn.commit()

    # ── ID Generation ────────────────────────────────────────────────────────
    def _new_id(self, prefix: str = "") -> str:
        import uuid
        return f"{prefix}{uuid.uuid4().hex[:12]}"

    # ════════════════════════════════════════════════════════════════════════
    # USER OPERATIONS
    # ════════════════════════════════════════════════════════════════════════
    def create_user(self, email: str, name: str, password: str = "") -> Dict:
        uid = self._new_id("usr_")
        hashed = hashlib.sha256(password.encode()).hexdigest() if password else ""
        user = {"id": uid, "email": email, "name": name, "password": hashed,
                "created_at": str(datetime.datetime.utcnow())}
        if self.db_type == "mongodb":
            self.db.users.insert_one({**user, "_id": uid})
        else:
            cur = self.conn.cursor()
            cur.execute("INSERT OR IGNORE INTO users (id,email,name,password,created_at) VALUES (?,?,?,?,?)",
                        (uid, email, name, hashed, user["created_at"]))
            self.conn.commit()
        return user

    def get_user_by_email(self, email: str) -> Optional[Dict]:
        if self.db_type == "mongodb":
            return self.db.users.find_one({"email": email}, {"_id": 0})
        cur = self.conn.cursor()
        row = cur.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        return dict(row) if row else None

    # ════════════════════════════════════════════════════════════════════════
    # RESUME OPERATIONS
    # ════════════════════════════════════════════════════════════════════════
    def save_resume(self, user_id: str, filename: str, content_text: str, raw_data: Dict) -> str:
        rid = self._new_id("res_")
        doc = {"id": rid, "user_id": user_id, "filename": filename,
               "content_text": content_text, "raw_data": json.dumps(raw_data),
               "uploaded_at": str(datetime.datetime.utcnow())}
        if self.db_type == "mongodb":
            self.db.resumes.insert_one({**doc, "_id": rid})
        else:
            cur = self.conn.cursor()
            cur.execute("INSERT INTO resumes (id,user_id,filename,content_text,raw_data,uploaded_at) VALUES (?,?,?,?,?,?)",
                        tuple(doc.values()))
            self.conn.commit()
        return rid

    def get_resume(self, resume_id: str) -> Optional[Dict]:
        if self.db_type == "mongodb":
            doc = self.db.resumes.find_one({"id": resume_id}, {"_id": 0})
            if doc:
                doc["raw_data"] = json.loads(doc.get("raw_data", "{}"))
            return doc
        cur = self.conn.cursor()
        row = cur.execute("SELECT * FROM resumes WHERE id=?", (resume_id,)).fetchone()
        if row:
            d = dict(row)
            d["raw_data"] = json.loads(d.get("raw_data") or "{}")
            return d
        return None

    def get_user_resumes(self, user_id: str) -> List[Dict]:
        if self.db_type == "mongodb":
            return list(self.db.resumes.find({"user_id": user_id}, {"_id": 0, "content_text": 0}))
        cur = self.conn.cursor()
        rows = cur.execute("SELECT id,user_id,filename,uploaded_at FROM resumes WHERE user_id=?", (user_id,)).fetchall()
        return [dict(r) for r in rows]

    # ════════════════════════════════════════════════════════════════════════
    # ANALYSIS OPERATIONS
    # ════════════════════════════════════════════════════════════════════════
    def save_analysis(self, resume_id: str, user_id: str, job_title: str,
                      job_description: str, result: Dict) -> str:
        aid = self._new_id("ana_")
        doc = {
            "id": aid, "resume_id": resume_id, "user_id": user_id,
            "job_title": job_title, "job_description": job_description,
            "ats_score":     result.get("ats_score", 0),
            "keyword_score": result.get("keyword_score", 0),
            "skills_score":  result.get("skills_score", 0),
            "overall_score": result.get("overall_score", 0),
            "result_json":   json.dumps(result),
            "created_at":    str(datetime.datetime.utcnow()),
        }
        if self.db_type == "mongodb":
            self.db.analyses.insert_one({**doc, "_id": aid})
        else:
            cur = self.conn.cursor()
            cur.execute("""
                INSERT INTO analyses (id,resume_id,user_id,job_title,job_description,
                ats_score,keyword_score,skills_score,overall_score,result_json,created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)
            """, (aid, resume_id, user_id, job_title, job_description,
                  doc["ats_score"], doc["keyword_score"], doc["skills_score"],
                  doc["overall_score"], doc["result_json"], doc["created_at"]))
            self.conn.commit()
        return aid

    def get_user_analyses(self, user_id: str, limit: int = 20) -> List[Dict]:
        if self.db_type == "mongodb":
            docs = list(self.db.analyses.find({"user_id": user_id}, {"_id": 0})
                        .sort("created_at", -1).limit(limit))
            for d in docs:
                d["result_json"] = json.loads(d.get("result_json", "{}"))
            return docs
        cur = self.conn.cursor()
        rows = cur.execute("""
            SELECT id,job_title,ats_score,keyword_score,skills_score,overall_score,created_at
            FROM analyses WHERE user_id=? ORDER BY created_at DESC LIMIT ?
        """, (user_id, limit)).fetchall()
        return [dict(r) for r in rows]

    def get_analysis(self, analysis_id: str) -> Optional[Dict]:
        if self.db_type == "mongodb":
            doc = self.db.analyses.find_one({"id": analysis_id}, {"_id": 0})
            if doc:
                doc["result"] = json.loads(doc.get("result_json", "{}"))
            return doc
        cur = self.conn.cursor()
        row = cur.execute("SELECT * FROM analyses WHERE id=?", (analysis_id,)).fetchone()
        if row:
            d = dict(row)
            d["result"] = json.loads(d.get("result_json") or "{}")
            return d
        return None

    # ════════════════════════════════════════════════════════════════════════
    # BUILT RESUME OPERATIONS
    # ════════════════════════════════════════════════════════════════════════
    def save_built_resume(self, user_id: str, title: str, template: str, content: Dict) -> str:
        bid = self._new_id("bld_")
        now = str(datetime.datetime.utcnow())
        doc = {"id": bid, "user_id": user_id, "title": title, "template": template,
               "content": json.dumps(content), "created_at": now, "updated_at": now}
        if self.db_type == "mongodb":
            self.db.built_resumes.insert_one({**doc, "_id": bid})
        else:
            cur = self.conn.cursor()
            cur.execute("INSERT INTO built_resumes (id,user_id,title,template,content,created_at,updated_at) VALUES (?,?,?,?,?,?,?)",
                        tuple(doc.values()))
            self.conn.commit()
        return bid

    def get_user_built_resumes(self, user_id: str) -> List[Dict]:
        if self.db_type == "mongodb":
            docs = list(self.db.built_resumes.find({"user_id": user_id}, {"_id": 0, "content": 0}))
            return docs
        cur = self.conn.cursor()
        rows = cur.execute("SELECT id,title,template,created_at,updated_at FROM built_resumes WHERE user_id=? ORDER BY updated_at DESC",
                           (user_id,)).fetchall()
        return [dict(r) for r in rows]

    # ── Stats ────────────────────────────────────────────────────────────────
    def get_user_stats(self, user_id: str) -> Dict:
        resumes   = len(self.get_user_resumes(user_id))
        analyses  = self.get_user_analyses(user_id)
        n_analyses = len(analyses)
        avg_score  = round(sum(a.get("overall_score", 0) for a in analyses) / max(n_analyses, 1), 1)
        best_score = max((a.get("overall_score", 0) for a in analyses), default=0)
        return {
            "resumes":    resumes,
            "analyses":   n_analyses,
            "avg_score":  avg_score,
            "best_score": best_score,
        }
