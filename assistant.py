"""OpenAI operations used by the Flask personal assistant."""
import base64
import os
from io import BytesIO
from openai import OpenAI


class PersonalAssistant:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is missing. Add it to your .env file.")
        self.client = OpenAI(api_key=api_key)
        self.text_model = os.getenv("OPENAI_MODEL", "gpt-5.4")
        self.image_model = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-2.5-flare")
        self.image_edit_model = os.getenv("OPENAI_IMAGE_EDIT_MODEL", "gpt-image-2.5-sunburst")

    def ans_query(self, question):
        response = self.client.responses.create(
            model=self.text_model,
            input=[
                {"role": "system", "content": "Act like a helpful, clear, and accurate personal assistant."},
                {"role": "user", "content": question},
            ],
            temperature=0.7,
            max_output_tokens=700,
        )
        return response.output_text.strip()

    def summarize_email(self, email_text):
        response = self.client.responses.create(
            model=self.text_model,
            input=[
                {"role": "system", "content": "Act like an expert email assistant. Summarize the email accurately in 2–3 concise sentences. Preserve important dates, requests, decisions, and action items. Do not invent facts."},
                {"role": "user", "content": email_text},
            ],
            temperature=0.3,
            max_output_tokens=350,
        )
        return response.output_text.strip()

    def analyze_image(self, image_bytes, mime_type, question):
        encoded = base64.b64encode(image_bytes).decode("utf-8")
        data_url = "data:" + mime_type + ";base64," + encoded
        response = self.client.responses.create(
            model=self.text_model,
            input=[{"role": "user", "content": [
                {"type": "input_text", "text": question},
                {"type": "input_image", "image_url": data_url},
            ]}],
            max_output_tokens=600,
        )
        return response.output_text.strip()

    def generate_image(self, prompt):
        result = self.client.images.generate(
            model=self.image_model, prompt=prompt, size="1024x1024"
        )
        return base64.b64decode(result.data[0].b64_json)

    def edit_image(self, image_bytes, filename, prompt):
        image_file = BytesIO(image_bytes)
        image_file.name = filename
        result = self.client.images.edit(
            model=self.image_edit_model,
            image=[image_file],
            prompt=prompt,
            size="1024x1024",
        )
        return base64.b64decode(result.data[0].b64_json)
