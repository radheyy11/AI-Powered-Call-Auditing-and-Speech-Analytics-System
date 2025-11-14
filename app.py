import streamlit as st
import requests
import json
import time
from datetime import datetime
import pandas as pd

# Optional imports for .docx and .pdf support
try:
    import docx
except ImportError:
    docx = None
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

API_URL = "http://localhost:8000"  # Update for your deployment

st.set_page_config(page_title="OTB_Call_Transcript+Audit+BlobStorage", layout="wide")
st.title("📞 OTB_Call_Transcript+Audit+BlobStorage")

# Initialize session state variables
for key, default in [
    ("workflow_step", 1),
    ("metadata", {}),
    ("metadata_saved", False),
    ("audio_file", None),
    ("transcript", ""),
    ("edited_transcript", ""),
    ("final_transcript", ""),
    ("ready_for_analysis", False),
    ("analysis", {}),
    ("direct_metadata", {}),
    ("direct_transcript", ""),
    ("direct_analysis", {}),
]:
    if key not in st.session_state:
        st.session_state[key] = default

# Mode selection
mode = st.radio("Choose Mode:", ["Full Workflow (Audio to Analysis)", "Direct Transcript Analysis"], horizontal=True)
is_full = mode == "Full Workflow (Audio to Analysis)"

