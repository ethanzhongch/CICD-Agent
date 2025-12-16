# 🚀 发布大师 Agent (CICD-Agent)

> 一个基于 AI 的 DevOps Agent，使用 ReAct 架构全自动化移动端发布流程。
> 
> **状态**: 🚧 开发中 (Under Development)

[English](README.md) | [中文文档](README_CN.md)

## 📖 项目简介

**CICD-Agent** 是一个基于 **LangGraph** 和 **Python** 构建的智能发布自动化工具。它模仿了高级发布经理的认知工作流，编排各种 DevOps 工具以确保高质量的移动应用发布。

该 Agent 负责端到端的决策过程：
* **发布预检 (Pre-flight Checks)**: 通过 Bugly/Sentry 验证致命崩溃是否已修复。
* **性能评估 (Performance Evaluation)**: 通过 PerfDog 分析 FPS 和内存使用情况。
* **构建执行 (Build Execution)**: 触发 Gradle 或 Fastlane 进行 APK 打包。
* **合规审计 (Compliance Audit)**: 检查 APK 包体积增量及安全漏洞 (MobSF)。

## 🏗️ 架构设计

本项目实现了 **ReAct (Reasoning + Acting)** 模式。Agent 作为一个中央“大脑”，根据当前状态和观察结果，从工具箱中动态选择工具。

```mermaid
graph LR
    subgraph AgentSystem ["🤖 Agent 智能体系统"]
        direction TB
        Memory[("🧠 记忆/上下文")]
        Reasoning["⚡ 推理引擎 (Brain)"]
        Memory <--> Reasoning
    end
    
    subgraph ToolKit ["🛠️ 工具箱"]
        direction TB
        T_Crash["1. 🔎 崩溃检测 (Crashlytics)"]
        T_Perf["2. ⚡ 性能测试 (PerfDog)"]
        T_Build["3. 🔨 构建器 (Gradle/Fastlane)"]
        T_Audit["4. 🛡️ 审计 (体积 & 安全)"]
    end
    
    User("👤 用户输入") ==> Reasoning
    Reasoning -- "Action (行动)" --> ToolKit
    ToolKit -- "Observation (观察)" --> Reasoning
    Reasoning ==> FinalResult["📝 最终报告"]
```

## 🛠️ 技术栈

* **核心语言**: Python 3.10+
* **包管理器**: `uv` (超快的 Python 包安装器)
* **流程编排**: LangGraph (有状态的多智能体应用)
* **LLM 集成**: LangChain (支持 OpenAI / DeepSeek / Qwen)
* **数据校验**: Pydantic

## ⚡ 快速开始

本项目使用 **Ollama** 进行本地推理，并使用 **uv** 进行依赖管理。

### 🛠️ 前置要求

1.  **安装 uv** (包管理器):
    ```bash
    # macOS / Linux (推荐使用 Homebrew)
    brew install uv
    
    # 或者通过 Curl 安装 (通用)
    # curl -LsSf [https://astral.sh/uv/install.sh](https://astral.sh/uv/install.sh) | sh
    ```

2.  **安装并配置 Ollama**:
    * 下载 [Ollama](https://ollama.com/)。
    * **启动服务**: 打开 Ollama 桌面应用，或在终端运行：
        ```bash
        ollama serve
        ```
    * **拉取模型** (请确保与 `llm_configs.py` 中的配置一致):
        ```bash
        ollama pull qwen3:8b
        ```

### 🚀 安装与运行

1.  **克隆仓库**:
    ```bash
    git clone [https://github.com/ethanzhongch/CICD-Agent.git](https://github.com/ethanzhongch/CICD-Agent.git)
    cd CICD-Agent
    ```

2.  **安装依赖**:
    ```bash
    uv sync
    ```

3.  **运行 Agent**:
    ```bash
    uv run src/main.py
    ```