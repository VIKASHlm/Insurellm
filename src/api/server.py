from fastapi import FastAPI, UploadFile, File, Form
import uuid

from src.config import RAW_POLICIES_DIR
from src.ingestion.parsers import parse_pdf_text_only
from src.ingestion.chunking import chunk_text
from src.storage.vectorstore import get_vectorstore

from src.extraction.policy_fact_extractor import extract_policy_facts
from src.comparison.policy_comparator import compare_policies
from src.llm.frontier_llm import get_llm

print("🚀 LOADING INSURANCE POLICY SERVER")

app = FastAPI()
@app.get("/")
def health_check():
    return {"status": "ok"}

# ================================
# INGEST ENDPOINT
# ================================
@app.post("/ingest")
async def ingest(
    file: UploadFile = File(...),
    collection_name: str = Form("default"),
    doc_type: str = Form(...)
):
    doc_id = str(uuid.uuid4())
    path = RAW_POLICIES_DIR / f"{doc_id}_{file.filename}"

    with open(path, "wb") as f:
        f.write(await file.read())

    text = parse_pdf_text_only(str(path))
    chunks = chunk_text(text)

    vectordb = get_vectorstore(collection_name)

    metadatas = [
        {
            "doc_id": doc_id,
            "doc_type": doc_type
        }
        for _ in chunks
    ]

    vectordb.add_texts(chunks, metadatas=metadatas)

    return {
        "doc_id": doc_id,
        "message": f"{doc_type} policy ingested successfully"
    }


# ================================
# COMPARE ENDPOINT
# ================================
@app.post("/compare")
async def compare(
    old_doc_id: str = Form(...),
    new_doc_id: str = Form(...),
    collection_name: str = Form("default")
):
    vectordb = get_vectorstore(collection_name)
    llm = get_llm()

    # Extract facts
    old_summary = extract_policy_facts(
        vectordb=vectordb,
        llm=llm,
        doc_id=old_doc_id
    )

    new_summary = extract_policy_facts(
        vectordb=vectordb,
        llm=llm,
        doc_id=new_doc_id
    )

    # Compare policies
    report = compare_policies(
        llm,
        old_summary,
        new_summary
    )

    return {
        "old_policy": old_summary,
        "new_policy": new_summary,
        "analysis": report
    }