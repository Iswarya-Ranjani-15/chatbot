import os
from functools import wraps
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from firebase_admin import auth as firebase_auth

from config_loader import load_active_config
from services.firebase_service import (
    firebase_available,
    get_user_profile,
    upsert_user_profile,
    get_conversations,
    create_conversation,
    delete_conversation,
    get_history,
    append_messages,
)
from services.gemini_service import get_gemini_reply

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-me-in-production")

bot_config = load_active_config()
SYSTEM_PROMPT = bot_config.build_system_prompt()


def require_user(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not firebase_available():
            return jsonify({"error": "Firebase is not configured. Add Firebase credentials first."}), 503

        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify({"error": "Authentication required."}), 401

        token = header.split(" ", 1)[1].strip()
        try:
            decoded = firebase_auth.verify_id_token(token)
        except Exception:
            return jsonify({"error": "Your login session is invalid or expired."}), 401

        request.user = decoded
        return fn(*args, **kwargs)
    return wrapper


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/config")
def api_config():
    return jsonify(bot_config.public_dict())


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "firebase": firebase_available()})


@app.route("/api/me", methods=["GET"])
@require_user
def me():
    uid = request.user["uid"]
    profile = get_user_profile(uid)
    if not profile:
        profile = {
            "uid": uid,
            "email": request.user.get("email", ""),
            "displayName": request.user.get("name", ""),
            "photoURL": request.user.get("picture", ""),
        }
        upsert_user_profile(uid, profile)
    return jsonify(profile)


@app.route("/api/me", methods=["PUT"])
@require_user
def update_me():
    uid = request.user["uid"]
    data = request.get_json(silent=True) or {}
    allowed = {
        "displayName", "photoURL", "theme", "accentColor",
        "enterToSend", "showTimestamps"
    }
    updates = {k: data[k] for k in allowed if k in data}
    updates["uid"] = uid
    updates.setdefault("email", request.user.get("email", ""))
    upsert_user_profile(uid, updates)
    return jsonify({"status": "ok"})


@app.route("/api/conversations", methods=["GET"])
@require_user
def conversations():
    return jsonify({"conversations": get_conversations(request.user["uid"])})


@app.route("/api/conversations", methods=["POST"])
@require_user
def new_conversation():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "New conversation").strip()[:120]
    item = create_conversation(request.user["uid"], title)
    return jsonify(item), 201


@app.route("/api/conversations/<conversation_id>", methods=["GET"])
@require_user
def conversation(conversation_id):
    return jsonify({
        "messages": get_history(request.user["uid"], conversation_id)
    })


@app.route("/api/conversations/<conversation_id>", methods=["DELETE"])
@require_user
def remove_conversation(conversation_id):
    delete_conversation(request.user["uid"], conversation_id)
    return jsonify({"status": "ok"})


@app.route("/api/chat", methods=["POST"])
@require_user
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()
    conversation_id = (data.get("conversationId") or "").strip()

    if not user_message:
        return jsonify({"error": "Message cannot be empty."}), 400

    if not conversation_id:
        created = create_conversation(request.user["uid"], "New conversation")
        conversation_id = created["id"]

    try:
        history = get_history(request.user["uid"], conversation_id)
        reply = get_gemini_reply(SYSTEM_PROMPT, history, user_message)
        append_messages(
            request.user["uid"],
            conversation_id,
            bot_config.as_dict()["bot"]["name"],
            user_message,
            reply,
        )
        return jsonify({
            "reply": reply,
            "bot_name": bot_config.as_dict()["bot"]["name"],
            "conversationId": conversation_id,
        })
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 500
    except Exception as exc:
        return jsonify({"error": f"Chat service error: {exc}"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