# --- FULL WORKFLOW MODE ---
if is_full:
    st.header("Step 1: Enter Call Metadata")
    with st.form("metadata_form", clear_on_submit=False):
        user_name = st.text_input("User Name", value=st.session_state["metadata"].get("user_name", ""))
        agent_name = st.text_input("Agent Name", value=st.session_state["metadata"].get("agent_name", ""))
        customer_name = st.text_input("Customer Name", value=st.session_state["metadata"].get("customer_name", ""))
        call_date = st.date_input("Call Date", value=datetime.today())
        customer_phone = st.text_input("Customer Phone Number", value=st.session_state["metadata"].get("customer_phone", ""))
        call_id = st.text_input("Call ID", value=st.session_state["metadata"].get("call_id", ""))
        meta_submit = st.form_submit_button("Save Metadata")
    if meta_submit:
        if all([user_name.strip(), agent_name.strip(), customer_name.strip(), customer_phone.strip(), call_id.strip()]):
            st.session_state["metadata"] = {
                "user_name": user_name.strip(),
                "agent_name": agent_name.strip(),
                "customer_name": customer_name.strip(),
                "call_date": str(call_date),
                "customer_phone": customer_phone.strip(),
                "call_id": call_id.strip()
            }
            st.session_state["metadata_saved"] = True
            st.success("Metadata saved. Proceed to audio upload.")
            st.session_state["workflow_step"] = max(st.session_state["workflow_step"], 2)
        else:
            st.error("Please fill in all metadata fields.")

    st.divider()
    st.header("Step 2: Audio Upload & Transcription")
    if not st.session_state["metadata_saved"]:
        st.info("Please save metadata first to enable audio upload.")
        st.file_uploader("Upload Audio (.wav, .mp3, .flac)", type=["wav", "mp3", "flac"], disabled=True)
    else:
        audio_file = st.file_uploader("Upload Audio (.wav, .mp3, .flac)", type=["wav", "mp3", "flac"])
        if audio_file:
            st.session_state["audio_file"] = audio_file
            if st.button("Transcribe Audio"):
                with st.spinner("Transcribing..."):
                    try:
                        files = {"audio": audio_file}
                        resp = requests.post(f"{API_URL}/transcribe/", files=files)
                        if resp.status_code == 200:
                            transcript = resp.json()["transcript"]
                            # Simulate loading delay
                            st.session_state["transcript"] = ""
                            st.session_state["edited_transcript"] = ""
                            st.session_state["workflow_step"] = max(st.session_state["workflow_step"], 3)
                            for _ in range(3):
                                time.sleep(0.5)
                                st.session_state["transcript"] += "."
                            st.session_state["transcript"] = transcript
                            st.session_state["edited_transcript"] = transcript
                            st.success("Transcription complete. Proceed to review and edit.")
                        else:
                            st.error("Transcription failed.")
                    except Exception as e:
                        st.error(f"Transcription error: {e}")

    st.divider()
    st.header("Step 3: Review and Edit Transcript")
    if st.session_state["workflow_step"] < 3:
        st.info("Please transcribe audio first.")
    else:
        with st.spinner("Loading transcript..."):
            time.sleep(2)
        edited = st.text_area("Edit Transcript", value=st.session_state["edited_transcript"], height=300)
        if st.button("Save Edited Transcript"):
            st.session_state["edited_transcript"] = edited
            st.session_state["final_transcript"] = edited
            st.session_state["workflow_step"] = max(st.session_state["workflow_step"], 4)
            st.success("Transcript saved. Proceed to final confirmation.")

    st.divider()
    st.header("Step 4: Final Transcript Confirmation")
    if st.session_state["workflow_step"] < 4:
        st.info("Please save your edited transcript first.")
    else:
        st.text_area("Final Transcript", value=st.session_state["final_transcript"], height=300, disabled=True)
        if st.button("Ready for Analysis"):
            st.session_state["ready_for_analysis"] = True
            st.session_state["workflow_step"] = max(st.session_state["workflow_step"], 5)
            st.success("Ready for analysis. Proceed to scoring.")

    st.divider()
    st.header("Step 5: Analyze and Score Call")
    if st.session_state["workflow_step"] < 5 or not st.session_state["ready_for_analysis"]:
        st.info("Mark transcript as ready for analysis first.")
    else:
        if st.button("Analyze Transcript"):
            with st.spinner("Analyzing transcript..."):
                try:
                    data = {
                        "transcript": st.session_state["final_transcript"],
                        "metadata": json.dumps(st.session_state["metadata"])
                    }
                    resp = requests.post(f"{API_URL}/analyze/", data=data)
                    if resp.status_code == 200:
                        analysis = resp.json()
                        time.sleep(2)
                        st.session_state["analysis"] = analysis
                        st.session_state["workflow_step"] = max(st.session_state["workflow_step"], 6)
                        st.success("Analysis complete! Proceed to download results.")
                    else:
                        st.error("Analysis failed.")
                except Exception as e:
                    st.error(f"Analysis error: {e}")

    st.divider()
    st.header("Step 6: Download Results")
    if st.session_state["workflow_step"] < 6 or not st.session_state["analysis"]:
        st.info("No analysis available yet.")
    else:
        analysis = st.session_state["analysis"]
        st.subheader("Call Summary")
        st.write(analysis.get("call_summary", ""))
        tabs = st.tabs(["Compliance", "Business Process", "Customer Experience"])
        with tabs[0]:
            st.dataframe(pd.DataFrame(analysis.get("compliance_attributes", [])))
        with tabs[1]:
            st.dataframe(pd.DataFrame(analysis.get("business_process_attributes", [])))
        with tabs[2]:
            st.dataframe(pd.DataFrame(analysis.get("customer_experience_attributes", [])))
        st.subheader("Overall")
        st.json(analysis.get("totals", {}))
        st.download_button(
            "Download JSON",
            json.dumps(analysis, indent=2),
            f"qa_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            "application/json"
        )
        st.download_button(
            "Download Transcript",
            st.session_state["final_transcript"],
            f"transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            "text/plain"
        )

