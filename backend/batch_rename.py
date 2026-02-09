import sqlite3
import json
import requests
import os

DB_PATH = "notes.db"
OPENROUTER_API_KEY = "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"
MODEL_NAME = "deepseek/deepseek-r1"

def batch_rename():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # 查找所有还是原始数字命名的记录
    c.execute("SELECT id, transcript FROM notes WHERE filename LIKE 'flashnote_%' OR filename LIKE '177%'")
    rows = c.fetchall()
    
    if not rows:
        print(">> 没有发现需要重命名的旧记录。")
        return

    print(f">> 发现 {len(rows)} 条旧记录，开始请求 AI 生成标题...")

    for note_id, transcript in rows:
        if not transcript or len(transcript.strip()) < 5:
            continue
            
        print(f">> 正在处理 ID: {note_id[:8]}...")
        
        prompt = f"请根据以下文本生成一个10字以内的极简标题（不要有特殊字符）：\n\n{transcript}"
        
        try:
            url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": MODEL_NAME, 
                "messages": [{"role": "user", "content": prompt}]
            }
            
            # 禁用环境代理
            session = requests.Session()
            session.trust_env = False
            response = session.post(url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                new_title = response.json()['choices'][0]['message']['content'].strip().replace('"', '').replace(' ', '')
                # 去掉 AI 可能带的“标题：”前缀
                new_title = new_title.split('：')[-1].split(':')[-1]
                
                print(f"   [成功] -> {new_title}")
                c.execute("UPDATE notes SET filename=? WHERE id=?", (new_title, note_id))
                conn.commit()
            else:
                print(f"   [失败] AI 响应错误: {response.status_code}")
        except Exception as e:
            print(f"   [报错] {e}")

    conn.close()
    print(">> 批量重命名完成！")

if __name__ == "__main__":
    batch_rename()
