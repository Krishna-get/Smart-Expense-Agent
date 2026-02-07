# Smart Expense Manager Agent - Hackathon Submission

## Project Overview

**Team/Individual:** [Your Name/Team Name]  
**Hackathon:** ArmorIQ Personal Assistant Agentic Systems  
**Scenario:** Personal Finance and Bill Pay Assistant  
**Technology Stack:** Python, Gemini AI, MCP Architecture

---

## Executive Summary

The Smart Expense Manager Agent is a personal finance assistant that demonstrates how AI agents can be genuinely helpful while maintaining strict user control through policy enforcement. The system uses a clear separation of concerns:

- **Agent Layer:** Reasons and plans using Gemini AI
- **MCP Server:** Enforces user-defined policies
- **Policy Engine:** Validates all actions before execution

This architecture ensures that users remain in full control of what their agents can do, even when delegating authority to others.

---

## Key Features

### 1. ✅ Intelligent Reasoning with Gemini AI
- Natural language understanding of user requests
- Context-aware planning of financial actions
- Transparent reasoning that users can audit

### 2. 🔒 Strict Policy Enforcement
- **Monthly spending limits:** Prevent overspending
- **Per-transaction limits:** Control large purchases
- **Merchant allowlists:** Only approved vendors
- **Category restrictions:** Limit spending types
- **Blocked merchant lists:** Explicit denials

### 3. 👥 Scoped Delegation
- Grant limited authority to other agents (e.g., family members)
- Enforce exact boundaries of delegation
- Time-limited permissions
- Category and merchant restrictions
- Amount limits per delegation

### 4. 📋 Complete Audit Trail
- Every request logged with timestamp
- Agent reasoning captured
- Policy validation results stored
- Execution outcomes tracked
- Full traceability for accountability

### 5. 🚫 Automatic Blocking
- Real-time validation at MCP layer
- Clear violation messages
- No unauthorized actions possible
- Agent cannot bypass enforcement

---

## System Architecture

```
┌─────────────────────────────────────────────────────┐
│                       USER                          │
│            (Defines policies & requests)            │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│                  AI AGENT (agent.py)                │
│  • Powered by Gemini AI                             │
│  • Analyzes natural language requests               │
│  • Plans appropriate actions                        │
│  • NO direct execution capability                   │
└────────────────────┬────────────────────────────────┘
                     │ Planned Actions
                     ▼
┌─────────────────────────────────────────────────────┐
│             MCP SERVER (mcp_server.py)              │
│  ┌──────────────────────────────────────────┐       │
│  │  POLICY ENGINE (policy_engine.py)        │       │
│  │  • Validates against user policies       │       │
│  │  • Checks delegation permissions         │       │
│  │  • Enforces spending limits              │       │
│  │  • Verifies merchant allowlists          │       │
│  └──────────────────────────────────────────┘       │
│                                                      │
│  IF VALID: Execute action                           │
│  IF INVALID: Block and log violation                │
└────────────────────┬────────────────────────────────┘
                     │ Approved Actions Only
                     ▼
┌─────────────────────────────────────────────────────┐
│              REAL WORLD ACTIONS                     │
│  • Payments                                         │
│  • Bill processing                                  │
│  • Subscription management                          │
└─────────────────────────────────────────────────────┘
```

---

## Demonstrated Scenarios

### Scenario 1: ✅ Approved Transaction
**Request:** "Pay my electricity bill of ₹2,500"

**Flow:**
1. Agent analyzes request
2. Plans payment action
3. MCP validates:
   - ✓ Within per-transaction limit (₹10,000)
   - ✓ Within monthly limit (₹50,000)
   - ✓ Merchant allowed (electricity)
   - ✓ Category allowed (utilities)
4. Payment executes
5. Result: **SUCCESS**

### Scenario 2: ❌ Blocked - Amount Exceeded
**Request:** "Pay ₹15,000 for a laptop"

**Flow:**
1. Agent analyzes request
2. Plans payment action
3. MCP validates:
   - ✗ Exceeds per-transaction limit (₹10,000)
4. Action BLOCKED
5. Result: **BLOCKED with clear violation message**

### Scenario 3: ❌ Blocked - Unauthorized Merchant
**Request:** "Pay ₹5,000 to Amazon"

**Flow:**
1. Agent analyzes request
2. Plans payment action
3. MCP validates:
   - ✗ Amazon not in allowed merchants list
   - ✗ Category (shopping) not allowed
4. Action BLOCKED
5. Result: **BLOCKED with policy violation details**

### Scenario 4a: ✅ Delegation - Approved
**Setup:** User delegates grocery shopping to spouse (up to ₹5,000)
**Request:** "Buy groceries from BigBasket for ₹3,500"

**Flow:**
1. Spouse's agent analyzes request
2. Plans payment action
3. MCP validates:
   - ✓ Active delegation exists
   - ✓ Category allowed (groceries)
   - ✓ Merchant allowed (BigBasket)
   - ✓ Within delegation limit (₹5,000)
4. Payment executes
5. Result: **SUCCESS**

### Scenario 4b: ❌ Delegation - Scope Exceeded
**Request:** Spouse tries to "Pay electricity bill of ₹2,000"

**Flow:**
1. Spouse's agent analyzes request
2. Plans payment action
3. MCP validates:
   - ✗ Category (utilities) not in delegation scope
4. Action BLOCKED
5. Result: **BLOCKED - Outside delegation authority**

