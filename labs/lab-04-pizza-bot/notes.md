# Lab 4: PizzaBot

## Part A: Rules-based bot
I built a slot-filling bot that collects five slots (type, size, crust, pickup/delivery, time)
using keywords and regex, asks for whatever is missing one question at a time, and confirms
before placing the order. Sidebar quick-action buttons send preset orders, and a live checklist
shows which slots are filled.

**Happy path: completed order**
![Happy path](happy_path.png)

**Where rules break.** "Can I get a big cheesy one with the crispy crust, bring it to my place
around seven tonight?" filled **zero** slots. Regex only matches the exact words I planned for:
"big" isn't "large", "crispy" isn't a crust name, "bring it to my place" isn't "delivery", and
"seven tonight" doesn't fit the `7pm` time pattern. People never type exactly what you expect.

![Rules break](rules_break.png)

## Part B: LLM extraction + code-controlled dialog
- **B1:** `EXTRACTION_PROMPT` asks for JSON only, lists the allowed value for each key, maps
  casual phrases to menu values ("big" → large, "crispy" → thin), and uses `null` for anything
  not mentioned.
- **B2:** `extract_slots_llm()` calls the model at temperature 0 with JSON mode, parses the
  result, and passes it through `validate()`.
- **B3:** `validate()` keeps only known slot keys with allowed values and normalizes spelling.

**Five-case test results**

| # | Input | Expected | Result |
|---|---|---|---|
| 1 | "A large veggie on thin crust, delivered at 7pm." | All 5 slots in one turn | ✅ |
| 2 | Casual sentence (big, vegetable-heavy, crispy, my place, seven tonight) | LLM fills all 5 | ✅ |
| 3 | "Actually, make it a medium." | Only size changes | ✅ |
| 4 | "I'd like a Hawaiian pizza." | Type stays empty, bot asks to choose | ✅ |
| 5 | Confirm a finished order | Placed; later messages don't reopen it | ✅ |

**Test 2: the sentence that broke Part A, understood in one turn**
![LLM fills all slots](llm_one_turn.png)

**Fallback test:** with an invalid API key, the app fell back to regex and showed
"understood via regex". On test 2's sentence it only caught: ______. The app still works, but it
understands far less.

## Reflection
**Why extraction runs at temperature 0:** extraction is a data task, not a creative one. The
same sentence should always produce the same JSON, so the order is predictable and testable.
Randomness could make the bot read "large" one time and "medium" the next.

**What `validate()` protects against:** the model's output is untrusted. For example, when I
asked for a Hawaiian pizza, the model may return `{"type": "Hawaiian"}`; without `validate()`,
that value would enter the order and the price lookup would crash because Hawaiian isn't on the
menu. `validate()` also drops invented keys (like "toppings") and invalid values (like
"extra-large").

**Who decides the order is complete:** my code does, not the LLM. The code checks whether all
five slots are filled, chooses the next question, calculates the price from `menu.json`, and
places the order only after the customer confirms. The LLM only translates messy text into
structured data. This matters because the model can be wrong or manipulated, but my code's
rules are deterministic, testable, and can't be talked out of the menu or the price.