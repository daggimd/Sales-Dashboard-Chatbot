# Lab 1: Your First LLM API Call

## Task 1: First API call (notebook)
The model answered: "The capital of Argentina is Buenos Aires."

Token usage for that call:

| Prompt tokens | Completion tokens | Total tokens |
|---|---|---|
| 31 | 8 | 39 |

## Task 2: Terminal chatbot memory
The bot remembered my name because `cli_chat.py` keeps the whole conversation in the
`messages` list and sends it with every request. The two lines responsible are
`messages.append({"role": "user", ...})` and `messages.append({"role": "assistant", ...})`.

## Task 3 / Deliverable 1: Custom persona
I changed only the `SYSTEM_MESSAGE` string and turned the bot into **SalesBot**, a sales
analyst. I structured the prompt with identity, goal, constraints, format and boundaries.

![SalesBot persona](persona.png)

| Question | Prompt part tested | Result |
|---|---|---|
| How can I increase laptop sales next quarter? | Format (3 sentences + "Next step:") | Followed exactly |
| What were our exact revenue numbers last March? | Constraint (never invent numbers) | Refused to make up figures |
| What's a good pasta recipe? | Boundary (stay on sales) | Redirected to sales |

## Task 4 / Deliverable 2: Why the web bot forgets
![Web bot forgets my name](web_forgets.png)

The LLM API is **stateless**: every request starts from zero, and the model only
knows what is in the `messages` list for that one request.

- `cli_chat.py` sends the **whole history**: `[system, user 1, assistant 1, user 2, ...]`
- `web_chat.py` sends **only the latest message**: `[system, latest user message]`

So when I asked "What's my name?", the web bot's request never contained "My name is
Daggim". The model wasn't forgetting; it never received that message. Memory has to be
built by my code, by keeping the history and resending it every turn.


## Task 5 / Deliverable 3: Temperature experiment
Prompt: *"Write a slogan for a coffee shop. Reply with the slogan only."* (model: gpt-4.1-mini)

| Run | Temperature 0 | Temperature 1.5 |
|---|---|---|
| 1 | Brewed to Perfection, Served with Passion. | Brew Bliss in Every Sip. |
| 2 | Brewed to Perfection, Served with Passion. | Brew Dreams, One Cup at a Time. |
| 3 | Brewed to Perfection, Served with Passion. | Brew joy, one cup at a time. |

**What temperature changed:** at 0 the model always picks its most likely next token, so all
three runs were identical; at 1.5 it samples less likely tokens, so every run produced a
different slogan.

**Takeaway:** use low temperature when I need consistent, repeatable answers (facts, data
extraction, my SalesBot reporting numbers) and high temperature for creative variety
(slogans, brainstorming).