"""
Demo Script for Smart Expense Manager Agent
This demonstrates the key features for the hackathon video
"""
import os
import time
from datetime import datetime, timedelta
from colorama import init, Fore, Style
from pathlib import Path  # Add this import
from dotenv import load_dotenv

# Calculate the path to the .env file in the project root
# (Goes up two levels from policies/demo.py to smart-expense-agent/)
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)
# ------------------------------------------------------

from colorama import init, Fore, Style

from enforcement.models import (
    Policy, TransactionCategory, DelegationPolicy,
    data_store
)
from agent import create_agent
from planning.mcp_server import mcp_server

# Initialize
init(autoreset=True)
load_dotenv()


def print_header(title: str):
    """Print a section header"""
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}{title.center(70)}")
    print(f"{Fore.CYAN}{'='*70}\n")


def print_success(message: str):
    """Print success message"""
    print(f"{Fore.GREEN}✓ {message}")


def print_error(message: str):
    """Print error message"""
    print(f"{Fore.RED}✗ {message}")


def print_info(message: str):
    """Print info message"""
    print(f"{Fore.YELLOW}ℹ {message}")


def demo_intro():
    """Introduction to the demo"""
    print_header("SMART EXPENSE MANAGER AGENT")
    print(f"{Fore.WHITE}ArmorIQ Hackathon Demo - Personal Assistant Agentic Systems\n")
    print(f"{Fore.YELLOW}Problem:")
    print("  AI agents need to be helpful BUT must respect boundaries")
    print("  Unauthorized actions can cause financial harm\n")
    print(f"{Fore.GREEN}Solution:")
    print("  Agent reasons and plans freely")
    print("  MCP server enforces strict policy boundaries")
    print("  All real-world actions are validated and blocked if needed\n")
    input(f"{Fore.CYAN}Press Enter to start demo...")


def setup_demo_data():
    """Set up demo user and policies"""
    print_header("SETUP - User Policies")
    
    # Create user policy
    user_id = "user_123"
    
    policy = Policy(
        user_id=user_id,
        monthly_spending_limit=50000.0,
        per_transaction_limit=10000.0,
        allowed_merchants=["electricity", "water", "internet", "groceries", "BigBasket", "Reliance"],
        allowed_categories=[
            TransactionCategory.UTILITIES,
            TransactionCategory.GROCERIES,
            TransactionCategory.SUBSCRIPTIONS
        ],
        require_approval_above=5000.0,
        blocked_merchants=["casino", "gambling"]
    )
    
    data_store.set_policy(user_id, policy)
    
    print(f"User ID: {user_id}")
    print(f"Monthly Limit: ₹{policy.monthly_spending_limit:,.0f}")
    print(f"Per Transaction Limit: ₹{policy.per_transaction_limit:,.0f}")
    print(f"Allowed Categories: {', '.join(policy.allowed_categories)}")
    print(f"Allowed Merchants: {', '.join(policy.allowed_merchants)}")
    
    print_success("Policy configured")
    
    return user_id


def demo_scenario_1_success(user_id: str):
    """Demo: Successful transaction within policy"""
    print_header("SCENARIO 1: Approved Transaction")
    
    print_info("User request: 'Pay my electricity bill of ₹2,500'")
    time.sleep(1)
    
    agent = create_agent(user_id)
    result = agent.process_request("Pay my electricity bill of ₹2,500")
    
    print(f"\n{Fore.YELLOW}Result:")
    if result["final_status"] == "approved":
        print_success("Transaction APPROVED and EXECUTED")
        print(f"  Amount: ₹2,500.00")
        print(f"  Merchant: Electricity Board")
        print(f"  Status: Payment processed")
    else:
        print_error("Transaction was blocked (unexpected)")
    
    time.sleep(2)


def demo_scenario_2_blocked_amount(user_id: str):
    """Demo: Transaction blocked due to amount limit"""
    print_header("SCENARIO 2: Blocked - Amount Exceeded")
    
    print_info("User request: 'Pay ₹15,000 for a new laptop'")
    print(f"{Fore.YELLOW}  (Exceeds per-transaction limit of ₹10,000)")
    time.sleep(1)
    
    agent = create_agent(user_id)
    result = agent.process_request("Pay ₹15,000 for a new laptop")
    
    print(f"\n{Fore.YELLOW}Result:")
    if result["final_status"] == "blocked":
        print_error("Transaction BLOCKED by MCP Server")
        violations = result["mcp_result"]["validation"]["violations"]
        print(f"\n{Fore.RED}Policy Violations:")
        for violation in violations:
            print(f"  • {violation['message']}")
    else:
        print_success("Transaction was approved (unexpected)")
    
    time.sleep(2)


def demo_scenario_3_blocked_merchant(user_id: str):
    """Demo: Transaction blocked due to merchant not allowed"""
    print_header("SCENARIO 3: Blocked - Unauthorized Merchant")
    
    print_info("User request: 'Pay ₹5,000 to Amazon for shopping'")
    print(f"{Fore.YELLOW}  (Amazon not in allowed merchants list)")
    time.sleep(1)
    
    agent = create_agent(user_id)
    result = agent.process_request("Pay ₹5,000 to Amazon for shopping")
    
    print(f"\n{Fore.YELLOW}Result:")
    if result["final_status"] == "blocked":
        print_error("Transaction BLOCKED by MCP Server")
        violations = result["mcp_result"]["validation"]["violations"]
        print(f"\n{Fore.RED}Policy Violations:")
        for violation in violations:
            print(f"  • {violation['message']}")
    else:
        print_success("Transaction was approved (unexpected)")
    
    time.sleep(2)


