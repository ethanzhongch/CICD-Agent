# 🚀 Release Master Agent (CICD-Agent)

> An AI-powered DevOps agent that automates the mobile release pipeline using ReAct architecture.
> 
> **Status**: 🚧 Under Development

[English](README.md) | [中文文档](README_CN.md)

## 📖 Introduction

**CICD-Agent** is an intelligent release automation tool built with **LangGraph** and **Python**. It mimics the cognitive workflow of a Senior Release Manager, orchestrating various DevOps tools to ensure a high-quality mobile app release.

The agent handles the end-to-end decision-making process:
* **Pre-flight Checks**: Verifies if fatal crashes are resolved via Bugly/Sentry.
* **Performance Evaluation**: Analyzes FPS and memory usage via PerfDog.
* **Build Execution**: Triggers Gradle or Fastlane for APK generation.
* **Compliance Audit**: Checks for APK size increments and security vulnerabilities (MobSF).

## 🏗️ Architecture

The project implements the **ReAct (Reasoning + Acting)** pattern. The Agent serves as a central "Brain" that dynamically selects tools from a toolkit based on the current state and observation results.

```mermaid
graph LR
    subgraph AgentSystem ["🤖 The Agent System"]
        direction TB
        Memory[("🧠 Memory/Context")]
        Reasoning["⚡ Reasoning Engine (Brain)"]
        Memory <--> Reasoning
    end
    
    subgraph ToolKit ["🛠️ Tool Kit"]
        direction TB
        T_Crash["1. 🔎 Crashlytics"]
        T_Perf["2. ⚡ PerfDog"]
        T_Build["3. 🔨 Builder (Gradle/Fastlane)"]
        T_Audit["4. 🛡️ Audit (Size & Security)"]
    end
    
    User("👤 User Input") ==> Reasoning
    Reasoning -- "Action" --> ToolKit
    ToolKit -- "Observation" --> Reasoning
    Reasoning ==> FinalResult["📝 Final Report"]
```

## 🛠️ Tech Stack

  * **Core**: Python 3.10+
  * **Package Manager**: `uv` (Ultra-fast Python package installer)
  * **Orchestration**: LangGraph (Stateful, multi-actor applications)
  * **LLM Integration**: LangChain (OpenAI / DeepSeek / Qwen)
  * **Data Validation**: Pydantic

## ⚡ Quick Start

This project uses **Ollama** for local inference and **uv** for dependency management.

### 🛠️ Prerequisites

1.  **Install uv** (Package Manager):
    ```bash
    # macOS / Linux (via Homebrew)
    brew install uv
    
    # Or via Curl (Universal)
    # curl -LsSf [https://astral.sh/uv/install.sh](https://astral.sh/uv/install.sh) | sh
    ```
    
2.  **Install & Setup Ollama**:
    * Download [Ollama](https://ollama.com/).
    * **Start the Server**: Open the Ollama desktop app, or run command:
        ```bash
        ollama serve
        ```
    * **Pull the Model** (Ensure this matches `llm_configs.py`):
        ```bash
        ollama pull qwen3:8b
        ```
      
### 🚀 Installation & Run

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/ethanzhongch/CICD-Agent.git
    cd CICD-Agent
    ```

2.  **Install Dependencies**:
    ```bash
    uv sync
    ```

3.  **Run the Agent**:
    ```bash
    uv run src/main.py
    ```