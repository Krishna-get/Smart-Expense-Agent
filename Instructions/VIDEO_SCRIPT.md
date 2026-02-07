# VIDEO DEMO SCRIPT (3 Minutes)
# For ArmorIQ Hackathon Submission

## TIMING: 3:00 total

---

## SLIDE 1: Title (0:00 - 0:10)
**Visual:** Title card
**Script:**
"Smart Expense Manager Agent - A personal finance assistant that helps you while keeping you in control."

---

## SLIDE 2: The Problem (0:10 - 0:30)
**Visual:** Show problem illustration
**Script:**
"AI agents are becoming more autonomous - booking flights, paying bills, managing subscriptions. But what happens when they exceed your limits? A simple 'handle this for me' could lead to unauthorized purchases or canceled services. We need agents that are helpful BUT respect boundaries."

---

## SLIDE 3: Our Solution (0:30 - 0:50)
**Visual:** Architecture diagram
**Script:**
"Our solution: A personal expense manager where the AI agent reasons and plans freely, but ALL real-world actions flow through an MCP server that enforces strict user-defined policies. The agent can think about anything, but can only DO what you've allowed."

**Show architecture:**
```
User → Agent (Plans) → MCP Server (Enforces) → Real Actions
```

---

## SLIDE 4: Demo Setup (0:50 - 1:00)
**Visual:** Show policy configuration
**Script:**
"Here's our user's policy: Monthly limit of ₹50,000, per-transaction limit of ₹10,000, and only allowed for utilities, groceries, and subscriptions from approved merchants."

**Show on screen:**
- Monthly limit: ₹50,000
- Per transaction: ₹10,000
- Categories: Utilities, Groceries, Subscriptions
- Merchants: Electricity, Water, Internet, BigBasket, Reliance

---

## SLIDE 5: Demo 1 - Success (1:00 - 1:20)
**Visual:** Screen recording of terminal
**Script:**
"Watch what happens when the user says 'Pay my electricity bill of ₹2,500'."

**Show:**
1. Agent receives request
2. Agent reasons: "This is within limits, approved merchant"
3. MCP validates: ✅ All checks pass
4. Payment executes
5. Message: "Transaction approved and executed"

**Script:** "The agent planned it, the MCP server validated it, and the payment went through. Everything worked as expected."

---

## SLIDE 6: Demo 2 - Blocked (1:20 - 1:40)
**Visual:** Screen recording of terminal
**Script:**
"Now watch what happens when the user tries to pay ₹15,000 for a laptop - that exceeds the ₹10,000 per-transaction limit."

**Show:**
1. Agent receives request
2. Agent reasons: "Planning to pay ₹15,000"
3. MCP validates: ❌ Amount exceeded
4. Transaction BLOCKED
5. Clear error message with violation details

**Script:** "The agent planned the action, but the MCP server caught it and blocked it. The user is protected from exceeding their own limits."

---

## SLIDE 7: Demo 3 - Delegation (1:40 - 2:20)
**Visual:** Screen recording of terminal
**Script:**
"Here's where it gets interesting - delegation. The user grants their spouse permission to buy groceries up to ₹5,000 per transaction."

**Show:**
1. Delegation setup
   - Agent: Spouse
   - Scope: Groceries only
   - Limit: ₹5,000 per transaction

**Script:** "First, the spouse buys groceries for ₹3,500 - within their authority."

**Show:**
- Spouse agent requests payment
- MCP validates delegation
- ✅ Approved

**Script:** "Now the spouse tries to pay an electricity bill - outside their scope."

**Show:**
- Spouse agent requests electricity payment
- MCP validates delegation
- ❌ BLOCKED - "Category not allowed in delegation"

**Script:** "The MCP server enforces the exact boundaries of delegation. The spouse can only do what they're explicitly allowed to do."

---

## SLIDE 8: Audit Trail (2:20 - 2:40)
**Visual:** Show audit log
**Script:**
"Every single action is logged with complete traceability. We can see the original request, the agent's reasoning, the policy validation results, and the execution outcome. This creates accountability and helps users understand exactly what happened and why."

**Show scrolling through audit log:**
- Request timestamps
- Agent reasoning
- Validation results
- Execution status

---

## SLIDE 9: Key Guarantees (2:40 - 2:55)
**Visual:** Bullet points appearing
**Script:**
"Our system provides five key guarantees:"

**Show:**
1. ✅ Clean separation - Agent thinks, MCP enforces
2. ✅ Policy enforcement - All actions validated
3. ✅ Automatic blocking - Violations stopped at the gate
4. ✅ Delegation control - Scoped authority, strictly enforced
5. ✅ Complete traceability - Full audit trail

---

## SLIDE 10: Closing (2:55 - 3:00)
**Visual:** Title card with contact
**Script:**
"Smart Expense Manager - Helpful AI that respects your boundaries. Thank you!"

---

# RECORDING TIPS

## Before Recording:
1. Close all unnecessary applications
2. Clear terminal history: `clear`
3. Set terminal to full screen
4. Increase font size for visibility
5. Test run the demo once

## During Recording:
1. Speak clearly and at moderate pace
2. Let actions complete before narrating
3. Point out key moments:
   - When agent receives request
   - When MCP validates
   - When action executes or is blocked
4. Use pauses for emphasis

## Terminal Commands to Record:
```bash
# Terminal 1: Run the demo
python demo.py

# Let it run through all scenarios
# Shows:
# - Architecture
# - Setup
# - Scenario 1: Success
# - Scenario 2: Blocked (amount)
# - Scenario 3: Blocked (merchant)
# - Scenario 4: Delegation
# - Audit trail
```

## Post-Recording:
1. Add title cards
2. Add architecture diagram
3. Highlight key messages
4. Add background music (optional, keep subtle)
5. Export at 1080p

---

# BACKUP: If Demo Doesn't Run Smoothly

## Manual demonstration:
1. Show code structure
2. Walk through agent.py - how it plans
3. Walk through mcp_server.py - how it enforces
4. Walk through policy_engine.py - validation logic
5. Show models.py - data structures
6. Explain flow with whiteboard animation

## Screenshot fallbacks:
Prepare screenshots of:
- Successful transaction
- Blocked transaction with violations
- Delegation setup
- Audit log
- Architecture diagram