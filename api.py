from fastapi import FastAPI, UploadFile, Form, File
from fastapi.middleware.cors import CORSMiddleware
from utils.azure_llm_utils import analyze_transcript, analyze_timestamp_transcript
from utils.azure_speech_utils import transcribe_audio_with_diarization
from utils.storage_utils import save_to_blob, get_blob_content
from utils.db_utils import insert_metadata, get_metadata
import json
import tempfile
import shutil

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/transcribe/")
async def transcribe(audio: UploadFile):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        shutil.copyfileobj(audio.file, tmp)
        tmp_path = tmp.name
    transcript = transcribe_audio_with_diarization(tmp_path)
    return {"transcript": transcript}

@app.post("/analyze/")
async def analyze(
    transcript: str = Form(...),
    metadata: str = Form(...)
):
    metadata_dict = json.loads(metadata)
    analysis = analyze_transcript(transcript, metadata_dict)
    call_id = metadata_dict.get("call_id", "unknown")
    save_to_blob(f"{call_id}/analysis.json", json.dumps(analysis))
    insert_metadata(call_id, metadata_dict)
    return analysis

@app.post("/analyze_direct/")
async def analyze_direct(
    transcript: str = Form(...),
    prompt_type: str = Form(...),
    metadata: str = Form(...)
):
    metadata_dict = json.loads(metadata)
    if prompt_type == "timestamp":
        analysis = analyze_timestamp_transcript(transcript, metadata_dict)
    else:
        analysis = analyze_transcript(transcript, metadata_dict)
    call_id = metadata_dict.get("call_id", "unknown")
    save_to_blob(f"{call_id}/direct_analysis.json", json.dumps(analysis))
    insert_metadata(call_id, metadata_dict)
    return analysis

@app.get("/analysis/{call_id}")
async def get_analysis(call_id: str):
    content = get_blob_content(f"{call_id}/analysis.json")
    return json.loads(content)

@app.get("/metadata/{call_id}")
async def get_call_metadata(call_id: str):
    return get_metadata(call_id)

@app.get("/")
async def read_root():
    return {"message": "Health Insurance Call QA API is running."}

