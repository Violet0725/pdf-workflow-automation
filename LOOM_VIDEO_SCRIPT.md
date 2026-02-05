# Loom Video Script — AI Software Engineer Application

**Target length:** 2–5 minutes  
**Format:** Screen + camera. Focus on **how** and **why** you built it; keep the demo short. Highlight tech stack, connections, and AI components.

---

## Application reminders

- We want to see **what you built** and **how and why**—not a long product demo.
- Highlight **HOW**: tech stack, how you connected things.
- Focus on the **AI components** (the GPT-4o pipeline in the product).
- **The employer already knows you used AI to build this.** They want to hear **how** you used AI in your process: what tools, what you had AI do vs what you did yourself, how you directed and iterated.
- Simple workflow they like: *"When X happens in application Y, do something with AI, and output in application Z."*

---

## Section 1 — Intro + why (0:00 – 0:50)

**SHOW:** Camera on (and/or a calm screen like your README).

**SAY:**
- "Hi, I'm [name]. I'm applying for the AI Software Engineer role. I built a small workflow to show how I use AI to automate something I actually needed—and I used AI tools to build it, which I'll get into."
- "I chose this because I was drowning in research papers—I wanted a system that would read them for me and put the results somewhere I could search and share."
- "So the workflow is: when a new PDF shows up in a Google Drive folder, the system extracts the text, runs it through GPT-4o for a summary and key terms and a tweet thread, then posts to Slack and creates a row in a Notion database. So: X is a new PDF in Drive, Y is Drive, the AI step is OpenAI, and Z is Slack plus Notion."

---

## Section 2 — Tech stack + how you connected things (0:50 – 1:30)

**SHOW:** Project in Cursor/editor. File tree or explorer: `main.py`, `config.py`, `auth/`, `services/`. Do **not** open `.env`. You can show `config.py` with variable names only.

**SAY:**
- "Tech stack is Python. I use the Google Drive API to poll a folder and download PDFs, PyPDF2 to extract text, then the OpenAI API with GPT-4o. The AI returns structured JSON—summary, key terms, tweet thread—and that gets sent to Slack and Notion via their APIs."
- "All connections are driven by env vars. The flow lives in main.py: poll for new files, for each one download, extract, call the AI, then Slack and Notion and history."
- [Optional: point at `auth/` and `services/`] "Each integration has its own module so the pipeline is easy to follow and change."

---

## Section 3 — How I used AI to build this (1:30 – 2:30)

**SHOW:** Same project view, or Cursor/editor. You can keep the file tree or briefly open one of the `auth/` or `services/` files that was scaffolded.

**SAY:**
- "You know I used AI to build this—here’s how I used it."
- "I used Cursor for most of the coding. I had it scaffold the boring parts: the auth modules for Drive, Slack, Notion, OpenAI—client setup, env loading, error handling. So I didn’t spend time on boilerplate and API docs."
- "What I did myself was the design: the pipeline flow, the decision to use strict JSON from the model, and the system prompt. I wrote and iterated on the prompt so the output shape matched what Notion and Slack need—summary, key terms, tweet thread—and I had the AI generate the code that calls the API and parses the response. I also added the history tracker so we don’t reprocess the same file; that logic was mine."
- "So in short: AI did the scaffolding and wiring, I did the structure and the prompt and made sure the AI output plugged in cleanly. I reviewed and tweaked the generated code rather than pasting it blindly."
- [Optional] "If something broke, I’d describe the error or the desired behavior and let Cursor suggest a fix, then I’d sanity-check the change. That’s how I used AI as a leverage tool without losing control of the design."

---

## Section 4 — AI components in the product (2:30 – 3:15)

**SHOW:** `services/ai_processor.py` open. Scroll to the **system prompt** first, then to the **`response_format={"type": "json_object"}`** (or equivalent) and the **parsing** (e.g. `DocumentAnalysis.from_json()`). Optionally open `notion_creator.py` and show how those fields map to Notion properties.