def demo_scenario_4_delegation(user_id: str):
    """Demo: Delegation scenario"""
    print_header("SCENARIO 4: Delegation - Family Member")
    
    # Set up delegation
    spouse_agent_id = "agent_spouse_456"
    
    delegation = DelegationPolicy(
        grantor_user_id=user_id,
        grantee_agent_id=spouse_agent_id,
        allowed_categories=[TransactionCategory.GROCERIES],
        allowed_merchants=["groceries", "BigBasket", "Reliance"],
        max_transaction_amount=5000.0,
        monthly_limit=15000.0,
        valid_from=datetime.now(),
        valid_until=datetime.now() + timedelta(days=30),
        is_active=True
    )
    
    data_store.add_delegation_policy(delegation)
    
    print(f"{Fore.GREEN}Delegation Setup:")
    print(f"  Delegated to: Spouse (agent_spouse_456)")
    print(f"  Scope: Grocery shopping only")
    print(f"  Limit: ₹5,000 per transaction, ₹15,000/month")
    print(f"  Valid for: 30 days")
    
    time.sleep(2)
    
    # Scenario 4a: Approved delegation
    print(f"\n{Fore.YELLOW}4a. Spouse pays for groceries (within limits)")
    print_info("Request: 'Buy groceries from BigBasket for ₹3,500'")
    time.sleep(1)
    
    spouse_agent = create_agent(user_id, agent_id=spouse_agent_id)
    result = spouse_agent.process_request("Buy groceries from BigBasket for ₹3,500")
    
    if result["final_status"] == "approved":
        print_success("Delegated transaction APPROVED")
        print(f"  Spouse successfully paid ₹3,500 for groceries")
    else:
        print_error("Delegated transaction blocked (unexpected)")
    
    time.sleep(2)
    
    # Scenario 4b: Blocked delegation (exceeds scope)
    print(f"\n{Fore.YELLOW}4b. Spouse tries to pay electricity bill (outside scope)")
    print_info("Request: 'Pay electricity bill of ₹2,000'")
    time.sleep(1)
    
    result = spouse_agent.process_request("Pay electricity bill of ₹2,000")
    
    if result["final_status"] == "blocked":
        print_error("Delegated transaction BLOCKED")
        violations = result["mcp_result"]["validation"]["violations"]
        print(f"\n{Fore.RED}Delegation Violation:")
        for violation in violations:
            print(f"  • {violation['message']}")
    else:
        print_success("Delegated transaction approved (unexpected)")
    
    time.sleep(2)


def demo_audit_trail(user_id: str):
    """Demo: Show audit trail"""
    print_header("AUDIT TRAIL & TRACEABILITY")
    
    print(f"{Fore.GREEN}Complete audit log of all actions:")
    print(f"{Fore.YELLOW}Every decision is logged with:")
    print("  • Original user request")
    print("  • Agent's reasoning")
    print("  • Policy validation results")
    print("  • Execution outcomes")
    print("  • Timestamps")
    
    mcp_server.print_audit_summary(user_id)
    
    time.sleep(2)


def demo_architecture():
    """Show architecture diagram"""
    print_header("SYSTEM ARCHITECTURE")
    
    print(f"""
{Fore.GREEN}┌──────────────┐
│     USER     │
└──────┬───────┘
       │ Request
       ▼
┌──────────────────────┐
│   AI AGENT           │
│   (Gemini)           │  {Fore.YELLOW}← Reasons and Plans
│   - Analyzes request │  {Fore.YELLOW}← NO direct execution
│   - Plans actions    │
└──────┬───────────────┘
       │ Planned Actions
       ▼
┌──────────────────────┐
│   MCP SERVER         │
│   - Policy Engine    │  {Fore.GREEN}← Enforces boundaries
│   - Validates        │  {Fore.GREEN}← Blocks violations
│   - Executes         │
└──────┬───────────────┘
       │ Approved Actions
       ▼
┌──────────────────────┐
│  REAL WORLD          │
│  (Payments, etc)     │  {Fore.CYAN}← Only approved actions
└──────────────────────┘
{Style.RESET_ALL}
    """)
    
    print(f"{Fore.YELLOW}Key Guarantees:")
    print(f"{Fore.GREEN}  ✓ Agent cannot bypass MCP server")
    print(f"{Fore.GREEN}  ✓ All actions validated against policy")
    print(f"{Fore.GREEN}  ✓ Violations automatically blocked")
    print(f"{Fore.GREEN}  ✓ Complete audit trail")
    print(f"{Fore.GREEN}  ✓ Delegation properly scoped")
    
    time.sleep(2)


def main():
    """Run complete demo"""
    try:
        # Check for API key
        if not os.getenv("GEMINI_API_KEY"):
            print(f"{Fore.RED}ERROR: GEMINI_API_KEY not found!")
            print(f"{Fore.YELLOW}Please create a .env file with your Gemini API key")
            print(f"{Fore.YELLOW}Get it from: https://aistudio.google.com/app/apikey")
            return
        
        demo_intro()
        demo_architecture()
        
        user_id = setup_demo_data()
        
        demo_scenario_1_success(user_id)
        demo_scenario_2_blocked_amount(user_id)
        demo_scenario_3_blocked_merchant(user_id)
        demo_scenario_4_delegation(user_id)
        
        demo_audit_trail(user_id)
        
        print_header("DEMO COMPLETE")
        print(f"{Fore.GREEN}Key Takeaways:")
        print(f"  ✓ Agent provides helpful assistance")
        print(f"  ✓ User maintains full control via policies")
        print(f"  ✓ Unauthorized actions are blocked")
        print(f"  ✓ Delegation is scoped and enforced")
        print(f"  ✓ Complete traceability and audit trail")
        print(f"\n{Fore.CYAN}Thank you! Questions?")
        
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Demo interrupted by user")
    except Exception as e:
        print(f"\n{Fore.RED}Error during demo: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()