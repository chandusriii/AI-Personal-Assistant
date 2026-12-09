"""Flask web application for the AI Personal Assistant."""
import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, url_for
from werkzeug.utils import secure_filename
from assistant import PersonalAssistant

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
GENERATED_DIR = BASE_DIR / "static" / "generated"
GENERATED_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "development-only-change-me")
assistant = None


def get_assistant():
    global assistant
    if assistant is None:
        assistant = PersonalAssistant()
    return assistant


def error(message, status=400):
    return jsonify({"error": message}), status


def read_image_upload():
    image = request.files.get("image")
    if image is None or not image.filename:
        return None, "Please choose an image."
    filename = secure_filename(image.filename)
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        return None, "Supported formats: PNG, JPG, JPEG, WEBP and GIF."
    data = image.read()
    if not data:
        return None, "The selected image is empty."
    mime_type = image.mimetype or "application/octet-stream"
    if not mime_type.startswith("image/"):
        return None, "The uploaded file must be an image."
    return (data, filename, mime_type), None


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    question = request.form.get("question", "").strip()
    if not question:
        return error("Please enter a question.")
    try:
        return jsonify({"response": get_assistant().ans_query(question)})
    except Exception:
        app.logger.exception("Question answering failed")
        return error("The assistant could not answer. Check API key, model access and server logs.", 502)


@app.route("/summarize", methods=["POST"])
def summarize():
    email_text = request.form.get("email", "").strip()
    if not email_text:
        return error("Please paste the email you want summarized.")
    try:
        return jsonify({"response": get_assistant().summarize_email(email_text)})
    except Exception:
        app.logger.exception("Email summarization failed")
        return error("Summarization failed. Check API key, model access and server logs.", 502)


@app.route("/analyze-image", methods=["POST"])
def analyze_image():
    upload, message = read_image_upload()
    if message:
        return error(message)
    question = request.form.get("question", "Describe this image.").strip()
    data, _, mime_type = upload
    try:
        return jsonify({"response": get_assistant().analyze_image(data, mime_type, question)})
    except Exception:
        app.logger.exception("Image analysis failed")
        return error("Image analysis failed. Check API key, model access and server logs.", 502)


@app.route("/generate-image", methods=["POST"])
def generate_image():
    prompt = request.form.get("prompt", "").strip()
    if not prompt:
        return error("Please describe the image you want to generate.")
    try:
        data = get_assistant().generate_image(prompt)
        filename = "generated-" + uuid.uuid4().hex + ".png"
        (GENERATED_DIR / filename).write_bytes(data)
        return jsonify({"image_url": url_for("static", filename="generated/" + filename)})
    except Exception:
        app.logger.exception("Image generation failed")
        return error("Image generation failed. Check image model access and server logs.", 502)


@app.route("/edit-image", methods=["POST"])
def edit_image():
    upload, message = read_image_upload()
    if message:
        return error(message)
    prompt = request.form.get("prompt", "").strip()
    if not prompt:
        return error("Please describe how you want to edit the image.")
    data, filename, _ = upload
    try:
        edited = get_assistant().edit_image(data, filename, prompt)
        output_name = "edited-" + uuid.uuid4().hex + ".png"
        (GENERATED_DIR / output_name).write_bytes(edited)
        return jsonify({"image_url": url_for("static", filename="generated/" + output_name)})
    except Exception:
        app.logger.exception("Image editing failed")
        return error("Image editing failed. Check image model access and server logs.", 502)


@app.errorhandler(413)
def too_large(_exc):
    return error("Image is too large. Maximum upload size is 10 MB.", 413)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
