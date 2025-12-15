# 🚀 Release Master Agent (CICD-Agent)

> An AI-powered DevOps agent that automates the mobile release pipeline using ReAct architecture.
> 
> **Status**: 🚧 Under Development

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
