import os
from flask import Flask, request, send_from_directory
from werkzeug.middleware.proxy_fix import ProxyFix
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import (
    MessageEvent,
    TextMessage,
    TextSendMessage,
    ImageSendMessage,
    LocationSendMessage,
)

channel_secret = os.getenv("CHANNEL_SECRET", "xxx")
channel_access_token = os.getenv("CHANNEL_ACCESS_TOKEN", "xxx")

line_bot_api = LineBotApi(channel_access_token)
handler = WebhookHandler(channel_secret)

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_host=1, x_proto=1)


def get_base_url():
    env_url = os.getenv("RENDER_EXTERNAL_URL")
    if env_url:
        return env_url.rstrip("/")
    return request.url_root.rstrip("/")


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "GET":
        return "Hello Line Chatbot", 200

    signature = request.headers.get("X-Line-Signature", "")
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        return "Invalid signature", 400
    except Exception as e:
        print("Webhook error:", e)
        return "Error", 500
    return "OK", 200


@handler.add(MessageEvent, message=TextMessage)
def handle_text_message(event):
    text = event.message.text.strip()
    base_url = get_base_url()

    # 1. ทักทาย (1 คะแนน)
    if text == "สวัสดีครับ":
        reply = TextSendMessage(
            text="สวัสดีครับ ยินดีต้อนรับครับ ต้องการสอบถามอะไรเพิ่มเติมสามารถพิมพ์มาได้เลยนะครับ"
        )
        line_bot_api.reply_message(event.reply_token, reply)

    # 2. ถามชื่อร้าน (2 คะแนน)
    elif text in ["ร้านชื่ออะไร", "ชื่อร้านอะไร", "ชื่ออะไร", "ร้านอะไร", "ชื่อ"]:
        reply = TextSendMessage(text="ร้านเปรมนมสด ยินดีให้บริการครับ")
        line_bot_api.reply_message(event.reply_token, reply)

    # 3. เมนูแนะนำ -> ข้อความ + รูป img02.jpg (2 คะแนน)
    elif text in ["เมนูแนะนำ", "แนะนำที", "กินอะไรดี", "อะไรอร่อย"]:
        messages = [
            TextSendMessage(
                text="ทางร้านแนะนำให้ลองเมนูนี้เลยครับ\nโอริโอ้เฟรปเป้ (Oreo Frappe)"
            ),
            ImageSendMessage(
                original_content_url=f"{base_url}/static/img02.jpg",
                preview_image_url=f"{base_url}/static/img02.jpg",
            ),
        ]
        line_bot_api.reply_message(event.reply_token, messages)

    # เงื่อนไขเสริมจากบริบทเดิม
    elif text == "เมนูต้องลอง":
        images = [
            ImageSendMessage(
                original_content_url=f"{base_url}/static/img03.jpg",
                preview_image_url=f"{base_url}/static/img03.jpg",
            ),
            ImageSendMessage(
                original_content_url=f"{base_url}/static/img04.jpg",
                preview_image_url=f"{base_url}/static/img04.jpg",
            ),
            ImageSendMessage(
                original_content_url=f"{base_url}/static/img05.jpg",
                preview_image_url=f"{base_url}/static/img05.jpg",
            ),
        ]
        line_bot_api.reply_message(event.reply_token, images)

    elif text == "พิกัดร้าน":
        loc = LocationSendMessage(
            title="ร้านเปรมนมสด",
            address="เปรมนมสด",
            latitude=14.9905697,
            longitude=103.0943279,
        )
        line_bot_api.reply_message(event.reply_token, loc)

    else:
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=f"รับข้อความแล้วครับ: {text}"),
        )


@app.route("/static/<path:path>")
def send_static_content(path):
    return send_from_directory("static", path)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)


