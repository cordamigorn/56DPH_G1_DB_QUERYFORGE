# QueryForge

**Describe a data task in plain English and get a Bash + SQL pipeline you can test before it touches your database.**

QueryForge is a FastAPI web app. It reads your SQLite schema and data files, asks Google Gemini to write a step-by-step pipeline, runs it on a copy of the database, blocks destructive commands, and tries to repair any step that fails. You review the result and decide when to commit it.

> University team project (Vistula University, 2025), built with AI-assisted development. I led the development.

## Example

```text
Import sales.csv file into Sales table
```

Other prompts we tested:

- `Create customers table from customers.csv and import data`
- `Update stock levels in products table's stock_quantity column from inventory.json`

More are listed in [TEST.md](TEST.md).

## How it works

```mermaid
flowchart LR
    A[Request in plain English] --> B[Read schema and files]
    B --> C[Gemini writes the steps]
    C --> D[Create .sh and .sql scripts]
    D --> E[Run on a database copy]
    E -->|error| F[Gemini repairs the step]
    F --> E
    E -->|success| G[Commit to the database]
```

| Stage | What it does | Code |
|---|---|---|
| Context | Reads tables, columns, keys and CSV/JSON headers, so the model works with what really exists | [`mcp.py`](app/services/mcp.py) |
| Generation | Builds the prompt, calls Gemini, parses and validates the steps | [`llm.py`](app/services/llm.py) |
| Scripts | Turns each step into a Bash or SQL script | [`synthesizer.py`](app/services/synthesizer.py) |
| Test run | Runs the steps on copies of the database and data files, with a 10-second limit per step | [`sandbox.py`](app/services/sandbox.py) |
| Repair | Classifies the error and asks Gemini for a fix, up to 3 attempts | [`repair.py`](app/services/repair.py) |
| Commit | Validates the pipeline, saves a schema snapshot and applies the changes | [`commit.py`](app/services/commit.py) |

Every pipeline, run, error and repair is logged in SQLite.

The context module is named after the Model Context Protocol (MCP) and borrows its idea of giving the model structured context. It is an internal Python module, not an MCP server.

## Tech stack

Python, FastAPI, SQLite, Google Gemini API, Pydantic, pytest, HTML

## Getting started

You need **Python 3.11 or newer**, Bash (Git Bash on Windows) and a [Gemini API key](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/cordamigorn/56DPH_G1_DB_QUERYFORGE.git
cd 56DPH_G1_DB_QUERYFORGE

python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt

cp .env.example .env            # then set GEMINI_API_KEY in .env
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/web/ for the web interface or http://127.0.0.1:8000/docs for the API docs.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/pipeline/create` | Generate a pipeline from a request |
| `POST` | `/pipeline/run/{pipeline_id}` | Run it on a copy of the data |
| `POST` | `/pipeline/repair/{pipeline_id}` | Repair failed steps |
| `POST` | `/pipeline/commit/{pipeline_id}` | Apply it to the database |
| `GET` | `/pipeline/{pipeline_id}/logs` | See runs and repairs |
| `GET` | `/pipeline/` | List pipelines |

## Tests

196 tests cover the services, the steps between them and app startup. They run on a temporary database, and Gemini calls are mocked, so you need no API key.

```bash
python -m pytest
```

All tests pass on Python 3.11, 3.13 and 3.14.

To try the app with sample tables, run `python -m app.utils.create_sample_data`. It rewrites the sample files in `data/`.

## Limitations

This is a prototype for local use with sample data.

- **The test run is not a security boundary.** Destructive commands such as `rm -rf` and `sudo` are blocked, but scripts still run on your machine with your permissions. Read the generated steps before you run them.
- **A committed database change cannot be undone automatically.** The snapshot stores the schema, not the data.

## Project documents

[PRD.md](PRD.md) has the requirements and [PHASES.md](PHASES.md) the development phases.
