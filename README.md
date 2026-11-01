# Multi-Agent Web Builder

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Tech Stack](https://img.shields.io/badge/Stack-React%20%7C%20TypeScript%20%7C%20GitHub%20Actions-brightgreen)](#)

Multi-Agent Web Builder is an autonomous multi-agent system that designs, builds, debugs, and deploys fully functional web applications (React.js + TypeScript) from a single user prompt.

---

## Architecture Overview

The system operates using a 5-agent collaborative workflow:

```text
[ User Prompt ]
       │
       ▼
┌──────────────┐
│ Orchestrator │ ──► Defines tech stack, folder structure, and task allocation
└──────┬───────┘
       ├──────────────────────┐
       ▼                      ▼
┌──────────────┐       ┌──────────────┐
│  Designer    │       │  Developer   │
│  Agent (UI)  │       │  Agent (App) │
└──────┬───────┘       └──────┬───────┘
       └──────────┬───────────┘
                  ▼
┌─────────────────────────────┐
│       Debugger Agent        │ ◄── Retries until the build passes
└──────────────┬──────────────┘
               ▼
┌─────────────────────────────┐
│      Deployment Agent       │ ──► GitHub Actions & Live Hosting
└─────────────────────────────┘
```

1. **Orchestrator Agent**: Breaks down the user prompt into task specs, directory maps, and tech requirements.
2. **Designer Agent**: Synthesizes responsive layout strategies and component trees.
3. **Developer Agent**: Writes the code for React components, styles, and core application logic.
4. **Debugger Agent**: Detects build bugs, catches errors, and iteratively fixes issues before release.
5. **Deployment Agent**: Pushes the generated application to GitHub and automates deployment via GitHub Actions.

---

## Features

- **Prompt-to-Site Generation**: Build React.js / TypeScript apps from plain English requests.
- **Self-Healing / Auto-Debugging**: Automated loop detects build errors and patches them (up to 10 attempts).
- **Automated CI/CD Deployment**: Auto-triggers GitHub Actions workflows (`deploy.yml`) to generate a live link.
- **Modular Agent Architecture**: Easy to extend or plug in different LLMs/agents.

---

## Tech Stack

- **Core Engine**: Python, Agent.ai APIs
- **Target Frontend**: React.js, TypeScript, HTML/CSS
- **Automation & Deployment**: GitHub CLI (`gh`), GitHub Actions workflow

---

## Repository Structure

```text
multi-agent-web-builder/
├── templates/            # Web interface
├── app.py                # Flask web app entrypoint
├── main.py               # Command-line entrypoint
├── agent_client.py       # API wrapper for Agent.ai
├── task_runner.py        # Sends tasks to agents and saves their code
├── shell_utils.py        # Command runner and name sanitizing
├── build_logger.py       # Runs the build and logs errors
├── debugger.py           # Requests fixes from the debugger agent
├── deployer.py           # GitHub repo creation and deployment
├── deploy.yml            # GitHub Actions workflow
├── requirements.txt      # Python dependencies
└── README.md               # Project documentation
```

---

## Prerequisites

Ensure you have the following installed on your machine before running:

1. **Python 3.9+**
2. **Node.js & npm/npx** (Required for building React artifacts)
   ```bash
   node -v
   npm -v
   ```
3. **GitHub CLI (`gh`)**
   - **Windows:** `winget install --id GitHub.cli`
   - **Linux:** `sudo apt install gh`
   - **macOS:** `brew install gh`

Authenticate GitHub CLI:
```bash
gh auth login
```

---

## Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR-GITHUB-USERNAME/multi-agent-web-builder.git
cd multi-agent-web-builder
```

### 2. Set Up Virtual Environment
```bash
python -m venv venv
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the project root:

```env
TOKEN="YOUR_GITHUB_FINE_GRAINED_PERSONAL_ACCESS_TOKEN"
AGENT_AI_KEY="YOUR_AGENT_AI_API_KEY"
GITHUB_USERNAME="YOUR-GITHUB-USERNAME"
```

*Note: Your GitHub Fine-Grained Token requires Read/Write permissions for Code, Workflows, Commit Statuses, Pages, and Pull Requests.*

---

## Running the Application

Execute the application locally:
```bash
python app.py
```

Open http://127.0.0.1:5000, enter a project name and description, and follow the status log through each phase (Design -> Code -> Build -> Deploy) until the site URL appears. For a command-line version, run `python main.py`.

---

## Contributing

Contributions, issues, and feature requests are welcome!  
Feel free to open an issue or submit a pull request.
