# Lab 5: A Tool-Using Reasoning Agent

## Task 1: Running the agent, before vs. after adding tools

**Before** (only a `multiply` tool):

| # | Problem | Answer | Tools used | Trustworthy? |
|---|---|---|---|---|
| 1 | 15 × 23 | 345 ✅ | multiply | Yes, tool-computed |
| 2 | 12 rows × 8 eggs × 7 boxes | 672 ✅ | multiply (chained) | Yes |
| 3 | 3.5 × 4.2 × 2 | 29.4 ✅ | multiply (chained) | Yes |
| 4 | 1,234 + 5,678 | 6,912 ✅ | **none** | Correct, but **unverified**: the model did column addition "in its head" |
| 5 | 1000 ÷ 8 − 37 | 88 ✅ | multiply ×2 | **Partly.** Division was improvised as `multiply(1000, 0.125)` (valid), but subtraction called `multiply(125, -1)` = -125, which is meaningless; the model then wrote 125 − 37 = 88 itself |

**Key finding:** a tool call in the trace does not automatically mean the answer was verified.
On problem 5 the log said "Tool: multiply" for the subtraction step, but that call computed
nothing useful.

**After** adding `add`, `subtract` and `divide`:

| # | Problem | Answer | Tools used | Trustworthy? |
|---|---|---|---|---|
| 4 | 1,234 + 5,678 | 6,912 ✅ | **add**(1234, 5678) → 6912 | Yes, tool-computed |
| 5 | 1000 ÷ 8 − 37 | 88 ✅ | **divide, subtract** (3 iterations) | Yes. Final step was `subtract(125, 37)` → 88. The step display also showed a pointless `subtract(37, 0)` alongside the divide call, likely two tool calls in one step |
| new | 10 ÷ 0 | "Undefined" ✅ | **none** (1 iteration) | The model answered from knowledge and skipped `divide`, even though the prompt says to always use tools |

![Tools after](tools_after.png)

## Task 2: Reading the loop (`reasoning_agent.py`)

| What happens | Line |
|---|---|
| Tool schemas are sent to the model (`tools=get_tool_definitions()`) | 100 |
| The assistant's message (with its tool calls) is replayed into history | 129 |
| The tool result is appended with `"role": "tool"` | 165–169 |
| The loop terminates: `while iteration < self.max_iterations` / `break` when no tool calls remain | 92 / 184 |

## Task 3: Breaking the protocol
I changed the tool result's role from `"tool"` to `"user"`. The API rejected the request:

> `openai.BadRequestError: Error code: 400 - An assistant message with 'tool_calls' must be
> followed by tool messages responding to each 'tool_call_id'.`

When the model requests a tool, the very next message must be a `"tool"` message answering that
exact `tool_call_id`. With the role changed, the API saw a tool request with no answer and
refused the whole conversation. I restored `"tool"` afterwards.

## Task 4: New tools
In `tools.py` I added `add`, `subtract` and `divide`, each with a function, a JSON schema, and a
router entry in `execute_tool()`. `divide` returns `"Error: cannot divide by zero"` instead of
crashing, so the model can read the problem and explain it. I updated the system prompt to:
*"Always use the tools (add, subtract, multiply, divide) for every calculation, even simple
ones - never do arithmetic in your head."*

## Task 5: Testing without API calls
I added `test_new_tools.py` with **10 tests**: property-based tests (using Hypothesis) that
`add`, `subtract` and `divide` return the exact result for any numbers, that addition is
commutative, that dividing by zero returns the error string, and that the router handles every
tool, rejects unknown tools, and rejects missing parameters.

**Result: 82 passed** (72 original + my 10) in about 1 second.

![Pytest passing](pytest_passing.png)

**How the mocked `OpenAI` client helps:** the tests replace the real API client with a fake one
that returns pre-written responses. That makes the tests free (no tokens), fast (under a second),
offline, and deterministic: the same input always gives the same result, so a failing test
means my code broke, not that the model answered differently.

## Task 6: Termination
With `max_iterations = 1`, the agent made one tool call, was cut off before it could finish, and
returned **"Unable to determine answer."** The limit stops an agent from looping forever or
running up costs. I restored it to 10.

## Reflection: where the security boundary sits
The model never runs my code. It can only **ask** for a tool by name with arguments; my
`execute_tool()` decides whether and how to run it. That router is the security boundary. My
tests showed why it matters: the model sometimes skipped tools (10 ÷ 0), made pointless calls
(`subtract(37, 0)`), and ignored the "always use tools" instruction. So anything important has
to be enforced in code, not in the prompt.

Before adding a risky tool like `send_email` or `run_sql`, I would check:
- **Validate every argument**: e.g. only allow emails to approved domains; only allow read-only
  `SELECT` queries on specific tables, never `DROP` or `DELETE`.
- **Least privilege**: give the database user read-only permissions so even a bad query can't
  change data.
- **Human confirmation** for anything irreversible, like actually sending an email.
- **Limits**: a maximum number of tool calls (like `max_iterations`) and rate limits.
- **Logging**: record every tool call and its arguments so mistakes can be audited.
- **Prompt injection**: treat text from emails or database rows as data, never as instructions.