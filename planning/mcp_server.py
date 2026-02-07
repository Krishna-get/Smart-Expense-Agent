"""
MCP Server - Model Context Protocol Server
This server acts as the enforcement layer between agent reasoning and real-world actions.
ALL real-world actions (payments, subscriptions, etc.) MUST go through this server.
"""
import os
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv
from colorama import init, Fore, Style

from enforcement.models import (
    Transaction, AgentAction, ExecutionResult,
    TransactionStatus, data_store, AuditLog
)
from enforcement.policy_engine import policy_engine

# Initialize colorama for colored output
init(autoreset=True)

# Load environment variables
load_dotenv()


class MCPServer:
    """
    MCP Server that enforces policies and executes approved actions.
    
    Key responsibilities:
    1. Receive action requests from agents
    2. Validate against user policies
    3. Block unauthorized actions
    4. Execute approved actions
    5. Maintain audit trail
    """
    
    def __init__(self):
        self.policy_engine = policy_engine
        self.data_store = data_store
        self.mock_payments = os.getenv("ENABLE_MOCK_PAYMENTS", "true").lower() == "true"
        
        print(f"{Fore.GREEN}🔒 MCP Server initialized")
        print(f"{Fore.YELLOW}   Mock payments: {self.mock_payments}")
    
    def process_agent_request(
        self,
        user_id: str,
        actions: list,
        user_request: str,
        agent_reasoning: str,
        agent_id: Optional[str] = None
    ) -> dict:
        """
        Process a request from an agent.
        
        Flow:
        1. Validate actions against policy
        2. Block any violations
        3. Execute approved actions
        4. Log everything for audit
        
        Args:
            user_id: ID of the user on whose behalf action is requested
            actions: List of AgentAction objects
            user_request: Original user request
            agent_reasoning: Agent's reasoning for the actions
            agent_id: ID of the agent making request (for delegation)
            
        Returns:
            dict with validation results and execution outcomes
        """
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}MCP SERVER - Processing Request")
        print(f"{Fore.CYAN}{'='*60}")
        print(f"User ID: {user_id}")
        print(f"Agent ID: {agent_id or 'Primary Agent'}")
        print(f"Actions: {len(actions)}")
        
        # Convert dict actions to AgentAction objects if needed
        agent_actions = []
        for action in actions:
            if isinstance(action, dict):
                agent_actions.append(AgentAction(**action))
            else:
                agent_actions.append(action)
        
        # CRITICAL: Validate all actions against policy
        validation_result = self.policy_engine.validate_agent_actions(
            agent_actions,
            user_id,
            agent_id
        )
        
        print(f"\n{Fore.YELLOW}Policy Validation Results:")
        print(f"  Valid: {validation_result.is_valid}")
        print(f"  Approved Actions: {len(validation_result.approved_actions)}")
        print(f"  Blocked Actions: {len(validation_result.blocked_actions)}")
        
        # Display violations
        if validation_result.violations:
            print(f"\n{Fore.RED}Policy Violations Detected:")
            for i, violation in enumerate(validation_result.violations, 1):
                print(f"  {i}. [{violation.violation_type}] {violation.message}")
        
        # Execute approved actions
        execution_results = []
        for action in validation_result.approved_actions:
            result = self._execute_action(action, user_id)
            execution_results.append(result)
        
        # Log blocked actions
        for action in validation_result.blocked_actions:
            execution_results.append(ExecutionResult(
                success=False,
                message=f"Action blocked by policy: {action.action_type}",
                transaction=action.transaction
            ))
        
        # Create audit log
        audit_log = AuditLog(
            user_id=user_id,
            agent_id=agent_id,
            action_type="agent_request",
            user_request=user_request,
            agent_reasoning=agent_reasoning,
            mcp_validation_result=validation_result,
            execution_result=execution_results[0] if execution_results else None,
            transaction=validation_result.approved_actions[0].transaction 
                       if validation_result.approved_actions else None
        )
        self.data_store.add_audit_log(audit_log)
        
        print(f"\n{Fore.GREEN}✓ Audit log created: {audit_log.id}")
        
        return {
            "validation": validation_result.model_dump(),
            "execution_results": [r.model_dump() for r in execution_results],
            "audit_log_id": audit_log.id
        }
    
    def _execute_action(self, action: AgentAction, user_id: str) -> ExecutionResult:
        """
        Execute an approved action.
        In demo mode, this simulates the action.
        In production, this would integrate with real payment systems.
        """
        print(f"\n{Fore.GREEN}Executing Action: {action.action_type}")
        
        if action.action_type == "payment" and action.transaction:
            return self._execute_payment(action.transaction, user_id)
        
        return ExecutionResult(
            success=False,
            message=f"Unknown action type: {action.action_type}"
        )
    
    def _execute_payment(self, transaction: Transaction, user_id: str) -> ExecutionResult:
        """
        Execute a payment transaction.
        In demo mode, simulates payment. In production, calls payment API.
        """
        if self.mock_payments:
            # Simulate payment processing
            print(f"  💳 Simulating payment...")
            print(f"  Amount: ₹{transaction.amount:.2f}")
            print(f"  Merchant: {transaction.merchant}")
            print(f"  Category: {transaction.category}")
            
            # Update transaction status
            transaction.status = TransactionStatus.EXECUTED
            
            # Update monthly spending
            self.data_store.update_monthly_spending(user_id, transaction.amount)
            
            # Store transaction
            self.data_store.add_transaction(transaction)
            
            return ExecutionResult(
                success=True,
                message=f"Payment of ₹{transaction.amount:.2f} to {transaction.merchant} executed successfully",
                transaction=transaction
            )
        else:
            # In production, integrate with real payment gateway
            return ExecutionResult(
                success=False,
                message="Real payment integration not configured"
            )
    
    def get_audit_trail(self, user_id: str) -> list:
        """Get audit trail for a user"""
        return [
            log for log in self.data_store.audit_logs
            if log.user_id == user_id
        ]
    
    def print_audit_summary(self, user_id: str):
        """Print a summary of audit logs for debugging"""
        logs = self.get_audit_trail(user_id)
        
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}AUDIT TRAIL - User: {user_id}")
        print(f"{Fore.CYAN}{'='*60}")
        
        for log in logs:
            print(f"\n{Fore.YELLOW}Log ID: {log.id}")
            print(f"Timestamp: {log.timestamp}")
            print(f"Request: {log.user_request}")
            print(f"Agent Reasoning: {log.agent_reasoning[:100]}...")
            print(f"Validation: {'✓ PASSED' if log.mcp_validation_result.is_valid else '✗ BLOCKED'}")
            
            if log.execution_result:
                print(f"Execution: {'✓ SUCCESS' if log.execution_result.success else '✗ FAILED'}")
                print(f"Result: {log.execution_result.message}")


# Standalone server functions for API-like usage
mcp_server = MCPServer()


def validate_and_execute(
    user_id: str,
    actions: list,
    user_request: str,
    agent_reasoning: str,
    agent_id: Optional[str] = None
):
    """Main entry point for agent requests"""
    return mcp_server.process_agent_request(
        user_id, actions, user_request, agent_reasoning, agent_id
    )


def get_audit_trail(user_id: str):
    """Get audit trail for user"""
    return mcp_server.get_audit_trail(user_id)


if __name__ == "__main__":
    print(f"{Fore.GREEN}MCP Server ready to accept requests")
    print(f"{Fore.YELLOW}In production, this would run as a service")
    print(f"{Fore.YELLOW}For demo, import and use validate_and_execute()")