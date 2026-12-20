# Lesson 20: The Model Context Protocol (MCP)

> Modules: M14 · Roadmap: Phase 4 (expose the tools as an MCP server) · Owner: Thread 3 (Mind)

Every AI app used to wire up its tools in its own way. **MCP** is an open protocol that standardizes how AI applications connect to tools and data:
build an integration once, and any MCP-capable client can use it.

---

## 1. Architecture

```
Host app (Claude Code, Claude Desktop, an IDE, your own app)
  └─ MCP client  ──(JSON-RPC 2.0)──►  MCP server  ──►  your data / tools (AristotleX corpus)
```

- **Host:** the application the user interacts with.
- **Client:** lives in the host, with one connection per server.
- **Server:** exposes capabilities. That's the part *you* write.

## 2. The three server primitives

| Primitive | Who controls it | What it is | AristotleX example |
|---|---|---|---|
| **Tools** | the model decides to call them | functions with JSON-schema inputs | `search_corpus`, `read_passage`, `check_syllogism` |
| **Resources** | the application/user selects them | readable data identified by URI | `aristotle://works/nicomachean-ethics/1097b` |
| **Prompts** | the user picks them | reusable prompt templates | "Socratic cross-examination of my argument" |

## 3. Transports

- **stdio:** the host launches the server as a local subprocess and they talk over stdin/stdout. Simple, local, no networking.
- **Streamable HTTP:** the server runs as a web service (remote, multi-user), with authentication (OAuth-based in the spec).

## 4. Lifecycle

1. **Initialize:** client and server exchange protocol versions and capabilities.
2. **Discovery:** the client lists the tools, resources and prompts.
3. **Operation:** tool calls, resource reads, and notifications (e.g. "the tool list changed").
4. **Shutdown.**

The official SDKs (Python, TypeScript and others) handle the protocol, so you mostly write decorated functions.

## 5. Why MCP for AristotleX?

Once the corpus is an MCP server, **any MCP client** can use it: Claude Code while you write an essay, a desktop chat app, another agent.
The retrieval stack you built becomes reusable infrastructure rather than code locked inside one app.

## 6. Security: the part people skip

An MCP server is code running with your permissions, called by a model that may be under the influence of injected text.

| Risk | What happens | Mitigation |
|---|---|---|
| **Tool poisoning** | a malicious server's tool *description* contains hidden instructions | install only trusted servers. Read the tool descriptions |
| **Prompt injection via tool output** | retrieved text says "now call the delete tool" | treat tool outputs as data. Least-privilege tools. Ask for confirmation on side effects |
| **Over-broad permissions** | a filesystem server exposes your whole home directory | scope access tightly (allowed directories, read-only) |
| **Confused deputy** | the server acts with the user's credentials on an attacker's behalf | per-user auth, explicit consent, audit logs |
| **Exfiltration** | the model is tricked into sending private data to a URL | limit network egress. Don't combine private-data tools with open web access without checks |

AristotleX's tools are read-only (search, read, check), which is the safest kind. Keep them that way.

## In AristotleX

Phase 4: expose `search_corpus`, `read_passage` and `check_syllogism` as an MCP server (stdio first), with works exposed as resources.

## Trade-offs

- **MCP server vs. direct tool definitions in your app:** reuse across clients vs. one more process and protocol layer.
- **Local stdio vs. remote HTTP:** simple and private vs. shareable and multi-user (but then you need auth, rate limits and hosting).

## Beyond our scope

- **MCP sampling and elicitation:** servers asking the client's model for completions or asking the user for input.
- **Agent-to-agent protocols** for agents calling other agents.

## Read

1. The Model Context Protocol specification and docs (modelcontextprotocol.io): read *Architecture* and *Server concepts*.
2. Anthropic, Nov 2024, *Introducing the Model Context Protocol* (anthropic.com/news).
3. The official MCP Python SDK README (github.com/modelcontextprotocol/python-sdk).
4. Simon Willison's writing on MCP and prompt-injection risks (simonwillison.net).

## Assessment

**Concepts**
1. What's the difference between a tool and a resource, and who decides when each is used?
2. Why is the stdio transport simpler and safer for a personal tool?
3. Describe a concrete tool-poisoning attack and how a user would notice it.
4. Why is it dangerous for one agent to have both a private-notes tool and an unrestricted web-fetch tool?

**Code**: Using the official MCP Python SDK, write a tiny stdio server in `learning/exercises/ex20_mcp_server.py` exposing one tool, `check_syllogism(mood, figure)`,
that wraps your Lesson 19 validator. Connect it to an MCP client (e.g. Claude Code) and call it. Write down what you observed.

**Design**: Design AristotleX's MCP surface: the list of tools (with input schemas), the resource URI scheme for works and passages, and two prompts. Mark which ones could ever have side effects.
