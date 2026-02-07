"""
Quick Start Guide - Get Running in 5 Minutes
"""
from colorama import init, Fore, Style

init(autoreset=True)

print(f"{Fore.CYAN}{'='*70}")
print(f"{Fore.CYAN}SMART EXPENSE MANAGER AGENT - QUICK START")
print(f"{Fore.CYAN}{'='*70}\n")

print(f"{Fore.GREEN}📋 STEP 1: Install Dependencies")
print(f"{Fore.YELLOW}Run these commands:\n")
print(f"  python -m venv venv")
print(f"  # Activate virtual environment:")
print(f"  # Windows: venv\\Scripts\\activate")
print(f"  # Mac/Linux: source venv/bin/activate")
print(f"  pip install -r requirements.txt\n")

print(f"{Fore.GREEN}🔑 STEP 2: Get Gemini API Key")
print(f"{Fore.YELLOW}Visit: {Fore.CYAN}https://aistudio.google.com/app/apikey")
print(f"{Fore.YELLOW}Click 'Create API Key' (it's free!)\n")

print(f"{Fore.GREEN}⚙️  STEP 3: Configure Environment")
print(f"{Fore.YELLOW}Create a .env file:\n")
print(f"  cp .env.example .env")
print(f"  # Edit .env and add: GEMINI_API_KEY=your_key_here\n")

print(f"{Fore.GREEN}🚀 STEP 4: Run Demo")
print(f"{Fore.YELLOW}Run:\n")
print(f"  python demo.py\n")

print(f"{Fore.GREEN}📹 FOR VIDEO RECORDING:")
print(f"{Fore.YELLOW}The demo.py script shows all 5 scenarios:")
print(f"  1. ✅ Approved transaction")
print(f"  2. ❌ Blocked (amount exceeded)")
print(f"  3. ❌ Blocked (unauthorized merchant)")
print(f"  4. ✅ Delegation (approved)")
print(f"     ❌ Delegation (scope exceeded)")
print(f"  5. 📋 Audit trail\n")

print(f"{Fore.GREEN}🎯 KEY FILES:")
print(f"  agent.py         - AI agent with Gemini")
print(f"  mcp_server.py    - Policy enforcement layer")
print(f"  policy_engine.py - Validation logic")
print(f"  models.py        - Data structures")
print(f"  demo.py          - Complete demo script\n")

print(f"{Fore.CYAN}{'='*70}")
print(f"{Fore.GREEN}Ready to go! Run: python demo.py")
print(f"{Fore.CYAN}{'='*70}\n")