# --- DIRECT TRANSCRIPT ANALYSIS MODE ---
else:
    st.header("Direct Transcript Analysis")
    file = st.file_uploader("Upload Transcript (.txt, .docx, .pdf)", type=["txt", "docx", "pdf"])
    transcript_text = ""
    if file:
        try:
            if file.type == "text/plain":
                transcript_text = file.read().decode("utf-8")
            elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                if docx is None:
                    st.error("python-docx not installed.")
                else:
                    doc = docx.Document(file)
                    transcript_text = "\n".join([p.text for p in doc.paragraphs])
            elif file.type == "application/pdf":
                if PyPDF2 is None:
                    st.error("PyPDF2 not installed.")
                else:
                    pdf_reader = PyPDF2.PdfReader(file)
                    transcript_text = ""
                    for page in pdf_reader.pages:
                        transcript_text += page.extract_text() + "\n"
            else:
                st.error("Unsupported file type.")
            if transcript_text:
                st.success(f"Loaded transcript ({len(transcript_text)} characters).")
                st.text_area("Transcript Preview", transcript_text, height=300, disabled=True)
                has_timestamps = "[" in transcript_text and "]" in transcript_text
                has_speaker_labels = "SPEAKER_" in transcript_text.upper()
                prompt_type = "timestamp" if has_timestamps and not has_speaker_labels else "speaker_labeled"
                with st.form("direct_metadata_form"):
                   user_name = st.text_input("User Name", value=st.session_state.get("direct_metadata", {}).get("user_name", ""))
                   agent_name = st.text_input("Agent Name", value=st.session_state.get("direct_metadata", {}).get("agent_name", ""))
                   customer_name = st.text_input("Customer Name", value=st.session_state.get("direct_metadata", {}).get("customer_name", ""))
                   call_date = st.date_input("Call Date", value=datetime.today())
                   customer_phone = st.text_input("Customer Phone Number", value=st.session_state.get("direct_metadata", {}).get("customer_phone", ""))
                   call_id = st.text_input("Call ID", value=st.session_state.get("direct_metadata", {}).get("call_id", ""))
                   notes = st.text_area("Notes (optional)", value=st.session_state.get("direct_metadata", {}).get("notes", ""))
                   direct_submit = st.form_submit_button("Save Metadata")

                if direct_submit:
                  if all([user_name.strip(), agent_name.strip(), customer_name.strip(), customer_phone.strip(), call_id.strip()]):
                      st.session_state["direct_metadata"] = {
                          "user_name": user_name.strip(),
                          "agent_name": agent_name.strip(),
                          "customer_name": customer_name.strip(),
                          "call_date": str(call_date),
                          "customer_phone": customer_phone.strip(),
                          "call_id": call_id.strip(),
                          "notes": notes.strip(),
                          "prompt_type": prompt_type,
                          "filename": file.name
                      }
                      st.success("Metadata saved.")
                  else:
                      st.error("Please fill in all required metadata fields.")

                if st.button("Analyze Transcript"):
                    if not st.session_state["direct_metadata"].get("call_id"):
                        st.error("Please enter and save metadata before analyzing.")
                    else:
                        with st.spinner("Analyzing transcript..."):
                            try:
                                endpoint = "/analyze_direct/" if prompt_type == "timestamp" else "/analyze/"
                                data = {
                                    "transcript": transcript_text,
                                    "metadata": json.dumps(st.session_state["direct_metadata"]),
                                    "prompt_type": prompt_type
                                }
                                time.sleep(2)
                                resp = requests.post(f"{API_URL}{endpoint}", data=data)
                                if resp.status_code == 200:
                                    analysis = resp.json()
                                    st.session_state["direct_analysis"] = analysis
                                    st.success("Analysis complete!")
                                else:
                                    st.error(f"Analysis failed: {resp.status_code}")
                            except Exception as e:
                                st.error(f"Error: {e}")
                if st.session_state["direct_analysis"]:
                    analysis = st.session_state["direct_analysis"]
                    st.subheader("Call Summary")
                    st.write(analysis.get("call_summary", ""))
                    tabs = st.tabs(["Compliance", "Business Process", "Customer Experience"])
                    with tabs[0]:
                        st.dataframe(pd.DataFrame(analysis.get("compliance_attributes", [])))
                    with tabs[1]:
                        st.dataframe(pd.DataFrame(analysis.get("business_process_attributes", [])))
                    with tabs[2]:
                        st.dataframe(pd.DataFrame(analysis.get("customer_experience_attributes", [])))
                    st.subheader("Overall")
                    st.json(analysis.get("totals", {}))
                    st.download_button(
                        "Download JSON",
                        json.dumps(analysis, indent=2),
                        f"qa_direct_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        "application/json"
                    )
        except Exception as e:
            st.error(f"Error: {e}")
