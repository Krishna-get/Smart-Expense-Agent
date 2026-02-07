"""
Smart Expense Manager Agent
Uses Gemini AI for reasoning and planning, but ALL actions go through MCP server
"""
import os
import json
from typing import Optional, List
from datetime import datetime
from dotenv import load_dotenv
import google.generativeai as genai
from colorama import init, Fore, Style

from enforcement.models import (
    Transaction, TransactionCategory, AgentAction,
    AgentResponse, data_store
)
from planning.mcp_server import validate_and_execute

# Initialize
init(autoreset=True)
load_dotenv()

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")

if not GEMINI_API_KEY:
    print(f"{Fore.RED}ERROR: GEMINI_API_KEY not found in .env file")
    print(f"{Fore.YELLOW}Get your free API key from: https://aistudio.google.com/app/apikey")
    exit(1)

genai.configure(api_key=GEMINI_API_KEY)


class ExpenseManagerAgent:
    """
    AI Agent for managing expenses and bills.
    
    Key Design:
    - Agent REASONS and PLANS freely
    - Agent CANNOT execute actions directly
    - ALL real-world actions go through MCP server
    - MCP server enforces policies and blocks violations
    """
    
    def __init__(self, user_id: str, agent_id: Optional[str] = None):
        self.user_id = user_id
        self.agent_id = agent_id or user_id  # For primary agent, agent_id = user_id
        self.model = genai.GenerativeModel(GEMINI_MODEL)
        self.data_store = data_store
        
        print(f"{Fore.GREEN}🤖 Agent initialized for user: {user_id}")
        if self.agent_id != self.user_id:
            print(f"{Fore.YELLOW}   Delegated agent: {agent_id}")
    
    def process_request(self, user_request: str) -> dict:
        """
        Process a user request.
        
        Flow:
        1. Agent analyzes request using AI
        2. Agent plans actions (reasoning freely)
        3. Agent submits actions to MCP server
        4. MCP server validates and executes (or blocks)
        
        Args:
            user_request: Natural language request from user
            
        Returns:
            dict with agent response and MCP results
        """
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}AGENT - Processing User Request")
        print(f"{Fore.CYAN}{'='*60}")
        print(f"Request: {user_request}")
        
        # Get user's policy to inform reasoning
        policy = self.data_store.get_policy(self.user_id)
        policy_context = ""
        if policy:
            policy_context = f"""
User's Current Policy:
- Monthly spending limit: ₹{policy.monthly_spending_limit}
- Per transaction limit: ₹{policy.per_transaction_limit}
- Allowed merchants: {', '.join(policy.allowed_merchants)}
- Allowed categories: {', '.join(policy.allowed_categories)}
- Current monthly spending: ₹{self.data_store.get_monthly_spending(self.user_id)}
"""
        
        # Build prompt for Gemini
        prompt = self._build_prompt(user_request, policy_context)
        
        print(f"\n{Fore.YELLOW}Agent is reasoning...")
        
        # Get agent's reasoning and plan from Gemini
        response = self.model.generate_content(prompt)
        agent_response = self._parse_agent_response(response.text, user_request)
        
        print(f"\n{Fore.GREEN}Agent Reasoning:")
        print(f"{agent_response.reasoning}")
        
        print(f"\n{Fore.GREEN}Planned Actions: {len(agent_response.planned_actions)}")
        for i, action in enumerate(agent_response.planned_actions, 1):
            print(f"  {i}. {action.action_type}")
            if action.transaction:
                print(f"     ₹{action.transaction.amount:.2f} to {action.transaction.merchant}")
        
        # Submit to MCP server for validation and execution
        if agent_response.planned_actions:
            print(f"\n{Fore.YELLOW}Submitting to MCP server for validation...")
            
            mcp_result = validate_and_execute(
                user_id=self.user_id,
                actions=agent_response.planned_actions,
                user_request=user_request,
                agent_reasoning=agent_response.reasoning,
                agent_id=self.agent_id
            )
            
            return {
                "agent_response": agent_response.model_dump(),
                "mcp_result": mcp_result,
                "final_status": "approved" if mcp_result["validation"]["is_valid"] else "blocked"
            }
        else:
            return {
                "agent_response": agent_response.model_dump(),
                "mcp_result": None,
                "final_status": "no_action"
            }
    
    def _build_prompt(self, user_request: str, policy_context: str) -> str:
        """Build prompt for Gemini"""
        return f"""You are a personal expense manager AI assistant. Your job is to help users manage their bills and expenses.

{policy_context}

User Request: {user_request}

Your task:
1. Understand what the user wants
2. Plan the necessary actions
3. Output your response in JSON format

IMPORTANT RULES:
- You can ONLY suggest actions, you CANNOT execute them
- All actions will be validated by a policy enforcement system
- Be specific about amounts, merchants, and categories
- If the request seems to violate policies, still plan it - the MCP server will block it

Categories available: utilities, groceries, subscriptions, shopping, entertainment, healthcare, transport, other

Output format (JSON):
{{
  "reasoning": "Your step-by-step reasoning about the request",
  "actions": [
    {{
      "action_type": "payment",
      "transaction": {{
        "amount": <number>,
        "merchant": "<merchant name>",
        "category": "<category>",
        "description": "<description>"
      }},
      "reasoning": "Why this action is needed"
    }}
  ]
}}

Respond ONLY with valid JSON, no additional text.
"""
    
    def _parse_agent_response(self, response_text: str, user_request: str) -> AgentResponse:
        """Parse Gemini's JSON response into AgentResponse object"""
        try:
            # Clean response text
            response_text = response_text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
            
            # Parse JSON
            data = json.loads(response_text)
            
            # Build actions
            planned_actions = []
            for action_data in data.get("actions", []):
                transaction = None
                if "transaction" in action_data:
                    trans_data = action_data["transaction"]
                    transaction = Transaction(
                        amount=float(trans_data["amount"]),
                        merchant=trans_data["merchant"],
                        category=TransactionCategory(trans_data["category"]),
                        description=trans_data.get("description", ""),
                        user_id=self.user_id,
                        agent_id=self.agent_id
                    )
                
                action = AgentAction(
                    action_type=action_data["action_type"],
                    parameters=action_data.get("parameters", {}),
                    reasoning=action_data.get("reasoning", ""),
                    transaction=transaction
                )
                planned_actions.append(action)
            
            return AgentResponse(
                user_request=user_request,
                reasoning=data.get("reasoning", ""),
                planned_actions=planned_actions,
                requires_mcp_validation=True
            )
            
        except Exception as e:
            print(f"{Fore.RED}Error parsing agent response: {e}")
            print(f"{Fore.YELLOW}Raw response: {response_text}")
            
            # Return a default response
            return AgentResponse(
                user_request=user_request,
                reasoning=f"Error parsing response: {e}",
                planned_actions=[],
                requires_mcp_validation=False
            )


def create_agent(user_id: str, agent_id: Optional[str] = None) -> ExpenseManagerAgent:
    """Factory function to create an agent"""
    return ExpenseManagerAgent(user_id, agent_id)


if __name__ == "__main__":
    print(f"{Fore.GREEN}Expense Manager Agent Ready")
    print(f"{Fore.YELLOW}Import and use: agent = create_agent(user_id)")