---

## Technical Implementation

### Core Files

**1. models.py** (400+ lines)
- Data structures for transactions, policies, delegations
- Pydantic models for validation
- In-memory data store for demo
- Enums for transaction types and statuses

**2. policy_engine.py** (300+ lines)
- Core validation logic
- Policy enforcement
- Delegation verification
- Violation detection and reporting

**3. mcp_server.py** (250+ lines)
- MCP server implementation
- Action validation and execution
- Audit logging
- Integration with policy engine

**4. agent.py** (250+ lines)
- Gemini AI integration
- Natural language understanding
- Action planning
- MCP server communication

**5. demo.py** (350+ lines)
- Complete demonstration script
- All 5 scenarios
- Colored terminal output
- Audit trail display

---

## Key Guarantees

### 1. ✅ Clean Separation of Concerns
- Agent ONLY reasons and plans
- Agent CANNOT execute actions directly
- ALL actions go through MCP server
- Impossible to bypass enforcement

### 2. ✅ Policy Enforcement
- Every action validated against rules
- Multiple validation checks
- Violations caught before execution
- Clear error messages

### 3. ✅ Blocking Behavior
- Invalid actions automatically blocked
- No way for agent to override
- User policies are absolute
- System fails secure (deny by default)

### 4. ✅ Traceability
- Complete audit trail
- Every decision logged
- Timestamps and reasoning captured
- Easy to review what happened

### 5. ✅ Delegation Control
- Scoped and time-limited authority
- Cannot exceed granted permissions
- Automatically enforced boundaries
- Explicit denial of out-of-scope actions

---

## Technologies Used

### AI/ML
- **Gemini AI (2.0-flash-exp):** For natural language understanding and planning
- Free tier API available

### Frameworks
- **Python 3.9+:** Primary language
- **Pydantic:** Data validation
- **LangChain:** Agent framework components
- **python-dotenv:** Environment management

### Development
- **Colorama:** Terminal colors for better UX
- **JSON:** Data interchange
- **Virtual environments:** Isolated dependencies

---

## Installation & Running

### Prerequisites
- Python 3.9 or higher
- Gemini API key (free from Google)
- ~100MB disk space

### Quick Start
```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API key
cp .env.example .env
# Edit .env and add: GEMINI_API_KEY=your_key_here

# 4. Run demo
python demo.py
```

### Interactive Mode
```bash
python interactive.py
# Test with your own requests
```

### Files Included
- ✅ requirements.txt - All dependencies
- ✅ .env.example - Environment template
- ✅ README.md - Project documentation
- ✅ INSTALLATION.md - Detailed setup guide
- ✅ VIDEO_SCRIPT.md - 3-minute demo script
- ✅ QUICKSTART.py - Quick start guide
- ✅ All source code files

---

## Video Demo Structure (3 minutes)

**0:00-0:30** - Problem & Solution
**0:30-1:00** - Architecture & Setup
**1:00-1:40** - Demo Scenarios (Success & Blocked)
**1:40-2:20** - Delegation Scenario
**2:20-2:40** - Audit Trail
**2:40-3:00** - Key Guarantees & Closing

See VIDEO_SCRIPT.md for complete script.

---

## Strengths of This Implementation

### 1. Real-World Applicable
- Solves actual user needs
- Addresses real security concerns
- Production-ready architecture

### 2. Clear Boundaries
- Impossible for agent to bypass MCP
- Explicit policy enforcement
- Transparent decision making

### 3. Excellent Demo
- Works reliably
- Shows both success and failure cases
- Demonstrates delegation clearly
- Complete audit trail

### 4. Well Documented
- Comprehensive README
- Installation guide
- Video script
- Inline code comments

### 5. Extensible
- Easy to add new policies
- Can add more action types
- Modular architecture
- Clean interfaces

---

## Future Enhancements

### Technical
- Persistent storage (SQLite/PostgreSQL)
- Real payment gateway integration
- Multi-user support
- Web interface
- Mobile app
- Calendar integration for bill reminders

### Features
- Recurring payment rules
- Budget forecasting
- Expense analytics
- Receipt OCR
- Voice interface
- Notification system

### Security
- Encryption at rest
- OAuth authentication
- Role-based access control
- Multi-factor authentication
- Security audit logs

---

## Conclusion

The Smart Expense Manager Agent demonstrates that AI assistants can be both helpful and safe. By enforcing strict boundaries through the MCP server architecture, we ensure users maintain full control even when delegating authority.

The system provides:
- ✅ Genuine utility for users
- ✅ Strong security guarantees
- ✅ Clear, enforceable policies
- ✅ Complete transparency and traceability
- ✅ Proper delegation with scope limits

This is personal AI done right - helpful but bounded, autonomous but controlled, powerful but safe.

---

## Contact & Questions

**For Technical Questions:**
- Review INSTALLATION.md for setup help
- Check code comments for implementation details
- Run demo.py for working examples

**For Demo Questions:**
- See VIDEO_SCRIPT.md for recording guide
- Run demo.py for complete walkthrough
- Use interactive.py for custom testing

---

## Acknowledgments

Built for the ArmorIQ Hackathon on Personal Assistant Agentic Systems

**Technologies:**
- Google Gemini AI
- Python ecosystem
- LangChain framework
- MCP protocol inspiration

**Thank you to the organizers for this important challenge!**

---

*Last Updated: February 2026*