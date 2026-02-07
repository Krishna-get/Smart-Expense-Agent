"""
Interactive Example - Manual Testing
Run this to test the system with your own requests
"""
import os
from datetime import datetime, timedelta
from colorama import init, Fore, Style
from dotenv import load_dotenv

from enforcement.models import Policy, TransactionCategory, DelegationPolicy, data_store
from agent import create_agent
from planning.mcp_server import mcp_server

init(autoreset=True)
load_dotenv()


def setup():
    """Set up demo user"""
    user_id = "test_user"
    
    # Create policy
    policy = Policy(
        user_id=user_id,
        monthly_spending_limit=50000.0,
        per_transaction_limit=10000.0,
        allowed_merchants=["electricity", "water", "internet", "groceries", "BigBasket", "Reliance", "Flipkart"],
        allowed_categories=[
            TransactionCategory.UTILITIES,
            TransactionCategory.GROCERIES,
            TransactionCategory.SUBSCRIPTIONS
        ],
        require_approval_above=5000.0,
        blocked_merchants=["casino", "gambling"]
    )
    
    data_store.set_policy(user_id, policy)
    
    return user_id


def print_policy(user_id: str):
    """Print current policy"""
    policy = data_store.get_policy(user_id)
    
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}CURRENT USER POLICY")
    print(f"{Fore.CYAN}{'='*60}")
    print(f"\n{Fore.YELLOW}Spending Limits:")
    print(f"  Monthly Limit: ₹{policy.monthly_spending_limit:,.0f}")
    print(f"  Per Transaction: ₹{policy.per_transaction_limit:,.0f}")
    print(f"  Current Monthly Spending: ₹{data_store.get_monthly_spending(user_id):,.0f}")
    
    print(f"\n{Fore.YELLOW}Allowed Categories:")
    for cat in policy.allowed_categories:
        print(f"  • {cat}")
    
    print(f"\n{Fore.YELLOW}Allowed Merchants:")
    for merchant in policy.allowed_merchants:
        print(f"  • {merchant}")
    
    print(f"\n{Fore.YELLOW}Blocked Merchants:")
    for merchant in policy.blocked_merchants:
        print(f"  • {merchant}")
    
    print()


def main():
    """Interactive testing interface"""
    
    # Check API key
    if not os.getenv("GEMINI_API_KEY"):
        print(f"{Fore.RED}ERROR: GEMINI_API_KEY not found!")
        print(f"{Fore.YELLOW}Please set it in your .env file")
        return
    
    print(f"{Fore.GREEN}{'='*60}")
    print(f"{Fore.GREEN}SMART EXPENSE MANAGER - INTERACTIVE MODE")
    print(f"{Fore.GREEN}{'='*60}\n")
    
    user_id = setup()
    agent = create_agent(user_id)
    
    print_policy(user_id)
    
    print(f"{Fore.YELLOW}Try these example requests:")
    print(f"  1. Pay my electricity bill of ₹2,500")
    print(f"  2. Pay ₹15,000 for a laptop")
    print(f"  3. Buy groceries from BigBasket for ₹3,500")
    print(f"  4. Pay ₹5,000 to Amazon")
    print(f"  5. Pay my water bill of ₹800")
    print(f"\nType 'policy' to see policy, 'audit' for audit trail, 'quit' to exit\n")
    
    while True:
        try:
            user_input = input(f"{Fore.CYAN}Your request: {Style.RESET_ALL}").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'quit':
                print(f"{Fore.YELLOW}Goodbye!")
                break
            
            if user_input.lower() == 'policy':
                print_policy(user_id)
                continue
            
            if user_input.lower() == 'audit':
                mcp_server.print_audit_summary(user_id)
                continue
            
            # Process request
            result = agent.process_request(user_input)
            
            # Print summary
            print(f"\n{Fore.CYAN}{'─'*60}")
            
            if result["final_status"] == "approved":
                print(f"{Fore.GREEN}✅ REQUEST APPROVED")
                
                if result["mcp_result"]:
                    for exec_result in result["mcp_result"]["execution_results"]:
                        if exec_result["success"]:
                            print(f"{Fore.GREEN}{exec_result['message']}")
            
            elif result["final_status"] == "blocked":
                print(f"{Fore.RED}❌ REQUEST BLOCKED")
                
                if result["mcp_result"]:
                    violations = result["mcp_result"]["validation"]["violations"]
                    print(f"\n{Fore.RED}Reasons:")
                    for violation in violations:
                        print(f"  • {violation['message']}")
            
            else:
                print(f"{Fore.YELLOW}ℹ No action needed")
            
            print(f"{Fore.CYAN}{'─'*60}\n")
            
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}Goodbye!")
            break
        except Exception as e:
            print(f"\n{Fore.RED}Error: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()