import cv2
import os
import base64
import requests
import time
import shutil

# =========================
# 🔧 配置区
# =========================

API_KEY = "sk-c1c147a0242e49f7869864af2205915a"
API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
MODEL_NAME = "qwen2.5-vl-7b-instruct"

ACTIONS = ["sit", "walk", "stand", "typing","drink"]

FRAME_INTERVAL = 60

# 👉 你的视频路径（不用改）
VIDEO_PATH = "D:/unityproject/AI_DigitalHuman/videos_agent/test.mp4"


# =========================
# 图片编码
# =========================
def encode_image(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


# =========================
# 调用模型
# =========================
def call_qwen(image_path):
    base64_image = encode_image(image_path)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = (
        "你是一个动作识别模型。\n"
        "请从以下类别中选择一个：sit, walk, stand, typing，drink。\n"
        "只返回一个单词，不要解释。\n"
        "如果无法判断，返回 sit。"
    )

    data = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "max_tokens": 5,
        "temperature": 0
    }

    try:
        res = requests.post(API_URL, headers=headers, json=data)

        if res.status_code != 200:
            print("❌ API错误:", res.text)
            return "typing"

        text = res.json()["choices"][0]["message"]["content"].lower()

        for a in ACTIONS:
            if a in text:
                return a

        return "typing"

    except Exception as e:
        print("❌ 调用失败:", e)
        return "typing"


# =========================
# 抽帧
# =========================
def extract_frames(video_path, output_folder):
    print("\n===== DEBUG =====")
    print("视频路径:", video_path)
    print("文件存在:", os.path.exists(video_path))

    cap = cv2.VideoCapture(video_path)

    print("是否打开成功:", cap.isOpened())

    if not cap.isOpened():
        print("❌ 视频无法打开")
        return 0

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    frame_count = 0
    saved_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_count % FRAME_INTERVAL == 0:
            frame = cv2.resize(frame, (512, 512))
            path = os.path.join(output_folder, f"frame_{saved_count}.jpg")
            cv2.imwrite(path, frame)
            saved_count += 1

        frame_count += 1

    cap.release()

    print(f"✅ 抽帧完成：{saved_count} 张\n")
    return saved_count


# =========================
# 去抖
# =========================
def smooth_actions(actions, min_len=3):
    if not actions:
        return actions

    result = []
    prev = actions[0]
    count = 1

    for i in range(1, len(actions)):
        if actions[i] == prev:
            count += 1
        else:
            if count < min_len:
                result.extend([prev] * min_len)
            else:
                result.extend([prev] * count)

            prev = actions[i]
            count = 1

    result.extend([prev] * count)
    return result


# =========================
# ⭐ 写入Unity（终极稳定版）
# =========================
def write_to_unity(results):
    # 当前目录（videos_agent）
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 上一级目录（AI_DigitalHuman）
    parent_dir = os.path.dirname(current_dir)

    # Unity路径
    unity_action_path = os.path.join(parent_dir, "Assets", "action.txt")
    temp_path = unity_action_path + ".tmp"

    print("👉 写入临时文件:", temp_path)

    # 1️⃣ 写临时文件
    with open(temp_path, "w", encoding="utf-8") as f:
        for a in results:
            f.write(a + "\n")

    # 2️⃣ 替换（关键！保证Unity能检测到变化）
    shutil.move(temp_path, unity_action_path)

    print("✅ 已安全写入 Unity action.txt")


# =========================
# 主流程
# =========================
def run_agent():
    frame_folder = "frames"

    # 1️⃣ 抽帧
    num = extract_frames(VIDEO_PATH, frame_folder)

    if num == 0:
        print("❌ 抽帧失败")
        return

    frame_files = sorted(os.listdir(frame_folder))
    results = []

    # 2️⃣ 动作识别
    for i, f in enumerate(frame_files):
        path = os.path.join(frame_folder, f)

        print(f"[{i+1}/{len(frame_files)}] 识别:", f)

        action = call_qwen(path)
        print("→", action)

        results.append(action)
        time.sleep(1)

    # 3️⃣ 去抖
    print("\n👉 去抖处理中...")
    results = smooth_actions(results)

    # 4️⃣ 写入Unity
    write_to_unity(results)

    print("\n🎉 完整流程结束！Unity应该已响应")


# =========================
# 入口
# =========================
if __name__ == "__main__":
    run_agent()