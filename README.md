# Smart Expense Manager Agent - ArmorIQ Hackathon

## Overview
An AI-powered personal finance assistant that manages bills, tracks expenses, and makes payments while enforcing strict budget rules and delegation policies through MCP servers.

## Features
- 💰 Bill tracking and payment suggestions
- 📊 Expense categorization and analysis
- 🔒 Policy-enforced payment limits
- 👥 Delegated agent capabilities (e.g., family member can pay specific bills)
- 🚫 Automatic blocking of unauthorized transactions
- 📝 Complete audit trail of all actions

## Architecture
```
User Request → Agent (Reasoning/Planning) → MCP Server (Policy Enforcement) → Real Action
```

## Installation

### Prerequisites
- Python 3.9 or higher
- pip package manager
- Gemini API key (free tier available)

### Setup Steps

1. **Clone/Create the project directory**
```bash
mkdir smart-expense-agent
cd smart-expense-agent
```

2. **Create a virtual environment**
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
# Create .env file
cp .env.example .env

# Edit .env and add your Gemini API key
```

5. **Run the application**
```bash
# Start the MCP server (in one terminal)
python mcp_server.py

# Start the agent (in another terminal)
python agent.py

# Or run the demo
python demo.py
```

## Project Structure
```
smart-expense-agent/
├── agent.py              # Main agent with reasoning and planning
├── mcp_server.py         # MCP server with policy enforcement
├── policy_engine.py      # Policy validation logic
├── models.py            # Data models for transactions, policies, etc.
├── demo.py              # Demo scenarios for video
├── delegation_demo.py   # Delegation scenario demonstration
├── requirements.txt     # Python dependencies
├── .env.example        # Environment variables template
└── README.md           # This file
```

## Usage Examples

### Example 1: Simple Bill Payment
```python
user_request = "Pay my electricity bill of ₹2,500"
# Agent checks policy, verifies within monthly limit, processes payment
```

### Example 2: Blocked Transaction
```python
user_request = "Pay ₹50,000 to unknown merchant"
# Agent plans action but MCP server blocks due to policy violation
```

### Example 3: Delegation
```python
# User delegates grocery payment authority to spouse
user_request = "Allow my spouse to pay grocery bills up to ₹5,000/month"
# Spouse's agent can now make authorized payments within limits
```

## Policy Configuration

Users define rules in `policy_config.json`:
```json
{
  "monthly_spending_limit": 50000,
  "per_transaction_limit": 10000,
  "allowed_merchants": ["electricity", "water", "internet", "groceries"],
  "allowed_categories": ["utilities", "groceries", "subscriptions"],
  "require_approval_above": 5000
}
```

## Demo Video Script

1. **Introduction** (30s)
   - Problem: Agents need boundaries
   - Solution: Policy-enforced personal finance agent

2. **Architecture** (30s)
   - Show agent reasoning flow
   - Show MCP server enforcement layer
   - Show policy engine

3. **Demo - Success Case** (45s)
   - User requests bill payment within limits
   - Agent reasons and plans
   - MCP validates and executes

4. **Demo - Blocked Case** (30s)
   - User requests payment exceeding limits
   - Agent plans but MCP blocks
   - Clear error message with reason

5. **Demo - Delegation** (45s)
   - User delegates grocery payments to family member
   - Delegated agent makes authorized payment
   - Attempt to exceed authority is blocked

## Key Guarantees

✅ **Separation of Concerns**: Agent reasons, MCP enforces
✅ **Policy Enforcement**: All actions validated against user-defined rules
✅ **Blocking Behavior**: Violations prevented at MCP layer
✅ **Traceability**: Complete audit log of all decisions and actions
✅ **Delegation Control**: Scoped authority with clear boundaries

## License
MIT License - Built for ArmorIQ Hackathon 2025