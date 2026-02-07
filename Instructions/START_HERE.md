# 🚀 GETTING STARTED - READ THIS FIRST!

## What You Have

A complete hackathon project for ArmorIQ: **Smart Expense Manager Agent**

A personal finance AI assistant that demonstrates:
- ✅ AI agent reasoning with Gemini
- ✅ Strict policy enforcement via MCP server
- ✅ Delegation with scoped authority
- ✅ Complete audit trail
- ✅ Automatic blocking of violations

---

## 📦 Quick Installation (5 Minutes)

### Step 1: Prerequisites
- Python 3.9+ installed
- pip package manager
- Internet connection

### Step 2: Setup Environment
```bash
# Navigate to project
cd smart-expense-agent

# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Get FREE Gemini API Key
1. Visit: https://aistudio.google.com/app/apikey
2. Sign in with Google
3. Click "Create API Key" (FREE!)
4. Copy the key

### Step 4: Configure
```bash
# Copy template
cp .env.example .env

# Edit .env and add your key:
# GEMINI_API_KEY=your_key_here
```

### Step 5: Run Demo!
```bash
python demo.py
```

---

## 📁 Project Structure

```
smart-expense-agent/
├── README.md              ← Project overview
├── PROJECT_SUMMARY.md     ← Complete submission doc
├── INSTALLATION.md        ← Detailed setup & troubleshooting
├── VIDEO_SCRIPT.md        ← 3-minute demo script
├── QUICKSTART.py          ← Quick start guide
│
├── requirements.txt       ← Dependencies
├── .env.example          ← Environment template
│
├── models.py             ← Data structures
├── policy_engine.py      ← Policy validation logic
├── mcp_server.py         ← MCP server (enforcement layer)
├── agent.py              ← AI agent (Gemini)
│
├── demo.py               ← Full demo (use for video)
└── interactive.py        ← Interactive testing
```

---

## 🎬 For Video Recording

### Option 1: Automated Demo (Recommended)
```bash
python demo.py
```
This runs through all scenarios automatically:
1. Introduction & Architecture
2. Success case (approved payment)
3. Blocked case (amount exceeded)
4. Blocked case (unauthorized merchant)
5. Delegation (approved & blocked)
6. Audit trail

### Option 2: Interactive Demo
```bash
python interactive.py
```
Test with your own requests in real-time.

---

## 🎯 Key Demo Points to Highlight

### 1. The Problem (0:30)
"AI agents need boundaries - unauthorized actions can harm users"

### 2. The Solution (0:30)
"Agent reasons freely, but MCP server enforces strict policies"

### 3. Demo Success (0:30)
Show: "Pay electricity bill ₹2,500" → ✅ Approved

### 4. Demo Blocked (0:30)
Show: "Pay ₹15,000 for laptop" → ❌ Blocked (exceeds limit)

### 5. Delegation (0:40)
Show: Spouse pays groceries → ✅ Approved
Show: Spouse tries electricity → ❌ Blocked (outside scope)

### 6. Audit Trail (0:20)
Show complete logging and traceability

---

## ✅ Testing Checklist

Before recording your video:

- [ ] Python 3.9+ installed (`python --version`)
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Gemini API key in .env file
- [ ] Test run successful (`python demo.py`)
- [ ] Terminal font size readable for recording
- [ ] Colors showing properly
- [ ] All scenarios complete without errors

---

## 📋 What to Submit

### 1. Video Demo (3 minutes)
- Record `python demo.py` running
- Add voice narration using VIDEO_SCRIPT.md
- Show architecture diagram
- Highlight key guarantees

### 2. Code Repository
- All files in smart-expense-agent/
- Include README.md
- Include PROJECT_SUMMARY.md

### 3. Documentation
- Already included in the project
- README.md explains everything
- PROJECT_SUMMARY.md for detailed submission

---

## 🆘 Troubleshooting

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "GEMINI_API_KEY not found"
Edit .env file and add your key (no spaces, no quotes)

### "API key not valid"
Get new key from https://aistudio.google.com/app/apikey

### More help?
See INSTALLATION.md for detailed troubleshooting

---

## 🎓 Understanding the Code

### Flow:
1. **User** makes request
2. **Agent** (agent.py) reasons using Gemini AI
3. **Agent** plans actions (but can't execute)
4. **MCP Server** (mcp_server.py) validates against policies
5. **Policy Engine** (policy_engine.py) checks all rules
6. **MCP Server** executes if valid, blocks if not
7. **Audit Log** records everything

### Key Files:
- `agent.py` - AI reasoning (Gemini)
- `mcp_server.py` - Enforcement layer
- `policy_engine.py` - Validation rules
- `models.py` - Data structures

---

## 💡 Tips for Best Results

### For Demo:
1. Run once before recording to cache dependencies
2. Increase terminal font size (16-18pt)
3. Use full screen terminal
4. Record in 1080p
5. Add title cards and annotations

### For Code Review:
- Well commented
- Clear separation of concerns
- Production-ready architecture
- Follows hackathon requirements exactly

### For Presentation:
- Focus on guarantees (not features)
- Show both success AND failure cases
- Emphasize delegation scenario
- Highlight audit trail

---

## 🏆 Why This Project Wins

✅ **Solves Real Problem:** AI agents need boundaries
✅ **Clear Architecture:** Agent vs MCP separation
✅ **Strong Guarantees:** Impossible to bypass policies
✅ **Great Demo:** Shows success, failure, and delegation
✅ **Well Documented:** Complete guides and comments
✅ **Production Ready:** Real Gemini API integration
✅ **Extensible:** Easy to add features

---

## 📞 Final Checklist

Before submitting:

- [ ] Video recorded (3 minutes)
- [ ] All code files included
- [ ] README.md complete
- [ ] PROJECT_SUMMARY.md included
- [ ] Demo runs successfully
- [ ] API key works
- [ ] All scenarios demonstrated

---

## 🎉 You're Ready!

Everything is set up. Just:
1. Get your Gemini API key
2. Run `python demo.py`
3. Record your screen
4. Add narration
5. Submit!

**Good luck with the hackathon! 🚀**

Questions? Check:
- README.md - Overview
- INSTALLATION.md - Setup help
- VIDEO_SCRIPT.md - Recording guide
- PROJECT_SUMMARY.md - Complete details