


# # import io
# # import requests
# # import pdfplumber


# # def extract_text_from_cloudinary(file_url):

# #     try:
# #         headers = {
# #             "User-Agent": "Mozilla/5.0"
# #         }

# #         response = requests.get(
# #             file_url,
# #             headers=headers
# #         )

# #         print("STATUS:", response.status_code)

# #         if response.status_code != 200:
# #             print("Failed to download PDF")
# #             return ""

# #         with pdfplumber.open(
# #             io.BytesIO(response.content)
# #         ) as pdf:

# #             full_text = ""

# #             for page in pdf.pages:
# #                 text = page.extract_text()

# #                 if text:
# #                     full_text += text + "\n"

# #             return full_text

# #     except Exception as e:
# #         print("PDF Extraction Error:", str(e))
# #         return ""


# import io
# import fitz
# import requests


# def extract_text_from_cloudinary(file_url):

#     try:

#         headers = {
#             "User-Agent": "Mozilla/5.0"
#         }

#         response = requests.get(
#             file_url,
#             headers=headers
#         )

#         print("STATUS:", response.status_code)

#         if response.status_code != 200:
#             print("Failed to download PDF")
#             return ""

#         pdf_stream = io.BytesIO(response.content)

#         doc = fitz.open(
#             stream=pdf_stream,
#             filetype="pdf"
#         )

#         full_text = ""

#         for page in doc:

#             text = page.get_text()

#             if text:
#                 full_text += text + "\n"

#         return full_text

#     except Exception as e:
#         print("PDF ERROR:", str(e))
#         return ""
    
    
    

import io
import fitz
import requests
import json


from google import genai
from django.conf import settings

from .models import AnalysisStatus


def extract_text_from_cloudinary(file_url):

    try:

        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(
            file_url,
            headers=headers
        )

        print("STATUS:", response.status_code)

        if response.status_code != 200:
            print("Failed to download PDF")
            return ""

        pdf_stream = io.BytesIO(response.content)

        doc = fitz.open(
            stream=pdf_stream,
            filetype="pdf"
        )

        full_text = ""

        for page in doc:

            text = page.get_text()

            if text:
                full_text += text + "\n"

        return full_text

    except Exception as e:

        print("PDF ERROR:", str(e))
        return ""


SYSTEM_PROMPT = """
You are an HR AI assistant.

Analyze resume text and return ONLY valid JSON.

{
  "skills_detected": [],
  "strengths": [],
  "weaknesses": [],
  "ai_summary": "",
  "fit_score": 0
}
"""


# GEMINI CONFIG
client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)


def analyse_resume(profile):

    try:

        # SET PROCESSING STATUS
        profile.analysis_status = AnalysisStatus.PROCESSING
        profile.save()

        # EXTRACT TEXT
        raw_text = extract_text_from_cloudinary(
            profile.resume.file.url
        )

        # CHECK TEXT EXISTS
        if not raw_text.strip():

            profile.mark_failed(
                "No text extracted"
            )

            return

        # SAVE RAW TEXT
        profile.raw_text = raw_text
        profile.save()

        # GEMINI AI CALL
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{SYSTEM_PROMPT}\n\n{raw_text[:8000]}"
        )

        # content = response.text

        # print("AI RESPONSE:")
        # print(content)

        # # CONVERT JSON STRING → PYTHON DICT
        # data = json.loads(content)
        content = response.text

        print("AI RESPONSE:")
        print(content)

# REMOVE MARKDOWN
        content = content.replace(
            "```json",
            ""
        ).replace(
            "```",
            ""
        ).strip()

# CONVERT JSON STRING → PYTHON DICT
        data = json.loads(content)

        # SAVE AI DATA
        profile.skills_detected = data.get(
            "skills_detected", []
        )

        profile.strengths = data.get(
            "strengths", []
        )

        profile.weaknesses = data.get(
            "weaknesses", []
        )

        profile.ai_summary = data.get(
            "ai_summary", ""
        )

        profile.fit_score = data.get(
            "fit_score", 0
        )

        # MARK SUCCESS
        profile.mark_done()

    except Exception as e:

        # MARK FAILED
        profile.mark_failed(str(e))

        print("AI ERROR:", str(e))