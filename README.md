# AI Personal Assistant

A Flask-based AI assistant built with Python and the OpenAI API. It supports general questions, email summarization, image understanding, image generation, and image editing.

## Features
- Ask Anything using the OpenAI Responses API.
- Summarize pasted emails into 2–3 concise sentences.
- Upload an image and ask questions about it.
- Generate images from text prompts.
- Edit uploaded images using natural-language instructions.

## Stack
Python, Flask, OpenAI Python SDK, Responses API, GPT Image models, HTML, CSS and JavaScript.

## Setup
1. Clone this repository and enter the folder.
2. Create a virtual environment: python -m venv .venv
3. Activate it: .venv\\Scripts\\activate on Windows, or source .venv/bin/activate on macOS/Linux.
4. Install dependencies: pip install -r requirements.txt
5. Copy .env.example to .env and add your own OPENAI_API_KEY.
6. Run: python app.py
7. Open http://127.0.0.1:5000

## Environment variables
OPENAI_API_KEY is required. OPENAI_MODEL, OPENAI_IMAGE_MODEL and OPENAI_IMAGE_EDIT_MODEL can be changed to models enabled for your account. FLASK_SECRET_KEY should be set to a long random value before deployment.

## Routes
| Route | Method | Purpose |
|---|---|---|
| / | GET | Assistant interface |
| /ask | POST | General question answering |
| /summarize | POST | Email summarization |
| /analyze-image | POST | Image understanding |
| /generate-image | POST | Image generation |
| /edit-image | POST | Image editing |

## Security notes
Never commit .env or API keys. The key stays on the Flask server. Uploads are limited to 10 MB and checked for supported image formats. The built-in Flask server is for local development only; use a production WSGI server when deploying.

## Learning outcomes
API authentication, role-based Responses API input, system instructions, output extraction, summarization prompts, image input, image generation, image editing, Flask routing, frontend/backend requests, file uploads and environment-based configuration.

## Reference and acknowledgement
The initial Flask assistant learning reference was Shradha Khapra's AI_Assistant_withFlask: https://github.com/shradha-khapra/AI_Assistant_withFlask. This repository is a separately implemented and extended learning project, not the original author's work.

OpenAI API models and parameters can change. Check https://developers.openai.com/api/docs/ and confirm model access in your OpenAI project. API usage may incur charges.
