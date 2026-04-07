from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_text(text: str) -> List[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,          # 🔥 smaller = better retrieval
        chunk_overlap=150,       # 🔥 preserves context
        separators=["\n\n", "\n", ". ", " "],
    )
    return splitter.split_text(text)