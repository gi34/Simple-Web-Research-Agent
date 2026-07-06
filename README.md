# Goal-Based Iterative Web Research Agent

A goal-based AI agent that autonomously conducts web research and employs an iterative evaluation-and-refinement loop to produce high-quality, evidence-based summaries.

## Overview

This project implements an autonomous research workflow using a Large Language Model (LLM), LangGraph, and Tavily. Given a user query, the agent retrieves relevant information from the web, generates a structured report, and evaluates whether the report sufficiently answers the user's question. If the report is incomplete, the agent either performs additional research or refines the report before evaluating it again.

The process continues until the report satisfies the research objective.

---

## Features

-  Autonomous web search using Tavily
-  LLM-powered report generation
-  Self-evaluation of generated reports
-  Iterative research and report refinement
-  Goal-based decision making
-  Structured workflow with LangGraph

---

## Workflow

```text
                ┌─────────────────┐
                │  User Question  │
                └────────┬────────┘
                         │
                         ▼
                ┌─────────────────┐
                │   Web Search    │
                └────────┬────────┘
                         │
                         ▼
                ┌─────────────────┐
                │ Generate Report │
                └────────┬────────┘
                         │
                         ▼
                ┌─────────────────┐
                │ Evaluate Report │
                └────────┬────────┘
                         │
          ┌──────────────┴──────────────┐
          │                             │
          ▼                             ▼
     Goal Achieved?                 Not Yet
          │                             │
          ▼                             ▼
   Return Final Report       Research More / Rewrite
                                        │
                                        └───────────────┐
                                                        │
                                                        ▼
                                                 Evaluate Again
```

---

## Architecture

The system consists of four main components:

| Component            | Description                                                                  |
| -------------------- | ---------------------------------------------------------------------------- |
| **Web Search**       | Retrieves relevant information using Tavily                                  |
| **Report Generator** | Produces a structured report using an LLM                                    |
| **Evaluator**        | Determines whether the report sufficiently answers the user's question       |
| **Decision Node**    | Decides whether to finish, rewrite the report, or perform another web search |

---

## Tech Stack

* **LangGraph** — Workflow orchestration
* **LangChain** — LLM and tool integrations
* **Tavily** — Web search and information retrieval
* **OpenAI-compatible LLM** — Report generation and evaluation
* **Python** — Core implementation

---

## Project Structure

```text
.
├── app.py            # Streamlit
├── graph.py          # workflow and tool
└── README.md
```

---

## How It Works

1. The user submits a research question.
2. The agent searches the web for relevant information.
3. The LLM generates a structured report.
4. The evaluator determines whether the report adequately answers the question.
5. If the report is insufficient, the agent performs additional research or revises the report.
6. The cycle repeats for up to three iterations or until the objective is achieved, whichever comes first.
