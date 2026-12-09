
import re


def normalize_documents(documents):

    cleaned_documents = []

    for doc in documents:

        text = doc.page_content

        # Replace multiple spaces with a single space
        text = re.sub(r"[ \t]+", " ", text)

        # Remove unnecessary blank lines
        text = re.sub(r"\n+", "\n", text)

        # Remove leading and trailing spaces
        text = text.strip()

        if text:

            doc.page_content = text
            cleaned_documents.append(doc)

    return cleaned_documents
