from faster_whisper import WhisperModel
import os

model_size = "base"
download_root = "./models"

print(f"🦞 小龙虾正在为你下载 {model_size} 模型到 {download_root}...")

try:
    # 强制重新触发下载
    model = WhisperModel(model_size, device="cpu", compute_type="int8", download_root=download_root)
    print(f"✅ {model_size} 模型下载并加载成功！")
except Exception as e:
    print(f"❌ 下载失败: {e}")
