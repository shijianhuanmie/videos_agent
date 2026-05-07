from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import threading
import traceback

from main import run_agent   # 👈 你的智能体文件是 main.py

app = Flask(__name__)

# ⭐ 解决跨域问题（关键）
CORS(app)

# =========================
# 路径配置
# =========================
UPLOAD_FOLDER = "D:/unityproject/AI_DigitalHuman/videos_agent"
VIDEO_PATH = os.path.join(UPLOAD_FOLDER, "test.mp4")


# =========================
# 上传接口
# =========================
@app.route("/upload", methods=["POST"])
def upload_video():
    try:
        # 获取文件
        file = request.files["video"]

        # 保存视频
        file.save(VIDEO_PATH)

        print("✅ 视频已保存:", VIDEO_PATH)

        # =========================
        # 后台运行智能体（避免阻塞前端）
        # =========================
        def task():
            try:
                print("🚀 开始执行 run_agent()")
                run_agent()
                print("✅ run_agent 执行完成")
            except Exception:
                print("❌ run_agent 运行错误：")
                print(traceback.format_exc())

        threading.Thread(target=task).start()

        return jsonify({
            "code": 200,
            "message": "上传成功，智能体已开始运行"
        })

    except Exception:
        print("❌ upload接口错误：")
        print(traceback.format_exc())

        return jsonify({
            "code": 500,
            "message": "上传失败"
        }), 500


# =========================
# 可选：直接打开网页（避免你双击html）
# =========================
@app.route("/")
def home():
    try:
        with open("upload.html", "r", encoding="utf-8") as f:
            return f.read()
    except:
        return "upload.html not found"


# =========================
# 启动服务
# =========================
if __name__ == "__main__":
    print("🚀 Flask服务启动：http://127.0.0.1:5000")
    app.run(debug=True)