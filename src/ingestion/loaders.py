
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader


PROJECT_FOLDER = Path(__file__).resolve().parents[2]

DATA_FOLDER = PROJECT_FOLDER / "data" / "rag_documents"

print("Loading documents from:", DATA_FOLDER)
def load_documents():

    documents = []
   
    folders = {
        "policy": DATA_FOLDER / "policies",
        "sop": DATA_FOLDER / "sops",
        "historical_claim": DATA_FOLDER / "historical_claims"
    }

    for source_type, folder in folders.items():

        for file_path in folder.glob("*.pdf"):
            print(f"Loading document: {file_path}")
            loader = PyPDFLoader(str(file_path))
            pages = loader.load()

            for page in pages:

                page.metadata["source_type"] = source_type
                page.metadata["source"] = file_path.name

            documents.extend(pages)

    return documents

