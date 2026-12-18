# Clinic FAQ Assistant: a small RAG chatbot

A small project that answers customer questions from a business's own documents, and says "I don't know" when the answer is not in them.

## The problem

Small businesses cannot always answer the phone, and callers who do not get an answer rarely wait. Many of those calls are simple questions: opening hours, how to book, cancellation rules, what to bring, whether insurance is accepted. When nobody answers, the customer often goes to a competitor.

## What the research says

I read published call-handling research and surveys. Most of it comes from companies that sell phone or call-answering services, so treat the numbers as indicators, not exact truths. The figures also disagree with each other in places, which is why I list the source next to each one.

- A 2026 benchmark by Invoca (about 70 million calls) found that around 44% of business calls never reach a person.
- A 2025 CallRail survey of 1,000 US consumers found that 78% had taken their business elsewhere after failing to reach a company by phone, and 82% said they would call a competitor if nobody answered.
- Callers who reach voicemail often do not leave a message. YouGov found only 6% say they would leave one, Quo's data shows roughly 15 to 16% actually do, and Invoca platform data shows fewer than 3%. Surveys tend to overstate it. In CallRail's survey, 42% say they leave a voicemail, but observed behavior is much lower.
- Quo's analysis of more than 16 million calls found that about 69% of missed business calls get no callback within 48 hours.
- A Moneypenny report found that 69% of callers who reached voicemail hung up without leaving a message, and that small and micro businesses are about three times more likely to rely on voicemail than large ones.

The pattern is the same everywhere: a missed call often means a lost customer, and slow replies make it worse.

## The solution

A simple assistant that answers common questions instantly, at any hour, using only the business's own information. It uses RAG (retrieval-augmented generation) so that answers come from real documents instead of the model's guesses. If the answer is not in the documents, it says so and points the customer to the front desk.

This demo uses a made-up neighborhood dental clinic and general logistics questions only. It does not give medical advice.
Screenshot 2026-12-18 012534.png

## How it works

1. The notes in the `docs` folder are split into small pieces (one per paragraph).
2. Each piece is turned into numbers (TF-IDF, using short character patterns so "park" matches "parking").
3. When a question comes in, the bot finds the 3 most similar pieces.
4. Those pieces are sent to an LLM (Gemini) with an instruction to answer only from them.
5. Without an API key, the bot shows the matching notes instead of a written answer.

## Run it

1. Install the tools: `pip install gradio scikit-learn google-genai`
2. (Optional) Get a free key at Google AI Studio and set it: `set GEMINI_API_KEY=your-key` (Windows) or `export GEMINI_API_KEY=your-key` (Mac/Linux)
3. Start the app: `python rag_chatbot.py`
4. Open the address shown in the terminal and ask questions.

Never commit your API key to GitHub.

## Try these questions

- When are you open?
- What if I need to cancel?
- What should I bring on my first visit?
- Do you offer braces? (not in the notes, so it should say it doesn't know)

## Limitations (honest)

- Retrieval is keyword and pattern based, not meaning based. A question worded very differently from the notes can be missed.
- The notes are a small, made-up example. A real business would need to keep them up to date.
- With no key, the bot may show loosely related notes for unrelated questions. With the LLM step on, it should say it doesn't have the information.
- It does not book appointments or handle phone calls.

## Next steps

- Use embeddings for meaning-based search.
- Add a confidence check and a handoff to a human.
- Add a test set of questions with expected answers and measure accuracy.
- Add voice input and output.

## Sources

- Invoca benchmark, summarized at https://www.justcall.io/blog/missed-call-statistics.html
- CallRail consumer survey, 2025: https://www.callrail.com/blog/missed-calls-cost-businesses-more-than-ever
- Quo callback statistics (16M+ calls): https://www.quo.com/blog/small-business-callback-statistics/
- Quo voicemail data: https://www.quo.com/blog/why-callers-dont-leave-voicemail/
- Moneypenny small business call report: https://moneypenny.com/us/resources/news/small-business-call-report/
- Invoca voicemail data, summarized at https://zadarma.com/en/blog/missed-calls-cost-research/
