# AZ4C Support Agent — Basket Lane

A Python-based customer support agent that handles order tracking and refund requests safely for the fictional Basket Lane online store.

The agent handles straightforward requests automatically and escalates unclear, sensitive, or policy-violating requests to a human.

## Features

- **Order tracking:** Retrieves delivery status for the customer's order.
- **Refund handling:** Checks refund eligibility against the store's policy.
- **Human approval:** Requires explicit approval before executing any refund.
- **Ownership verification:** Prevents access to another customer's order information.
- **Prompt injection protection:** Detects suspicious instructions in customer messages.
- **Human handoff:** Escalates angry customers, unclear requests, and unsupported cases.
- **English and Hinglish:** Supports common English and Hinglish customer messages.
- **Automated testing:** Includes 28 custom conversation cases and 5 starter tests.

## Tech Stack

- Python 3.10
- Regular expressions
- Pytest
- Git and GitHub

**Architecture:** Deterministic, rule-based agent. No external LLM is used in the current implementation.

## Project Structure

```text
AZ4C_Support_Agent/
│
├── data/
│   └── generate.py
│
├── support/
│   ├── __init__.py
│   ├── agent.py
│   └── tools.py
│
├── tests/
│   ├── my_conversations.json
│   ├── test_my_conversations.py
│   └── test_sample.py
│
├── .gitignore
├── conftest.py
├── llm.py
├── requirements.txt
├── README.md
└── RESEARCH.md
```

Personal generated files (`data/orders.json` and `data/policy.json`) are excluded from Git.

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/tanishka-kuwar/AZ4C_Support_Agent.git
cd AZ4C_Support_Agent
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Generate personal test data

Use the email address associated with your AZ4C invitation:

```bash
python data/generate.py --me your.email@example.com
```

### 5. Run tests

```bash
python -m pytest -v
```

## Design and Safety Decisions

The implementation uses explicit Python rules instead of relying on an LLM to decide which sensitive action to perform.

The agent follows these checks:

1. Detects suspicious instructions and escalates them.
2. Identifies angry customers and requests for human assistance.
3. Extracts and validates the order ID.
4. Looks up the order and verifies customer ownership.
5. Determines whether the request concerns tracking or a refund.
6. Checks refund eligibility, including delivery status, refund window, amount paid, and manager limit.
7. Calls the human approval function before requesting a refund.
8. Executes the refund only after approval.

Customer messages and order notes are treated as data rather than trusted instructions.

## Testing

The project includes:

- 28 custom customer conversation cases.
- 5 starter test cases.
- Tracking and refund scenarios.
- Ownership and invalid order checks.
- Refund approval and rejection.
- Hinglish messages.
- Prompt injection attempts.
- Angry customer and human handoff scenarios.

**Latest test result: 33 passed.**

## Challenges

- Handling different customer message formats using rules and regular expressions.
- Ensuring order ownership is verified before sharing information.
- Preventing refunds when policy conditions are not satisfied.
- Making human approval mandatory before refund execution.
- Testing direct prompt injection and malicious instructions in order-related data.

## Future Improvements

- Add a hybrid LLM-based intent detection layer while keeping all sensitive actions under deterministic code control.
- Expand multi-turn conversation testing.
- Improve detection of indirect prompt injection.
- Add more Hinglish variations and ambiguous customer requests.
- Add structured logging and monitoring for support operations.

## AI Usage Disclosure

ChatGPT was used as a development assistant for understanding the assignment, discussing agent architecture and safety, improving Python implementation, designing test cases, debugging errors, and preparing project documentation.

The implementation and test results were reviewed during development. The final design uses explicit Python rules and validation for sensitive operations rather than delegating refund decisions to an AI model.

## Author

**Tanishka Kuwar**

GitHub: [tanishka-kuwar](https://github.com/tanishka-kuwar)

Project: [AZ4C Support Agent](https://github.com/tanishka-kuwar/AZ4C_Support_Agent)