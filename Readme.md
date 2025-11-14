README.md (Usage Overview)
1. Install requirements: pip install -r requirements.txt
2. Start backend: uvicorn backend.api:app --reload
3. Start frontend: streamlit run frontend/app.py
4. Use the UI to select your workflow mode and follow the guided steps.
5. All results are saved in output folders and Azure Blob Storage.
6. Download analysis results as JSON; Excel/PDF options can be added as needed.

# Project Structure #
project_root/
│
├── frontend/
│   └── frontend/
|        |
|        └── app.py
|
├── backend/
│   └── api.py
├── prompts/
│   ├── speaker_scoring_prompt.txt
│   └── timestamp_scoring_prompt.txt
├── utils/
│   ├── azure_llm_utils.py
│   ├── azure_speech_utils.py
│   ├── storage_utils.py
│   └── db_utils.py
├── output/
│   └── (generated reports and transcripts)
├── requirements.txt
├── .env
└── README.md


