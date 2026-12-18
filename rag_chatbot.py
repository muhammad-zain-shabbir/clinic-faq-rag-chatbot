"""
Tiny RAG chatbot: a clinic FAQ assistant.
Flow: question -> find the best matching notes -> give them to the AI -> answer.
Works WITHOUT an API key (it shows the notes it found).
Add a free Gemini key and it writes proper answers.
"""
import os
import glob

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---- Settings you can change ---------------------------------------------
DOCS_FOLDER = "docs"            # folder with your .txt notes
TOP_K = 3                       # how many notes to look up per question
MIN_SCORE = 0.12                # ignore notes that match too weakly
MODEL_NAME = "gemini-2.5-flash" # if it stops working, check Google AI Studio
                                # for the current model name and paste it here
BUSINESS = "a small neighborhood dental clinic"   # change this if you swap the notes
# ---------------------------------------------------------------------------


def load_chunks(folder):
    """Read every .txt file and cut it into small pieces (one per paragraph)."""
    chunks = []
    for path in sorted(glob.glob(os.path.join(folder, "*.txt"))):
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        for piece in text.split("\n\n"):
            piece = piece.strip()
            if piece:
                chunks.append(piece)
    return chunks


CHUNKS = load_chunks(DOCS_FOLDER)
# Character pieces (3 to 5 letters) let "park" match "parking" and "cancel" match "cancelling".
VECTORIZER = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
MATRIX = VECTORIZER.fit_transform(CHUNKS)   # turn every chunk into numbers


def retrieve(question, k=TOP_K):
    """Find the k chunks most similar to the question."""
    q_vec = VECTORIZER.transform([question])
    scores = cosine_similarity(q_vec, MATRIX).flatten()
    best = scores.argsort()[::-1][:k]
    return [(int(i), CHUNKS[i], float(scores[i])) for i in best if scores[i] >= MIN_SCORE]


def ask_llm(question, found):
    """Send the question plus the found notes to Gemini."""
    from google import genai
    from google.genai import types

    notes = "\n\n".join("[%d] %s" % (i + 1, text) for i, (_, text, _) in enumerate(found))
    prompt = (
        "You are a friendly assistant for %s.\n"
        "Answer the question using ONLY the notes below.\n"
        "If the answer is not in the notes, say you do not have that information and suggest calling the front desk during opening hours.\n"
        "Keep the answer short and clear.\n\n"
        "NOTES:\n%s\n\nQUESTION: %s" % (BUSINESS, notes, question)
    )
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.2),
    )
    return response.text


def answer(message, history=None):
    found = retrieve(message)
    if not found:
        return "I don't have that information. Please call the front desk during opening hours."

    if not os.environ.get("GEMINI_API_KEY"):
        lines = ["(No API key set, so here are the notes I found:)", ""]
        for n, (_, text, score) in enumerate(found, 1):
            lines.append("%d. %s" % (n, text))
        return "\n\n".join(lines)

    try:
        reply = ask_llm(message, found)
    except Exception as e:
        return "The AI step failed: %s\n\nNotes I found:\n\n%s" % (
            e, "\n\n".join(t for _, t, _ in found))
    return reply + "\n\n(Based on notes: %s)" % ", ".join(str(i + 1) for i, _, _ in found)


if __name__ == "__main__":
    import gradio as gr
    print("Loaded %d chunks from '%s'" % (len(CHUNKS), DOCS_FOLDER))
    gr.ChatInterface(fn=answer, title="Clinic FAQ Assistant (RAG demo)").launch()
