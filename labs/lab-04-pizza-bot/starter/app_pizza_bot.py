"""""
Lab 4, Part A: a rules-based PizzaBot.
"""
import json
import re
from pathlib import Path

import streamlit as st

# ── Menu (the only valid source of pizzas and prices) ─────────────────────────
MENU_PATH = Path(__file__).parent / "menu.json"
MENU = {p["name"]: p for p in json.loads(MENU_PATH.read_text())["pizzas"]}

# ── System prompt (TODO 1: PizzaBot's personality) ───────────────────────────
# Part A doesn't call an LLM, but the prompt documents the bot's persona and
# rules, and Part B reuses the same idea.
SYSTEM_PROMPT = """You are PizzaBot, a cheerful and efficient order-taker for Slice of Life Pizza.
Your job is to collect a complete order: pizza type, size, crust, pickup or delivery, and time.
Only offer pizzas from the menu: Classic Pepperoni ($14), Veggie Delight ($16), Spicy Diablo ($18).
Ask for one missing detail at a time, keep replies short and friendly, and always read the full
order back for confirmation before placing it. If asked about anything else, steer back to pizza."""

SLOTS = ["type", "size", "crust", "fulfillment", "time"]

QUESTIONS = {
    "type": "Which pizza would you like? We have " + ", ".join(
        f"**{name}** (${p['price']})" for name, p in MENU.items()) + ".",
    "size": "What size: **small**, **medium** or **large**?",
    "crust": "Which crust: **thin**, **regular** or **stuffed**?",
    "fulfillment": "Is this for **pickup** or **delivery**?",
    "time": "What time would you like it? (e.g. *6:30pm* or *ASAP*)",
}

# ── Rules: keyword / regex patterns for each slot ─────────────────────────────
# \b = word boundary, so "thin" doesn't match inside "nothing".
TYPE_PATTERNS = [  # checked in order; Spicy first so "spicy pepperoni" -> Diablo
    (r"\b(spicy|diablo|hot)\b", "Spicy Diablo"),
    (r"\b(veggie|vegetable|vegetarian)\b", "Veggie Delight"),
    (r"\bpepperoni\b", "Classic Pepperoni"),
]
SIZE_PATTERN = r"\b(small|medium|large)\b"
CRUST_PATTERN = r"\b(thin|regular|stuffed)\b"
PICKUP_PATTERN = r"\b(pick\s?-?up|carry\s?-?out|take\s?-?out)\b"
DELIVERY_PATTERN = r"\bdeliver(y|ed)?\b"
TIME_PATTERN = r"\b(\d{1,2})(:\d{2})?\s?(am|pm)\b|\b(asap|now)\b"
YES_PATTERN = r"\b(yes|yep|yeah|correct|confirm|sure)\b"
NO_PATTERN = r"\b(no|nope|wrong|cancel|change)\b"


def extract_slots(text: str) -> dict:
    """Pull any slot values we can recognize out of one message."""
    text = text.lower()
    found = {}

    for pattern, pizza in TYPE_PATTERNS:
        if re.search(pattern, text):
            found["type"] = pizza
            break

    if m := re.search(SIZE_PATTERN, text):
        found["size"] = m.group(1)
    if m := re.search(CRUST_PATTERN, text):
        found["crust"] = m.group(1)

    if re.search(PICKUP_PATTERN, text):
        found["fulfillment"] = "pickup"
    elif re.search(DELIVERY_PATTERN, text):
        found["fulfillment"] = "delivery"

    if m := re.search(TIME_PATTERN, text):
        found["time"] = "ASAP" if m.group(4) else m.group(0).replace(" ", "")

    return found


def order_summary(order: dict) -> str:
    price = MENU[order["type"]]["price"]
    return (f"a **{order['size']} {order['type']}** on **{order['crust']}** crust, "
            f"for **{order['fulfillment']}** at **{order['time']}**. Total: **${price}**")


def empty_order() -> dict:
    return {slot: None for slot in SLOTS}


# ── Dialog policy (TODO 3: generate_reply) ────────────────────────────────────
def generate_reply(messages: list) -> str:
    """Rules-based reply: update the order from the latest message, then decide
    what to say next. The code, not a model, controls the conversation."""
    text = messages[-1]["content"]
    order = st.session_state.order

    # Waiting for a yes/no on the full order
    if st.session_state.stage == "confirming":
        if re.search(YES_PATTERN, text.lower()):
            st.session_state.stage = "done"
            return f"🎉 Order placed! {order_summary(order)}. Thanks for choosing Slice of Life!"
        if re.search(NO_PATTERN, text.lower()):
            st.session_state.order = empty_order()
            st.session_state.stage = "collecting"
            return "No problem, let's start over. " + QUESTIONS["type"]
        # Neither yes nor no: allow corrections like "make it large"

    if st.session_state.stage == "done":
        return "Your order is already placed! Click **🔄 New order** in the sidebar to start another."

    # Fill whatever slots this message mentions
    found = extract_slots(text)
    order.update(found)

    missing = [slot for slot in SLOTS if order[slot] is None]
    if missing:
        got = ", ".join(f"{k}: **{v}**" for k, v in found.items())
        prefix = f"Got it ({got}). " if found else "Sorry, I didn't catch that. "
        return prefix + QUESTIONS[missing[0]]

    st.session_state.stage = "confirming"
    return f"Let me confirm: {order_summary(order)}. Is that right? (yes / no)"


def send_message(text: str):
    """Add a user message, generate the reply, and refresh the page."""
    st.session_state.messages.append({"role": "user", "content": text})
    reply = generate_reply(st.session_state.messages)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()


def reset_conversation():
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "assistant", "content": "Hi! I'm PizzaBot 🍕 What can I get you today?"},
    ]
    st.session_state.order = empty_order()
    st.session_state.stage = "collecting"   # collecting -> confirming -> done


# ── Page ──────────────────────────────────────────────────────────────────────
st.set_page_config(page_title="PizzaBot", page_icon="🍕")
st.title("🍕 PizzaBot")

if "messages" not in st.session_state:
    reset_conversation()

# ── Sidebar (TODO 2: quick-action buttons) ────────────────────────────────────
with st.sidebar:
    st.subheader("Quick Ask")
    if st.button("🍕 Pepperoni"):
        send_message("I'd like a pepperoni pizza")
    if st.button("🥗 Veggie"):
        send_message("Can I get a veggie pizza?")
    if st.button("🌶️ Spicy"):
        send_message("Something spicy please")
    if st.button("🎉 Party order (all at once)"):
        send_message("Large pepperoni, thin crust, delivery at 7pm")

    st.divider()
    st.subheader("📋 Current order")
    for slot in SLOTS:
        value = st.session_state.order[slot]
        st.write(f"{'✅' if value else '⬜'} **{slot.title()}:** {value or '—'}")
    st.caption(f"Stage: {st.session_state.stage}")

    if st.button("🔄 New order"):
        reset_conversation()
        st.rerun()

# ── Chat ──────────────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

if user_input := st.chat_input("Type your order..."):
    send_message(user_input)
