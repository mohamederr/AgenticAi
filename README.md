# Agentic Travel Planning Assistant (LangChain + MCP)

Lab 3 – Agentic AI · INPT, INE3 ASEDS

An AI agent that plans trips. It reads the user's request, **decides by itself** which tools to call, calls them through **MCP (Model Context Protocol)**, and writes a day-by-day travel plan with a budget.

Example request:
> Plan a 5-day trip to Barcelona with an estimated budget and suggested activities.

---

## Architecture

```
User ──> Streamlit GUI (app.py) ──> Coordinator agent (agent.py) ──> LLM (Ollama, qwen2.5:3b)
                                           │
                                           ▼
                                  MCP client (mcp_client.py)
                                           │
        ┌───────────────┬──────────────────┼───────────────┬────────────────┐
        ▼               ▼                  ▼               ▼                ▼
 travel-search      finance            weather         currency        calculator
    :8001            :8002              :8003            :8004            :8005
```

Each tool runs as an **independent MCP server**. The agent discovers the tools at runtime.

## The 5 MCP tools

| Server | Tool | What it does |
|---|---|---|
| travel-search-mcp (8001) | `search_destination` | Attractions and activities (indoor / outdoor) |
| finance-mcp (8002) | `estimate_budget` | Trip cost in USD (budget / mid / luxury) |
| weather-mcp (8003) | `get_weather_forecast` | Forecast from Open-Meteo (no API key) |
| currency-mcp (8004) | `convert_currency` | Currency conversion, e.g. USD → EUR or MAD |
| calculator-mcp (8005) | `calculate` | Exact arithmetic (safe parser, no `eval`) |

## Tech stack

Python 3.10+ · LangChain 1.x · MCP Python SDK (FastMCP) · langchain-mcp-adapters · Ollama · Streamlit

## Project structure

```
servers/             the 5 MCP servers
start_servers.sh     starts the 5 servers in the background
test_servers.py      tests the servers without any LLM
mcp_client.py        connects LangChain to the MCP servers
llm.py               chooses the LLM (Ollama by default, Groq optional)
agent.py             the coordinator agent
review.py            exercises 2 and 3 (critic agent + budget re-plan)
app.py               Streamlit GUI
requirements.txt
```

---

## How to run (GitHub Codespaces)

### 1. Python environment

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Ollama and the model

```bash
sudo apt-get update && sudo apt-get install -y zstd
curl -fsSL https://ollama.com/install.sh | sh
mkdir -p logs
nohup ollama serve > logs/ollama.log 2>&1 &
ollama pull qwen2.5:3b
```

### 3. Start the MCP servers

```bash
chmod +x start_servers.sh
./start_servers.sh
python test_servers.py        # should print "5 tools discovered"
```

### 4. Run the agent in the terminal

```bash
python agent.py "Plan 3 days in Marrakech for 2 people. Give the total in EUR."
```

### 5. Run the GUI

```bash
streamlit run app.py
```

Open port **8501** from the **PORTS** tab.

---

## Exercises

1. **Show each tool call in the GUI**: each call is shown in its own box with its arguments and result.
2. **Critic agent**: a second LLM call checks the plan and answers `APPROVED` or `REJECTED`.
3. **Budget constraint**: Python reads `TOTAL_COST_USD` from the plan. If the plan is over the maximum budget, the agent re-plans automatically (max 3 attempts).

To try exercises 2 and 3, tick **Critic + budget check** in the sidebar and set a maximum budget (e.g. `600`).

## Optional: use Groq instead of Ollama

Add `GROQ_API_KEY` as a Codespaces secret, then:


```bash
export LLM_PROVIDER=groq
streamlit run app.py
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | `source venv/bin/activate` |
| `could not connect to ollama` | `nohup ollama serve > logs/ollama.log 2>&1 &` |
| `All connection attempts failed` | Restart the servers: `pkill -f servers/ && ./start_servers.sh` |
| The agent gives an empty answer or skips a tool | Small-model limit. Try `qwen2.5:7b` or Groq. |

## After a Codespace restart

```bash
source venv/bin/activate
nohup ollama serve > logs/ollama.log 2>&1 &
./start_servers.sh
streamlit run app.py
```
