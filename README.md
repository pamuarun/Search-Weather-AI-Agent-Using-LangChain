# 🤖 Groq-Powered LangChain Agent

A small agent project that combines Groq-hosted language models with web search and current weather tools. It includes an interactive Streamlit app, a command-line example, and a Jupyter notebook for experiments.

## ✨ Features

- 💬 Ask questions through a Streamlit interface.
- 🔎 Search the web with Tavily.
- 🌦️ Retrieve current conditions with Weatherstack.
- 🧰 Let a LangChain agent decide when to call the available tools.
- 🧪 Explore model and tool-calling examples in a notebook.

## 🧱 Project Components

| File | Purpose |
| --- | --- |
| [`app.py`](./app.py) | Streamlit assistant with Groq tool calling, web search, and weather lookup. |
| [`main.py`](./main.py) | Console demo that runs a fixed example using a LangChain Hub ReAct prompt. |
| [`research/agent_demo.ipynb`](./research/agent_demo.ipynb) | Notebook for trying Groq models, tools, and agent workflows. |
| [`requirements.txt`](./requirements.txt) | Python dependencies for the project. |
| [`.gitignore`](./.gitignore) | Excludes local secrets, virtual environments, and generated files. |

## 🛠️ Technology

- Python 3.11
- LangChain and `langchain-groq`
- Groq API
- Tavily Search API
- Weatherstack API
- Streamlit
- `python-dotenv`


## ✅ Prerequisites

- Python 3.11
- API keys for Groq, Tavily, and Weatherstack

The Streamlit app checks for all three keys when it starts.

## 🚀 Installation

From the project directory, create and activate a virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On macOS or Linux, activate the environment with:

```bash
source .venv/bin/activate
```

## 🔐 Configuration

Create a `.env` file in the project root and add your keys:

```dotenv
GROQ_API_KEY=your-groq-api-key
TAVILY_API_KEY=your-tavily-api-key
WEATHERSTACK_API_KEY=your-weatherstack-api-key
```

Get keys from the [Groq Console](https://console.groq.com/keys), [Tavily](https://app.tavily.com/), and [Weatherstack](https://weatherstack.com/).

Keep `.env` private. It is ignored by Git; never paste real keys into source files, notebooks, screenshots, or commits.

## ▶️ Run the Project

### Streamlit app

```bash
streamlit run app.py
```

Enter a question in the browser, such as:

> Find the capital of India and its current weather.

### Command-line demo

```bash
python main.py
```

This runs the example query defined in `main.py` and prints the final answer in the terminal.

### Jupyter notebook

If Jupyter is not already installed in your environment, install it with `python -m pip install jupyter`, then launch:

```bash
jupyter notebook research/agent_demo.ipynb
```

Run the notebook cells from top to bottom. The notebook uses the same API keys from the root `.env` file.

## 🔄 How It Works

1. The application loads API keys from `.env`.
2. LangChain initializes a Groq chat model.
3. The model chooses whether to answer directly or call Tavily search or the Weatherstack tool.
4. Tool results are returned to the model to produce a final response.

## 🩺 Troubleshooting

- **Missing API key:** Check that `.env` is in the project root, that all three variables are spelled correctly, and that each key is valid.
- **Module not found:** Activate the intended virtual environment and run `python -m pip install -r requirements.txt`.
- **Model or API error:** Confirm that the configured model is available to your Groq account and that the provider has not changed its model ID or access limits.
- **Notebook uses a different Python:** Select the virtual environment created above as the notebook kernel.

## 🗂️ Repository Layout

```text
.
├── .env                  # Create locally; contains API keys
├── .gitignore
├── README.md
├── app.py                # Streamlit app
├── main.py               # CLI demo
├── requirements.txt
└── research/
    └── agent_demo.ipynb  # Experiments
```


