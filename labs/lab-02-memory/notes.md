# Lab 2: A Chatbot With Memory

## Task 1: Run it
Told the bot "My name is Daggim", asked two unrelated questions, then "What's my name?".
It answered correctly: **"Your name is Daggim."**

## Task 2: Break it
I changed line 50 of `memory_bot.py` to send only `st.session_state.messages[-1:]` (the last
message). The bot immediately forgot my name. I then restored the full list.

## Task 4: My `trim_history()` code
```python
def trim_history(messages, max_messages=10):
    return messages[-max_messages:]
```
Called with `trim_history(messages, max_messages=4)` in `get_answer()`.

## Tasks 3 & 4: Token growth, before vs. after trimming
I sent the same 10 messages both times, starting from a cleared conversation.

| Turn | No trimming | Trimmed (last 4) |
|---|---|---|
| 1 | 43 | 43 |
| 5 | 173 | 94 |
| 10 | 417 | 96 |

**Result: a 77% reduction in prompt tokens at turn 10 (417 → 96).** Without trimming, the
prompt grows with every turn because the whole conversation is resent. With trimming, prompt
size levels off around 95 tokens no matter how long the chat runs.

**Before trimming:**
![Tokens before](tokens_before.png)

**After trimming (N = 4):**
![Tokens after](tokens_after.png)

## Short answers
**(a) Where does memory live?**
In my app, not in the model. The conversation is stored in `st.session_state.messages`, and
the model only knows whatever part of that list I send with each request.

**(b) What did trimming cost?**
Memory. With only the last 4 messages sent, anything older is invisible to the model. On turn
10, the bot **forgot** my name, because "My name is Daggim" was 9 messages back, outside the
window. The tradeoff is lower cost vs. less context. A fix would be "pinned facts": keeping
key details like the user's name in a separate list that never gets trimmed.

**(c) Why does the system prompt sit outside the trimmed history?**
`get_answer()` adds the system prompt *after* trimming, on every call. If it were inside the
history, the sliding window would eventually cut it off and the bot would lose its persona
and rules. Keeping it separate guarantees the instructions are always sent.