**SAY:**
- "The AI part of the product is in ai_processor. I put most of my effort here—the rest is wiring."
- "One system prompt defines what I want back: executive summary, key terms, three-tweet thread. All in strict JSON. I use response_format json_object so the model returns parseable JSON; then I parse it into a dataclass and pass that to Slack and Notion."
- [Point at the prompt] "This is where I control the shape and quality. This part I wrote and iterated on myself."
- [Point at response_format / parsing] "This makes it plug into Notion without parsing errors."
- [If you show notion_creator] "Those same fields map straight onto the Notion columns. One source of truth from the model, then two outputs."

---

## Section 5 — Short demo (3:15 – 4:00)

**SHOW (in order):**

1. **Drive** — Open the folder the app monitors. Drop or upload one PDF.
2. **Terminal** — Show the script running (`python main.py` or `python main.py --once`). Let the log scroll briefly: "Processing [filename]", then "Successfully processed" (or similar).
3. **Slack** — Switch to the channel; point at the new message (summary, key terms, link).
4. **Notion** — Open the database; show the new page (same doc, summary, key terms, tweet thread).

**SAY:**
- "Quick demo. I'll drop a PDF into the Drive folder."
- [Switch to terminal] "The script picks it up, extracts text, sends it to GPT-4o, then posts to Slack and creates a Notion page. There it goes."
- [Switch to Slack] "Here's the Slack message."
- [Switch to Notion] "And here's the Notion page with the full summary and tweet thread. So that's the full loop."

---

## Section 6 — Wrap (4:00 – 4:30)

**SHOW:** Back to camera, or camera + project/README.

**SAY:**
- "So that's the workflow and how I built it: new PDF in Drive, extract text, GPT-4o, then Slack and Notion. I used AI to scaffold the connections and focused my own effort on the system prompt and strict JSON so the output plugs straight in. Happy to go deeper on the build process or the product. Thanks for watching."

---

## One-to-one summary

| Time       | Section              | SHOW | SAY (in short) |
|------------|----------------------|------|-----------------|
| 0:00–0:50 | Intro + why          | Camera | Who you are, why you built it, X→Y→AI→Z; mention you used AI to build it |
| 0:50–1:30 | Tech + connections   | Project structure, main.py, config | Stack; env vars; flow in main; modular auth/services |
| 1:30–2:30 | **How I used AI to build this** | Project / Cursor | Tools (Cursor); AI did: scaffold auth, API wiring, boilerplate; I did: pipeline design, prompt, JSON shape, history logic; I reviewed/tweaked generated code |
| 2:30–3:15 | AI components (product) | ai_processor.py (prompt, JSON, parsing); optionally notion_creator | System prompt; strict JSON; dataclass → Slack/Notion; I wrote/iterated the prompt |
| 3:15–4:00 | Short demo           | Drive → terminal → Slack → Notion | One PDF through the pipeline; show Slack and Notion result |
| 4:00–4:30 | Wrap                 | Camera | Recap workflow + how you used AI (scaffold + prompt focus) + thanks |

---

## Before you record

- [ ] Loom: **screen + camera** both on.
- [ ] **0:00** — Camera on; know your intro and the one-sentence X→Y→AI→Z; mention you used AI to build it.
- [ ] **0:50** — Editor open on project; file tree or `main.py` / `config.py` ready. Do **not** show `.env` contents.
- [ ] **1:30** — Know your "how I used AI" points: Cursor, scaffolded auth/wiring, you did prompt + structure + history, you reviewed code.
- [ ] **2:30** — `services/ai_processor.py` open; be ready to scroll to system prompt, `response_format`, and parsing. Optionally `notion_creator.py`.
- [ ] **3:15** — Drive folder open; terminal with script running (or ready to run `python main.py --once`); Slack and Notion open in another tab.
- [ ] Keep demo under ~1 minute—enough to prove it works, then wrap.
