# MCP Filesystem Agent

An AI agent powered by Model Context Protocol (MCP) that connects to a filesystem MCP server and autonomously answers questions about files and directories. Built with LangGraph, Groq, and the MCP standard — no custom tool code required.

## What It Does

Ask any question about your files. The agent connects to the MCP filesystem server, discovers available tools automatically, and answers using those tools.

```
Ask the agent: List all files in this folder
Agent connects to MCP filesystem server
Agent discovers tools automatically
Agent lists all files and directories

Ask the agent: What is inside agent.py?
Agent reads the file using the read_file tool
Agent summarises the contents

Ask the agent: Create a file called notes.txt with hello world
Agent creates the file using the write_file tool
File appears in your folder
```

## What Makes This Different From Projects 3 and 4

```
Projects 3 and 4:                    Project 5:
────────────────────────────────────────────────────
You write every tool manually        Tools come from MCP server
@tool def calculator(...)            Server exposes tools automatically
@tool def search(...)                Agent discovers them at runtime
llm.bind_tools([search, calc])       create_react_agent handles binding
10 integrations = 10 custom tools    10 integrations = 10 server connections
```

## How MCP Works

```
Your Agent (LangGraph)
      ↕  stdin/stdout
MCP Filesystem Server (Node.js process)
      ↕
Your MCPAgent folder files
```

MCP — Model Context Protocol — is Anthropic's open standard for connecting AI agents to external tools and data sources through a unified interface. The filesystem server is pre-built and maintained by Anthropic. No custom tool code needed.

## Architecture

```
agent.py
  ↓
load_dotenv()          → loads GROQ_API_KEY
ChatGroq()             → creates the LLM brain
StdioServerParameters  → configures how to start MCP server
stdio_client()         → starts the server as a subprocess
ClientSession()        → manages the open connection
session.initialize()   → handshake with server
load_mcp_tools()       → discovers + converts tools automatically
create_react_agent()   → builds ReAct loop with discovered tools
agent.ainvoke()        → runs the agent with your question
```

## Why async?

Connecting to a server takes time. `async/await` prevents the program from freezing while waiting:

```python
async def run_agent(question):        # can pause and wait
    async with stdio_client(...):     # wait for server to start
        await session.initialize()    # wait for handshake
        tools = await load_mcp_tools  # wait for tool list
        result = await agent.ainvoke  # wait for agent answer
```

## Tech Stack

| Component | Development | Production Equivalent |
|---|---|---|
| LLM | Groq Llama-3.3-70B | Azure OpenAI GPT-4 |
| Agent framework | LangGraph create_react_agent | Same |
| Tool protocol | MCP filesystem server | MCP enterprise servers |
| Transport | stdio (local subprocess) | HTTP/SSE (remote server) |
| Secret management | python-dotenv | Azure Key Vault |

## Project Structure

```
mcp-filesystem-agent/
├── agent.py           # MCP agent — connects, discovers, runs
├── .env               # API keys (never commit this)
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

```bash
# 1. Clone and navigate
git clone <your-repo-url>
cd mcp-filesystem-agent

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

# 3. Install dependencies
python -m pip install langgraph langchain-groq langchain-core
python -m pip install langchain-mcp-adapters mcp python-dotenv

# 4. Install Node.js (required for MCP server)
# Download from nodejs.org if not already installed

# 5. Create .env file
GROQ_API_KEY=your_key_here

# 6. Run
python agent.py
```

## Key Engineering Decisions

**Why create_react_agent instead of manual StateGraph?**
For a single agent with dynamically discovered tools, create_react_agent is cleaner and requires less code. Manual StateGraph is used when you need multiple agents, conditional routing, or custom state management — as in Project 4.

**Why stdio transport?**
stdio — standard input/output — starts the MCP server as a local subprocess. Simple, no networking required, perfect for development. Production uses HTTP/SSE transport with authentication and TLS.

**Why restrict the folder path?**
The MCP server can only access the folder you specify. This is a security boundary — the agent cannot read files outside that path. In production you define exactly which systems and paths each agent can access.

**Why asyncio?**
MCP connections are I/O bound — waiting for server responses. Async prevents the program from blocking while waiting, enabling clean connection management with async context managers.

**Why load_mcp_tools instead of bind_tools?**
load_mcp_tools queries the MCP server at runtime and converts its tool schemas automatically. The agent discovers tools without you knowing in advance what they are. bind_tools requires you to manually define every tool — which defeats the purpose of MCP's standardisation.

## Production Considerations

```
Transport         → switch from stdio to HTTP/SSE for remote servers
Authentication    → add OAuth or API key auth to MCP server connections
Multiple servers  → connect one agent to multiple MCP servers simultaneously
Tool filtering    → select only the tools each agent needs (least privilege)
Audit logging     → log every tool call with timestamp and result
Error handling    → graceful degradation when MCP server is unavailable
```

## What Comes Next (Project 6)

Project 6 connects the agent to multiple MCP servers simultaneously — filesystem, GitHub, and a database server — enabling a single agent to read files, query repos, and run database queries in one workflow.

## Skills Demonstrated

- Model Context Protocol (MCP) client-server architecture
- stdio transport — starting MCP server as a local subprocess
- Automatic tool discovery with load_mcp_tools
- LangGraph create_react_agent for single-agent workflows
- async/await pattern for I/O bound operations
- ClientSession and StdioServerParameters for MCP connection management
- Production upgrade path to HTTP/SSE transport with authentication
