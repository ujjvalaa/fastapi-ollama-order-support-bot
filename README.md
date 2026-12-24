# 🛍️ Order Support Bot

A customer support chatbot for an online store that looks up real order statuses in a database. The AI model runs on your own computer with [Ollama](https://ollama.com), so there are no API keys and no usage fees.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-llama3.2-000000?logo=ollama&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

## ✨ Features

- **Order lookup:** the model calls a Python function that reads the order's status from SQLite.
- **Guard against made-up order numbers:** an order is only looked up if its number appears in the customer's message.
- **Live replies:** the answer appears piece by piece as the model writes it.
- **Ticket sorting:** each message is labelled `late_delivery`, `broken_item`, `billing` or `other`, and marked urgent or not. The label is printed in the server's terminal.

## 🧠 How it works

```mermaid
flowchart LR
    A[Customer] --> B[Streamlit chat page]
    B -->|POST /chat| C[FastAPI server]
    C <-->|tool call and reply| D[Ollama: llama3.2]
    C <-->|order status| E[(SQLite: orders.db)]
```

1. The chat page sends the customer's message to the FastAPI server.
2. The server asks the model whether it needs to look up an order.
3. If it does, the server reads the status from the database and gives it to the model.
4. The server labels the message, then streams the model's reply back to the page.

## 🚀 Getting started

You need [Python](https://www.python.org/downloads/) and [Ollama](https://ollama.com/download) installed, with Ollama running.

**1. Download the project and the model**

```bash
git clone https://github.com/ujjvalaa/fastapi-ollama-order-support-bot.git
cd fastapi-ollama-order-support-bot
ollama pull llama3.2
```

**2. Create a virtual environment**

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install the packages and create the sample orders**

```bash
pip install -r requirements.txt
python seed.py
```

**4. Start the server**

```bash
uvicorn main:app --reload
```

**5. Start the chat page**

Open a second terminal in the project folder, activate the virtual environment again, then run:

```bash
streamlit run chat_app.py
```

The chat opens at <http://localhost:8501>.

## 💬 Try it

The sample orders are numbered 4501 to 4600. Try asking:

- `Where is order 4521?`
- `Where is my order?`
- `My mug arrived broken and I need help today`

To chat in the terminal instead of the browser, run `python test_stream.py` while the server is running.

## 🔌 API

| Method | Path | Body | Response |
| --- | --- | --- | --- |
| `POST` | `/chat` | `{"message": "Where is order 4521?"}` | Plain text, streamed |

FastAPI also creates a test page for the API at <http://localhost:8000/docs>.

## 📁 Project structure

| File | What it does |
| --- | --- |
| `main.py` | FastAPI server: model calls, order lookup and ticket sorting |
| `chat_app.py` | Streamlit chat page |
| `seed.py` | Creates `orders.db` with 100 sample orders |
| `test_stream.py` | Chat client for the terminal |
| `requirements.txt` | Python packages the project needs |

## 📚 What I learned building this

I built this project to learn how AI apps work. These are the main ideas, in plain English.

| Topic | What it means | In this project |
| --- | --- | --- |
| **System instructions** | Rules you give the model before it reads the customer's message. | The bot is told to be polite, reply in two sentences and never guess. |
| **Structured JSON output** | Making the model answer in a fixed format that code can read, instead of free text. | `classify()` asks for a `topic` and an `urgent` value. |
| **Validation** | Checking that data has the right shape before using it. | Pydantic checks the model's JSON against the `Ticket` class. If it doesn't fit, `classify()` returns `None` instead of crashing. |
| **Tool calling** | The model asks for a function to be run, and your code runs it. | The model asks for `get_order_status`, and Python reads the status from SQLite. |
| **Streaming** | Sending the answer in pieces as it is written, so the customer isn't left waiting. | `stream_model()` passes each piece on to the chat page. |
| **Guardrails** | Checks in your code that limit what the model can do, even when it makes a mistake. | An order is only looked up if its number is in the customer's message. |

Two more topics I studied that are not in the code yet:

- **Few-shot examples:** showing the model a few sample questions with the right answers, so it copies the pattern. I tried this, but the final version uses clear written rules instead.
- **Evaluation (eval):** running a set of test messages with known correct answers and counting how many the bot gets right. This is my next step.

**Validation, guardrail or eval?** Validation asks "is the data in the right shape?" A guardrail asks "is this action allowed?" An eval asks "how often is the bot right?" For example, `{"topic": "billing", "urgent": false}` passes validation even if the customer was really asking about a late delivery. An eval is how you would catch that.

## 📝 Current limits

- Each message is answered on its own. The bot does not remember earlier messages.
- The orders are random sample data, and there is no customer login.
