# Lesson 18: Tool use and agents

> Modules: M13 · Roadmap: Phase 4 (agent loop with `search_corpus`, `read_passage`, `compare_views`) · Owner: Thread 3 (Mind)

An **agent** is an LLM in a loop that chooses actions (tool calls), observes the results, and continues until the task is done.
Agents are powerful, and also the easiest way to build something slow, expensive and unpredictable. This lesson covers both sides.

---

## 1. How tool use works

1. You describe the tools: a **name**, a **description**, and a **JSON Schema** for the inputs.
2. The model replies either with text or with a **tool-use request** (structured: tool name + JSON arguments). The API reports a `tool_use` stop reason.
3. **Your code** runs the tool and sends back a **tool result**.
4. Repeat until the model produces a final answer.

```json
{"name": "search_corpus",
 "description": "Search the philosophy corpus. Use for any claim about what a thinker wrote. Returns passages with work and locator.",
 "input_schema": {"type": "object",
   "properties": {"query": {"type": "string"},
                  "author": {"type": "string", "description": "optional filter, e.g. 'Aristotle'"},
                  "k": {"type": "integer", "minimum": 1, "maximum": 20}},
   "required": ["query"], "additionalProperties": false}}
```

Practical rules:
- **Parse arguments as JSON** and **validate** them against the schema (strict schemas help). Never string-match.
- The model may request **several tools at once** (parallel calls). Run them, then return **all** the results together in one message.
- Tool errors go back to the model **as results flagged as errors**, with a useful message ("no work named 'Ethica Nicomachea'; did you mean 'Nicomachean Ethics'?"). Don't crash, and don't drop them.

## 2. The loop

```python
while True:
    resp = call_llm(messages, tools)
    messages.append(assistant_turn(resp))
    if resp.stop_reason != "tool_use":
        return resp                      # final answer (or max_tokens / refusal: handle those)
    results = [run_tool(c) for c in tool_calls(resp)]   # validate, execute, catch errors
    messages.append(user_turn(results))  # all results in one message
```

Guardrails every loop needs: **a step limit**, **a token/cost budget**, **timeouts per tool**, and **logging of each step** (the trajectory).
SDK helpers (tool runners) and managed agent platforms can run this loop for you. Write it by hand once to understand it.

## 3. Workflows vs. agents

From Anthropic's *Building Effective Agents*: most production systems are **workflows** (code decides the steps), not fully autonomous agents.

| Pattern | What it is | AristotleX example |
|---|---|---|
| **Prompt chaining** | fixed sequence of LLM steps | rewrite query → retrieve → answer |
| **Routing** | classify, then a specialized path | intent router (Lesson 16) |
| **Parallelization** | independent calls at once, or voting | retrieve for each sub-question at once |
| **Orchestrator–workers** | an LLM splits the task, workers do the parts | comparison questions: one worker per thinker |
| **Evaluator–optimizer** | generate, critique, revise | draft rebuttal → consistency check → revise (Lesson 23) |
| **Agent** | the model chooses its steps open-endedly | deep dialectic needing unknown numbers of searches and checks |

**Start with the simplest pattern that works. Add autonomy only when evals show the simpler one failing.**

## 4. Designing tools (the agent–computer interface)

Tools are an interface for a model, so design them with the same care as an API for people:
- **Clear names and descriptions that say *when* to use the tool**, not just what it does.
- **Inputs that make mistakes hard:** enums instead of free text, absolute identifiers, sensible defaults.
- **Outputs that are compact and informative:** return the passage text + work + locator, not 10 KB of JSON metadata.
- **Few, well-chosen tools** beat many overlapping ones. Too many similar tools confuse the choice.
- Test tools on their own (unit tests) and in the loop (trajectory evals).

## 5. AristotleX's tools

| Tool | Purpose |
|---|---|
| `search_corpus(query, filters)` | hybrid retrieval behind `retrieve()` |
| `read_passage(work, locator)` | exact lookup, e.g. to quote 1097b22 precisely or read around a hit |
| `compare_views(a, b, topic)` | orchestrated retrieval for two thinkers on one topic |
| `check_syllogism(premises, conclusion)` | formal validity (Lesson 19) |
| `map_argument(text)` | structured premises/conclusion + weakest premise (Lesson 19) |
| `greek_lexicon(term)` | lexicon lookup for terms like *energeia*, *telos* |

## 6. Evaluating agents

Score the **outcome** (final answer quality, Lesson 10) *and* the **trajectory**: did it search before making textual claims? Did it call the logic checker on
formal arguments? How many steps and tokens did it take? Common failures: looping on the same search, never searching (answering from memory), and tool-argument errors.

## 7. Cost and latency

Every step resends the growing conversation. A 6-step agent can cost 5–10× a single RAG call. Prompt caching of the stable prefix, compact tool outputs,
lower effort for easy turns, and step limits keep this under control.

## In AristotleX

Phase 4: an agent loop with tool use over `search_corpus`, `read_passage`, `compare_views`, then `check_syllogism`, `map_argument`, `greek_lexicon`, and conversation memory.

## Trade-offs

- **Workflow vs. agent:** predictable, cheap and testable vs. flexible and capable on open-ended tasks.
- **Many tools vs. few:** more capability vs. more confusion and more prompt tokens.

## Beyond our scope

- **Computer-use / browser agents** that operate GUIs.
- **Multi-agent frameworks** (crews, swarms) and agent-to-agent protocols.
- **Programmatic tool calling**, where the model writes code that calls tools in a sandbox, reducing round-trips.

## Read

1. Anthropic, 2024, *Building Effective Agents* (anthropic.com/research/building-effective-agents).
2. Yao et al., 2022, *ReAct: Synergizing Reasoning and Acting in Language Models*, arXiv:2210.03629.
3. Schick et al., 2023, *Toolformer: Language Models Can Teach Themselves to Use Tools*, arXiv:2302.04761.
4. Anthropic docs, *Tool use* overview and *Writing effective tools for agents* (anthropic.com/engineering).

## Assessment

**Concepts**
1. Why must all parallel tool results go back in a single message?
2. A tool throws an exception. What should go back to the model, and why not just retry silently?
3. Rewrite the description of a tool called `search` so the model knows *when* to use it versus `read_passage`.
4. Which of the six patterns fits "compare Plato and Aristotle on the soul", and why not a full agent?

**Code**: Write `learning/exercises/ex18_loop.py`: an agent loop over a **fake LLM** (a scripted list of responses) with two fake tools. Enforce a step limit,
validate tool arguments against a minimal schema, return errors as error results, and record the trajectory. Tests: normal completion; step limit reached;
an invalid argument produces an error result instead of a crash.

**Design**: Write the trajectory you'd *want* for "Is Aristotle's argument that happiness is the highest good valid?", with each tool call and why. Then list three ways the real agent might deviate, and how your eval would catch each.
