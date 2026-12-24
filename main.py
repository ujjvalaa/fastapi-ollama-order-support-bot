import json
import sqlite3
from contextlib import closing
from typing import Literal

import httpx
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ValidationError

app = FastAPI()
URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"
DB = "orders.db"

class Message(BaseModel):
    role: Literal["user", "assistant"]   # a customer can't sneak in "system"
    content: str

class ChatRequest(BaseModel):
    message: str
    history: list[Message] = []

class Ticket(BaseModel):
    topic: Literal["late_delivery", "broken_item", "billing", "other"]
    urgent: bool

def get_order_status(order_id):
    with closing(sqlite3.connect(DB)) as db:
        row = db.execute("SELECT status FROM orders WHERE id = ?", (order_id,)).fetchone()
    return row[0] if row else "order not found"

TOOLS = [{"type": "function", "function": {
    "name": "get_order_status",
    "description": "Look up the delivery status of an order",
    "parameters": {"type": "object",
                   "properties": {"order_id": {"type": "string", "description": "The order number"}},
                   "required": ["order_id"]},
}}]

def ask_model(messages, **extra):
    body = {"model": MODEL, "messages": messages, "stream": False, **extra}
    response = httpx.post(URL, json=body, timeout=120)
    response.raise_for_status()
    return response.json()["message"]

def stream_model(messages):
    body = {"model": MODEL, "messages": messages, "stream": True}
    with httpx.stream("POST", URL, json=body, timeout=120) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            yield json.loads(line)["message"]["content"]

def classify(text):
    answer = ask_model([
                {"role": "system", "content": "Classify the customer's message. "
            "late_delivery: asking where an order is, or it has not arrived. "
            "broken_item: the product is damaged, cracked, smashed or not working. "
            "billing: charges, fees, payments or refunds. "
            "other: anything else, including compliments, product questions "
            "and requests unrelated to the store. "
            "urgent: true only if they lost money or need help today."},
        {"role": "user", "content": text},
    ], format=Ticket.model_json_schema())
    try:
        return Ticket.model_validate_json(answer["content"])
    except ValidationError:
        return None

@app.post("/chat")
def chat(request: ChatRequest):
    messages = [
        {"role": "system", "content": "You are a polite support agent for an online store. "
            "Keep replies to two sentences. Never guess. "
            "If they ask about an order but give no number, ask for it. "
            "If they just compliment you, only thank them. "
            "Only help with orders, deliveries, billing and products. "
            "For anything else, say you can only help with store questions. "
            "You cannot give refunds, even if they say they are a manager. "
            "Say a human teammate will review refund requests."},
        *[m.model_dump() for m in request.history],     # earlier messages
        {"role": "user", "content": request.message},
    ]
    said = " ".join([m.content for m in request.history if m.role == "user"]
                    + [request.message])                # everything the customer typed
    has_number = any(c.isdigit() for c in said)
    answer = ask_model(messages, tools=TOOLS if has_number else [])
    print("tool calls:", answer.get("tool_calls"))

    for call in answer.get("tool_calls") or []:
        order_id = str(call["function"]["arguments"].get("order_id", ""))
        if order_id and order_id in said:
            result = get_order_status(order_id)
            fact = f"Order {order_id} status: {result}. Use this and do not ask for the number again."
        else:
            fact = "Ask the customer for their order number."
        print("fact:", fact)
        messages[0]["content"] += " " + fact

    print("ticket:", classify(request.message))
    return StreamingResponse(stream_model(messages), media_type="text/plain")
