# Installation & Troubleshooting Guide

## Complete Installation Steps

### 1. System Requirements
- Python 3.9 or higher
- pip (Python package manager)
- Internet connection
- ~100MB free disk space

### 2. Verify Python Installation
```bash
python --version
# Should show: Python 3.9.x or higher

# If not installed, download from: https://www.python.org/downloads/
```

### 3. Create Project Directory
```bash
mkdir smart-expense-agent
cd smart-expense-agent
```

### 4. Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate it:
# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate

# You should see (venv) in your terminal prompt
```

### 5. Install Dependencies
```bash
# Make sure you're in the virtual environment
pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt

# This will install:
# - google-generativeai (for Gemini API)
# - python-dotenv (for environment variables)
# - pydantic (for data validation)
# - langchain (for agent framework)
# - colorama (for colored output)
# - and other dependencies
```

### 6. Get Gemini API Key

#### Option 1: Free Gemini API Key (Recommended)
1. Go to: https://aistudio.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key (starts with "AIza...")

#### Option 2: Alternative Models
If you prefer, the code also works with:
- gemini-1.5-flash
- gemini-1.5-pro
- gemini-2.0-flash-exp (default)

### 7. Configure Environment
```bash
# Copy example environment file
cp .env.example .env

# Edit .env file:
# Windows: notepad .env
# Mac/Linux: nano .env

# Add your API key:
GEMINI_API_KEY=your_actual_api_key_here
```

### 8. Test Installation
```bash
# Quick test
python -c "import google.generativeai as genai; print('✓ Gemini installed')"
python -c "from models import Policy; print('✓ Models working')"
python -c "from agent import create_agent; print('✓ Agent working')"

# If all three print ✓, you're ready!
```

### 9. Run Demo
```bash
python demo.py
```

---

## Common Issues & Solutions

### Issue 1: "ModuleNotFoundError: No module named 'google.generativeai'"

**Solution:**
```bash
# Make sure virtual environment is activated
# You should see (venv) in your prompt

# Reinstall
pip install google-generativeai --upgrade
```

### Issue 2: "GEMINI_API_KEY not found"

**Solution:**
```bash
# Check if .env file exists
ls -la | grep .env

# If not, create it:
cp .env.example .env

# Edit and add your key:
# Windows: notepad .env
# Mac/Linux: nano .env

# Make sure there are no spaces:
# CORRECT: GEMINI_API_KEY=AIza...
# WRONG:   GEMINI_API_KEY = AIza...
# WRONG:   GEMINI_API_KEY="AIza..."
```

### Issue 3: "API key not valid"

**Solution:**
1. Verify key is copied correctly (no extra spaces)
2. Check key hasn't expired
3. Try creating a new key
4. Make sure you're using the API key, not OAuth credentials

### Issue 4: "ImportError: cannot import name 'X'"

**Solution:**
```bash
# Reinstall all dependencies
pip uninstall -r requirements.txt -y
pip install -r requirements.txt
```

### Issue 5: Virtual environment issues on Windows

**Solution:**
```bash
# If activation fails, try:
python -m venv venv --without-pip
venv\Scripts\activate
python -m ensurepip

# Or use PowerShell instead of CMD:
# In PowerShell, if you get execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
venv\Scripts\Activate.ps1
```

### Issue 6: "Rate limit exceeded" or quota errors

**Solution:**
1. Free tier has limits - wait a few minutes
2. If consistently hitting limits, the code includes retry logic
3. Consider upgrading to paid tier if needed
4. For demo, reduce number of test runs

### Issue 7: Dependencies conflict

**Solution:**
```bash
# Create fresh virtual environment
deactivate
rm -rf venv
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Issue 8: Colorama colors not showing (Windows)

**Solution:**
```bash
# Windows 10+: Enable ANSI colors
# Run this in PowerShell as admin:
Set-ItemProperty HKCU:\Console VirtualTerminalLevel -Type DWORD 1

# Or just install:
pip install colorama
# Colorama auto-initializes on Windows
```

---

## Platform-Specific Notes

### Windows
- Use Command Prompt or PowerShell
- Activate venv: `venv\Scripts\activate`
- Path separator: backslash `\`

### Mac/Linux
- Use Terminal
- Activate venv: `source venv/bin/activate`
- Path separator: forward slash `/`
- May need to use `python3` instead of `python`

---

## Testing Your Setup

### Quick Test Script
Create a file `test_setup.py`:

```python
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ GEMINI_API_KEY not found in .env")
    exit(1)

print("✓ API key found")

try:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    response = model.generate_content("Say 'Hello'")
    print("✓ Gemini API working")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"❌ API error: {e}")
    exit(1)

print("\n✅ All systems ready!")
```

Run it:
```bash
python test_setup.py
```

---

## Getting Help

If you're still stuck:

1. **Check Requirements:**
   - Python 3.9+: `python --version`
   - pip installed: `pip --version`
   - Virtual environment activated: Look for `(venv)` in prompt

2. **Check Files:**
   ```bash
   ls -la
   # Should see:
   # - requirements.txt
   # - .env
   # - agent.py
   # - mcp_server.py
   # - models.py
   # - policy_engine.py
   # - demo.py
   ```

3. **Check API Key:**
   ```bash
   # Print your .env file (safe - key is hidden by default)
   cat .env
   # Should show: GEMINI_API_KEY=AIza...
   ```

4. **Run with Debug:**
   ```bash
   # Add debug flag
   LOG_LEVEL=DEBUG python demo.py
   ```

---

## Quick Reference Commands

```bash
# Setup
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API key

# Run
python demo.py

# Deactivate venv when done
deactivate
```

---

## Success Checklist

- [ ] Python 3.9+ installed
- [ ] Virtual environment created and activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] .env file created with valid GEMINI_API_KEY
- [ ] Test script runs successfully
- [ ] demo.py starts without errors

If all checked, you're ready to demo! 🚀