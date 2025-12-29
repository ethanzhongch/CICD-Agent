# 🚀 Release Master Agent (CICD-Agent)

> An AI-powered DevOps agent that automates the mobile release pipeline using ReAct architecture.
>
> **Status**: 🚧 Under Development

[English](README.md) | [中文文档](README_CN.md)

## 📖 Introduction

**CICD-Agent** is an intelligent release automation tool built with **LangGraph** and **Python**. It mimics the cognitive workflow of a Senior Release Manager, orchestrating real-world DevOps tools to ensure a high-quality mobile app release.

The agent handles the end-to-end decision-making process:

* **Real Build Execution**: **(Upgraded!)** Triggers real Gradle tasks (`assembleDebug/Release`). Supports both **Standard Android** and **Kotlin Multiplatform (KMP)** project structures. Automatically locates and renames APK artifacts based on branches.
* **Pre-flight Checks (Mock)**: Verifies if fatal crashes are resolved via Bugly/Sentry simulation.
* **Static Security Analysis**: Uses **Androguard** to parse the binary APK, verifying package integrity, SDK versions, **Debug signatures**, and detecting high-risk permissions.
* **Real Device Performance**: Uses **ADB** to install the APK (with auto-grant permissions), performs a **Cold Start** (Force Stop -> Launch), and analyzes Memory Usage (PSS) in real-time.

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
        T_Build["1. 🔨 Real Gradle Builder"]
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
* **Build System**: Gradle (Android / KMP)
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

2.  **Environment Setup (Crucial for Real Builds)**:
    * **Java JDK**: Version 11 or 17 installed (`JAVA_HOME` set).
    * **Android SDK**: Installed (`ANDROID_HOME` set).
    * **ADB Tools**: Ensure `adb` is in your PATH and an Android device/emulator is connected.

3.  **LLM Setup**:
    * Download [Ollama](https://ollama.com/).
    * Start server: `ollama serve`
    * Pull model: `ollama pull qwen3:8b` (Match `llm_configs.py`)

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

3.  **Configure Target Project ⚙️**:
    You **do not** need to provide an APK manually anymore. Point the agent to your Android source code instead.

    Edit `src/cicd_assistant/main.py`:

    ```python
    # 1. Path to your Android/KMP Project Root (folder containing gradlew)
    android_project_root = "/path/to/your/project"

    # 2. App Details (Must match your AndroidManifest.xml and ADB output)
    # Tip: Run `adb shell dumpsys window | grep mCurrentFocus` to find these.
    target_package = "com.example.app"
    target_activity = ".MainActivity"

    # 3. Build Variant ("debug" is recommended for unsigned CI testing)
    target_variant = "debug"
    ```

4.  **Connect Device**:
    Ensure your device/emulator is connected and authorized:
    ```bash
    adb devices
    ```

5.  **Run the Agent**:
    ```bash
    uv run src/cicd_assistant/main.py
    ```

## 📝 Output

The agent will perform the following steps automatically:
1.  **Build** the project from source and save the APK to `src/fixtures/`.
2.  **Audit** the generated APK.
3.  **Install & Launch** the APK on your real device (Cold Start).
4.  **Generate Report** at `outputs/release_report.md`.

## ❓ Troubleshooting

* **ADB Error: Device not found**: Ensure your device is visible in `adb devices`.
* **Error type 3: Activity class does not exist**: Double-check `target_package` and `target_activity` in `main.py`. The package name must match exactly what is installed on the phone.
* **Install Failed (No Certificates)**: Ensure `target_variant` is set to `"debug"`. Release builds require signing configuration in `build.gradle`.

## 📄 License

MIT