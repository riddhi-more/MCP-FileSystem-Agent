# ── IMPORTS ────────────────────────────────────────────

# GROUP 1 — LLM (same as every project)
from langchain_groq import ChatGroq                    # Groq LLM wrapper
from langchain_core.messages import SystemMessage, HumanMessage  # message format

# GROUP 2 — AGENT LOOP (prebuilt this time)
from langgraph.prebuilt import create_react_agent      # builds ReAct loop for us

# GROUP 3 — MCP CONNECTION (all new)
from mcp import ClientSession, StdioServerParameters   # manage server connection
from mcp.client.stdio import stdio_client              # starts the server process

# GROUP 4 — TOOL LOADING (all new)
from langchain_mcp_adapters.tools import load_mcp_tools  # converts MCP tools to LangChain tools

# GROUP 5 — UTILITIES (same as every project)
from dotenv import load_dotenv                         # loads .env file
import os                                              # reads environment variables

print("All imports successful")

# ### What Each Line Does — Say This Out Loud Once
# ```
# ChatGroq              = the brain — calls Groq API
# SystemMessage         = agent's role and rules
# HumanMessage          = the actual question
# create_react_agent    = builds the think→act→observe loop
# ClientSession         = manages the open server connection
# StdioServerParameters = config — what command starts the server
# stdio_client          = actually starts the server process
# load_mcp_tools        = reads server tools, converts to LangChain
# load_dotenv           = loads .env so os.getenv works
# os                    = reads GROQ_API_KEY from environment

 # load environment variables
load_dotenv()  # Load environment variables from .env file

# LLM
llm = ChatGroq(
    api_key = os.getenv("GROQ_API_KEY"),
    model = "llama-3.3-70b-versatile"   
)
print("LLM created successfully")

#   load_mcp_tools:
#   → connects to the server
#   → asks "what tools do you have?"
#   → gets the list back automatically
#   → converts them to LangChain tools
#   → passes them to create_react_agent

#   create_react_agent handles the binding internally
#   You never call bind_tools manually
#P5:    SERVER defines tools → load_mcp_tools discovers + binds them


# # ── MCP SERVER CONFIGURATION ───────────────────────────
# Tell the agent HOW to start the MCP filesystem server
# The filesystem server lets the agent read/write files

server_params = StdioServerParameters(
    command = "npx",
    args = [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "C:\\Users\\riddh\\Documents\\AIStudies\\MCPAgent"
    ]
)

print("MCP server configured successfully")

# ── CONNECT TO MCP SERVER AND BUILD AGENT ──────────────
# This is async because connecting to a server takes time
# async = do not block, wait for the connection properly

import asyncio

async def run_agent(question: str):
    print("\nConnecting to MCP server...")
    async with stdio_client(server_params) as (read,write):
        # stdio_client starts the server process
        # read = channel to receive messages FROM server
        # write = channel to send messages TO server

        async with ClientSession(read, write) as session:
            await session.initialize()
            print("Server connected. Loading tools...")
                  
            tools = await load_mcp_tools(session)
            print(f"Tools loaded:{[t.name for t in tools]}")
            agent = create_react_agent(llm, tools, prompt = "You are helpful file assistant.\
                Use the available tools to answer questions\
                about files and directories accurately.") 
            print("Agent created successfully")
            
            print(f"\n Questions: {question}")
            print("="*60)
            
            result = await agent.ainvoke(
                {"messages": [HumanMessage(content = question)]}
            )
            final = result["messages"][-1].content   
            print("\nAnwer:", final)
            return final
        
# ── RUN THE AGENT ───────────────────────────────────────
if __name__ == "__main__":
    print("MCP file assistant ready!")
    print("Type exit to quit.\n")
    
    while True:
        question = input("Ask the question:")
        if question.lower() == "exit":
            print("Goodbye!")
            break
        asyncio.run(run_agent(question))
        print()  #blank line between answers      
        