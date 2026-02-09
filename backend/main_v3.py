"""
FlashNote Backend v3.0
集成支付功能
"""

import sys, os, uuid, uvicorn, requests, sqlite3, json
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from trial_manager import TrialManager
from payment_api import router as payment_router

app = FastAPI(title="FlashNote API", version="3.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# 挂载支付路由
app.include_router(payment_router)

DB_PATH = "notes.db"
UPLOAD_DIR = "uploads"

# 初始化试用管理器
trial_manager = TrialManager()

def init_db():
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS notes (id TEXT PRIMARY KEY, filename TEXT, transcript TEXT, summary TEXT, full_json TEXT, created_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS todos (id INTEGER PRIMARY KEY AUTOINCREMENT, note_id TEXT, content TEXT, stage INTEGER DEFAULT 0, created_at TEXT)")
    try: c.execute("ALTER TABLE todos ADD COLUMN stage INTEGER DEFAULT 0")
    except: pass
    conn.commit(); conn.close()

init_db()
if not os.path.exists(UPLOAD_DIR): os.makedirs(UPLOAD_DIR)

from faster_whisper import WhisperModel
print(">> 加载引擎...")
try:
    model_path = os.path.join(os.getcwd(), "models", "small")
    if not os.path.exists(model_path): model_path = os.path.join(os.getcwd(), "models", "base")
    model = WhisperModel(model_path, device="cpu", compute_type="int8", local_files_only=True)
except Exception as e: print(f"Error: {e}")

OPENROUTER_API_KEY = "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"
MODEL_NAME = "deepseek/deepseek-r1"

# ========== 试用和License接口 ==========

@app.get("/trial/status")
async def get_trial_status():
    """获取试用状态"""
    return trial_manager.check_trial_status()

@app.post("/license/activate")
async def activate_license(data: dict):
    """激活License"""
    license_key = data.get("license_key", "")
    result = trial_manager.activate_license(license_key)
    return result

@app.get("/device/id")
async def get_device_id():
    """获取设备ID"""
    return {"device_id": trial_manager.get_device_id()}

# ========== 原有接口 ==========

@app.get("/stats")
async def get_stats():
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM notes"); n = c.fetchone()[0]
        c.execute("SELECT stage, COUNT(*) FROM todos GROUP BY stage"); t = dict(c.fetchall())
        conn.close()
        
        trial_status = trial_manager.check_trial_status()
        
        return {
            "notes_count": n, 
            "todo_stats": {0: t.get(0,0), 1: t.get(1,0), 2: t.get(2,0)},
            "trial_status": trial_status
        }
    except: 
        return {
            "notes_count": 0, 
            "todo_stats": {0:0,1:0,2:0},
            "trial_status": trial_manager.check_trial_status()
        }

@app.get("/history")
async def get_history():
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT id, filename, created_at FROM notes ORDER BY created_at DESC"); rows = c.fetchall(); conn.close()
    return [{"id": r[0], "title": r[1], "date": r[2]} for r in rows]

@app.get("/note/{note_id}")
async def get_note(note_id: str):
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT transcript, summary, full_json FROM notes WHERE id=?", (note_id,)); row = c.fetchone(); conn.close()
    if row: return {"transcript": row[0], "summary": row[1], "full_json": json.loads(row[2] or "[]")}
    return {"error": "404"}

@app.get("/todos")
async def get_all_todos():
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT id, content, stage FROM todos ORDER BY id DESC"); rows = c.fetchall(); conn.close()
    return [{"id": r[0], "content": r[1], "stage": r[2]} for r in rows]

@app.post("/todos/add")
async def add_todo(data: dict):
    content = data.get("content")
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT id FROM todos WHERE content = ?", (content, ))
    if c.fetchone(): conn.close(); return {"ok": False, "msg": "任务已存在"}
    c.execute("INSERT INTO todos (note_id, content, created_at) VALUES ('manual', ?, ?)", (content, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit(); conn.close()
    return {"ok": True}

@app.post("/todos/delete/{todo_id}")
async def delete_todo(todo_id: int):
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("DELETE FROM todos WHERE id = ?", (todo_id,)); conn.commit(); conn.close()
    return {"ok": True}

@app.post("/todos/clear")
async def clear_todos():
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("DELETE FROM todos"); conn.commit(); conn.close()
    return {"ok": True}

@app.post("/todos/move")
async def move_todo(data: dict):
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("UPDATE todos SET stage = ? WHERE id = ?", (data.get("stage"), data.get("id"))); conn.commit(); conn.close()
    return {"ok": True}

@app.post("/reset-note")
async def reset_note(data: dict):
    note_id = data.get("note_id")
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("UPDATE notes SET summary = '' WHERE id = ?", (note_id,))
    conn.commit(); conn.close()
    return {"ok": True}

@app.post("/summarize")
async def summarize(data: dict):
    status = trial_manager.check_trial_status()
    if not status["is_valid"]:
        raise HTTPException(status_code=403, detail=status["message"])
    
    txt, nid = data.get("text", ""), data.get("note_id", "")
    p = f"""你是一名顶级商业速记员。请深度优化纪要：
    结构：一、项目目标（核心目标、痛点）；二、功能架构；三、解决方案；四、实施路径。
    要求：1.生成10字内标题；2.极其详细Markdown纪要；3.不多于5个Action Items。
    原始文本：{txt}
    严格JSON: {{"title":"...","summary":"...","tasks":["..."]}}"""
    try:
        s = requests.Session(); s.trust_env = False
        res = s.post("https://openrouter.ai/api/v1/chat/completions", headers={"Authorization": f"Bearer {OPENROUTER_API_KEY}"}, json={"model": MODEL_NAME, "messages": [{"role": "user", "content": p}], "response_format": {"type": "json_object"}}, timeout=60)
        ai = json.loads(res.json()['choices'][0]['message']['content'])
        title, summ, tasks = ai.get("title","未命名"), ai.get("summary",""), ai.get("tasks",[])
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("UPDATE notes SET summary=?, filename=? WHERE id=?", (summ, title, nid))
        for tk in tasks:
            c.execute("SELECT id FROM todos WHERE content = ?", (tk,))
            if not c.fetchone(): c.execute("INSERT INTO todos (note_id, content, stage, created_at) VALUES (?, ?, 0, ?)", (nid, tk, datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit(); conn.close()
        return {"summary": summ, "title": title}
    except Exception as e: return {"error": str(e)}

@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    status = trial_manager.check_trial_status()
    if not status["is_valid"]:
        raise HTTPException(status_code=403, detail=status["message"])
    
    fid = str(uuid.uuid4()); path = os.path.join(UPLOAD_DIR, f"{fid}_{file.filename}")
    with open(path, "wb") as f: f.write(await file.read())
    
    segs, info = model.transcribe(path, beam_size=5, language="zh")
    full, sl = "", []
    for s in segs: full += s.text + " "; sl.append({"start": round(s.start, 2), "text": s.text})
    
    duration_minutes = int(info.duration / 60) + 1
    trial_manager.add_usage_minutes(duration_minutes)
    
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("INSERT INTO notes (id, filename, transcript, summary, full_json, created_at) VALUES (?, ?, ?, ?, ?, ?)", (fid, file.filename, full, "", json.dumps(sl), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit(); conn.close()
    return {"id": fid, "duration_minutes": duration_minutes}

if __name__ == "__main__": 
    print("\n" + "="*50)
    print("FlashNote Backend v3.0 (含支付功能)")
    print("="*50)
    
    status = trial_manager.check_trial_status()
    print(f"\n试用状态: {status['message']}")
    if not status['is_licensed']:
        print(f"剩余天数: {status['days_left']} 天")
        print(f"剩余时长: {status['minutes_left']} 分钟")
    print(f"设备ID: {trial_manager.get_device_id()}")
    print("\n" + "="*50 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8011)
