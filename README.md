# 🚀 Release Master Agent (CICD-Agent)

> An AI-powered DevOps agent that automates the mobile release pipeline using ReAct architecture.
> 
> **Status**: 🚧 Under Development

[English](README.md) | [中文文档](README_CN.md)

## 📖 Introduction

**CICD-Agent** is an intelligent release automation tool built with **LangGraph** and **Python**. It mimics the cognitive workflow of a Senior Release Manager, orchestrating various DevOps tools to ensure a high-quality mobile app release.

The agent handles the end-to-end decision-making process:
* **Build Execution (Mock)**: Triggers Gradle/Fastlane logic and locates artifacts.
* **Pre-flight Checks (Mock)**: Verifies if fatal crashes are resolved via Bugly/Sentry simulation.
* **Static Security Analysis**: **(New!)** Uses **Androguard** to parse the binary APK, verifying package integrity, SDK versions, **Debug signatures**, and detecting high-risk permissions.
* **Real Device Performance**: **(New!)** Uses **ADB** to install the APK on a real device/emulator, launch the app, and analyze Memory Usage (PSS) in real-time.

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
        T_Build["1. 🔨 Builder (Mock Gradle)"]
        T_Crash["2. 🔎 Crashlytics (Mock)"]
        T_Audit["3. 🛡️ Static Analysis (Androguard)"]
        T_Perf["4. 📱 Real Device Test (ADB)"]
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
  * **LLM Integration**: LangChain + Ollama (Llama3 / Qwen)
  * **Static Analysis**: Androguard (APK Reverse Engineering)
  * **Mobile Bridge**: Android Debug Bridge (ADB)

## ⚡ Quick Start

This project uses **Ollama** for local inference and **uv** for dependency management.

### 🛠️ Prerequisites

1.  **Install uv** (Package Manager):
    ```bash
    # macOS / Linux (via Homebrew)
    brew install uv
    
    # Or via Curl (Universal)
    # curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2.  **System Requirements**:
    * **ADB Tools**: Ensure `adb` is in your PATH and an Android device/emulator is connected.
    * Download [Ollama](https://ollama.com/).
    * **Start the Server**: Open the Ollama desktop app, or run command:
        ```bash
        ollama serve
        ```

3.  **Pull the Model** (Ensure this matches `llm_configs.py`):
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

3.  **Prepare Test Resources (Critical Step) 📦**:
    To keep the repository light and secure, we do **not** distribute APK files. You must provide a test APK:
    
    1.  Build your Android App (Debug version).
    2.  Rename the APK to: **`app-v1.0.1.apk`**
    3.  Place it in: `src/fixtures/`
    
    *Structure:*
    ```text
    src/fixtures/app-v1.0.1.apk
    ```

4.  **Configure Target App**:
    Edit `src/cicd_assistant/main.py` to match your APK's details:
    ```python
    target_package = "com.your.package.name" 
    target_activity = ".MainActivity"
    ```

5.  **Run the Agent**:
    ```bash
    # Ensure Ollama is running and phone is connected via USB
    uv run src/cicd_assistant/main.py
    ```

## 📝 Output

The agent will generate a report file at `outputs/release_report.md` containing:
* Build status verification
* **Security Audit**: High-risk permissions & Signature check
* **Performance**: Real-time Memory usage (PSS)
* Final Go/No-Go decision

## 📄 License

MIT