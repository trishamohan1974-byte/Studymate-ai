documents = []

def add_documents(text):
    chunks = text.split("\n")
    for chunk in chunks:
        chunk = chunk.strip()
        if chunk:
            documents.append(chunk)


def search(query):
    query_words = query.lower().split()
    results = []

    for doc in documents:
        doc_lower = doc.lower()

        # Count how many words match
        score = sum(1 for word in query_words if word in doc_lower)

        if score > 0:
            results.append((score, doc))

    # Sort by best match
    results.sort(reverse=True, key=lambda x: x[0])

    # Return only text
    return [doc for score, doc in results[:5]]