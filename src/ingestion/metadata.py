
import json
from pathlib import Path

METADATA_FOLDER = Path(__file__).resolve().parents[2] / "data" / "metadata"

def validate_metadata(documents):
    with open(METADATA_FOLDER / "document_metadata.json", "r", encoding="utf-8") as file:
        metadata_list = json.load(file)

    valid_documents = []

    for doc in documents:
        filename = Path(doc.metadata["source"]).name

        for metadata in metadata_list:
            if Path(metadata["file_pdf"]).name == filename:
                doc.metadata.update(metadata)
                valid_documents.append(doc)
                break

    return valid_documents
