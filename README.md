# Fieldnotes | LangChain Multi-Agent Research System

Fieldnotes is an open-source research assistant that turns a question into a downloadable Markdown report. It searches the web, reads a selected page, drafts a report with source links, and provides a separate review.

## Run locally

You'll need Git, Python 3.11, an internet connection, and API keys for [OpenAI](https://platform.openai.com/api-keys) and [Tavily](https://app.tavily.com/). API usage may incur charges.

### 1. Clone the repository

```sh
git clone https://github.com/aniketshitole29/Langchain-Multi-Agent-Research-System.git
cd Langchain-Multi-Agent-Research-System
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS or Linux**

```sh
python3.11 -m venv .venv
source .venv/bin/activate
```

**Conda alternative** (any platform)

```sh
conda create -n langagent python=3.11 -y
conda activate langagent
```

Install the dependencies in your active environment.

```sh
python -m pip install -r requirements.txt
```

### 3. Configure API keys

Create a file named `.env` next to `app.py` and replace both placeholders with your keys.

```dotenv
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Keep your keys private. The repository already excludes `.env` from Git.

### 4. Start the app

```sh
python -m streamlit run app.py
```

Open the local URL printed in the terminal, usually [http://localhost:8501](http://localhost:8501). Enter a question or choose a sample such as **Urban cooling**, then select **Start research**.

When the pipeline finishes, open **Report** to download `research-report.md`, **Review** to read the critique, or **Source notes** to inspect the search results and reader notes.

To run the pipeline in a terminal instead, use `python main.py`. This runs the example topic defined in [main.py](main.py) and prints each stage's output. Edit the `topic` variable to change the question.

## Architecture

[app.py](app.py) and [main.py](main.py) both call [run_research_pipeline](src/pipelines/pipeline.py). The pipeline runs two tool-using agents followed by two LangChain prompt chains. It stores each result in a Python dictionary and sends progress updates to the Streamlit interface.

| Stage | What it does | Result key |
| --- | --- | --- |
| 1. Search agent | Searches Tavily for relevant sources, with up to five results per search. | `search_results` |
| 2. Reader agent | Selects a URL from the search summary and extracts up to 5,000 characters from the page. | `scraped_content` |
| 3. Writer chain | Combines the search results and reader notes into a report with findings, a conclusion, and source links. | `report` |
| 4. Critic chain | Reads the report and returns a score out of 10, strengths, suggested improvements, and a verdict. | `feedback` |

The critic only sees the report. It does not independently check the sources or revise the draft. Verify important claims against the linked pages.

## Technology stack

| Technology | Role |
| --- | --- |
| Python and Streamlit | Pipeline logic, interactive interface, progress tracking, and Markdown downloads |
| LangChain and LangChain OpenAI | Agent definitions, tool calls, prompts, and output parsing in [agent.py](src/agents/agent.py) |
| OpenAI `gpt-5.4-nano` | Shared language model for all four stages |
| Tavily | Web search in [tools.py](src/tools/tools.py) |
| Requests, Trafilatura, readability-lxml, and Beautiful Soup | Fetch pages and extract readable text |
| python-dotenv | Load API keys from the local `.env` file |

## License

Fieldnotes is open source under the [Apache License 2.0](LICENSE).
