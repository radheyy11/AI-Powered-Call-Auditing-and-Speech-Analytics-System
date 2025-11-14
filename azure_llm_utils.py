import os
from openai import AzureOpenAI
from dotenv import load_dotenv
import json

load_dotenv()

client = AzureOpenAI(
    api_version="2024-12-01-preview",
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
)

DEPLOYMENT_NAME = "gpt-4o-mini"

def load_prompt(prompt_file):
    with open(prompt_file, "r", encoding="utf-8") as f:
        return f.read()

def analyze_transcript(transcript: str, metadata: dict) -> dict:
    prompt = load_prompt("prompts/speaker_scoring_prompt.txt")
    prompt = prompt.replace("[PASTE_RAW_TRANSCRIPT_HERE]", transcript)
    try:
        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=4096,
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        return {"error": str(e)}

def analyze_timestamp_transcript(transcript: str, metadata: dict) -> dict:
    prompt = load_prompt("prompts/timestamp_scoring_prompt.txt")
    prompt = prompt.replace("[PASTE_TIMESTAMP_TRANSCRIPT_HERE]", transcript)
    try:
        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=4096,
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        return {"error": str(e)}
