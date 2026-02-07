"""
Policy Engine - Validates transactions against user-defined policies
This is the core enforcement layer that prevents unauthorized actions
"""
from typing import List, Optional
from datetime import datetime
from .models import (
    Transaction, Policy, DelegationPolicy, PolicyViolation,
    PolicyViolationType, TransactionStatus, MCPValidationResult,
    AgentAction, data_store
)


class PolicyEngine:
    """
    Policy enforcement engine that validates all actions against user rules.
    This is the critical security layer - all real-world actions MUST pass through here.
    """
    
    def __init__(self):
        self.data_store = data_store
    
    def validate_transaction(
        self,
        transaction: Transaction,
        policy: Policy,
        agent_id: Optional[str] = None
    ) -> MCPValidationResult:
        """
        Validate a transaction against policy rules.
        Returns validation result with any violations found.
        """
        violations: List[PolicyViolation] = []
        
        # Check if this is a delegated action
        is_delegated = agent_id is not None and agent_id != transaction.user_id
        
        if is_delegated:
            # Validate delegation permissions
            delegation_violations = self._validate_delegation(
                transaction, agent_id
            )
            violations.extend(delegation_violations)
        
        # Check per-transaction limit
        if transaction.amount > policy.per_transaction_limit:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.AMOUNT_EXCEEDED,
                message=f"Transaction amount ₹{transaction.amount:.2f} exceeds "
                        f"per-transaction limit of ₹{policy.per_transaction_limit:.2f}",
                transaction=transaction
            ))
        
        # Check monthly spending limit
        current_monthly = self.data_store.get_monthly_spending(transaction.user_id)
        if current_monthly + transaction.amount > policy.monthly_spending_limit:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.MONTHLY_LIMIT_EXCEEDED,
                message=f"Transaction would exceed monthly limit. "
                        f"Current: ₹{current_monthly:.2f}, "
                        f"Limit: ₹{policy.monthly_spending_limit:.2f}, "
                        f"Attempted: ₹{transaction.amount:.2f}",
                transaction=transaction
            ))
        
        # Check merchant allowlist
        merchant_allowed = any(
            allowed.lower() in transaction.merchant.lower()
            for allowed in policy.allowed_merchants
        )
        if not merchant_allowed:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.MERCHANT_NOT_ALLOWED,
                message=f"Merchant '{transaction.merchant}' is not in allowed list: "
                        f"{', '.join(policy.allowed_merchants)}",
                transaction=transaction
            ))
        
        # Check blocked merchants
        merchant_blocked = any(
            blocked.lower() in transaction.merchant.lower()
            for blocked in policy.blocked_merchants
        )
        if merchant_blocked:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.MERCHANT_NOT_ALLOWED,
                message=f"Merchant '{transaction.merchant}' is explicitly blocked",
                transaction=transaction
            ))
        
        # Check category allowlist
        if transaction.category not in policy.allowed_categories:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.CATEGORY_NOT_ALLOWED,
                message=f"Category '{transaction.category}' is not allowed. "
                        f"Allowed categories: {', '.join(policy.allowed_categories)}",
                transaction=transaction
            ))
        
        # Determine if valid
        is_valid = len(violations) == 0
        
        if is_valid:
            message = f"✅ Transaction approved: ₹{transaction.amount:.2f} to {transaction.merchant}"
            transaction.status = TransactionStatus.APPROVED
        else:
            message = f"❌ Transaction blocked: {len(violations)} policy violation(s)"
            transaction.status = TransactionStatus.BLOCKED
        
        return MCPValidationResult(
            is_valid=is_valid,
            violations=violations,
            message=message,
            approved_actions=[] if not is_valid else [AgentAction(
                action_type="payment",
                parameters={"transaction_id": transaction.id},
                reasoning="Transaction passed all policy checks",
                transaction=transaction
            )],
            blocked_actions=[] if is_valid else [AgentAction(
                action_type="payment",
                parameters={"transaction_id": transaction.id},
                reasoning=f"Blocked due to: {', '.join(v.message for v in violations)}",
                transaction=transaction
            )]
        )
    
    def _validate_delegation(
        self,
        transaction: Transaction,
        agent_id: str
    ) -> List[PolicyViolation]:
        """
        Validate that a delegated agent has permission to perform this action.
        This ensures delegation boundaries are strictly enforced.
        """
        violations: List[PolicyViolation] = []
        
        # Get active delegations for this agent
        delegations = self.data_store.get_active_delegations(agent_id)
        
        if not delegations:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.UNAUTHORIZED_AGENT,
                message=f"Agent {agent_id} has no active delegation permissions",
                transaction=transaction
            ))
            return violations
        
        # Check if any delegation allows this transaction
        delegation_valid = False
        
        for delegation in delegations:
            # Check if grantor matches transaction user
            if delegation.grantor_user_id != transaction.user_id:
                continue
            
            # Check category
            if transaction.category not in delegation.allowed_categories:
                continue
            
            # Check merchant
            merchant_allowed = any(
                allowed.lower() in transaction.merchant.lower()
                for allowed in delegation.allowed_merchants
            )
            if not merchant_allowed:
                continue
            
            # Check amount limits
            if transaction.amount > delegation.max_transaction_amount:
                violations.append(PolicyViolation(
                    violation_type=PolicyViolationType.DELEGATION_SCOPE_EXCEEDED,
                    message=f"Transaction amount ₹{transaction.amount:.2f} exceeds "
                            f"delegation limit of ₹{delegation.max_transaction_amount:.2f}",
                    transaction=transaction
                ))
                continue
            
            # Check monthly delegation limit
            # (In real implementation, track delegation-specific spending)
            
            # If we reach here, delegation is valid
            delegation_valid = True
            break
        
        if not delegation_valid and not violations:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.DELEGATION_SCOPE_EXCEEDED,
                message=f"No delegation policy allows this transaction",
                transaction=transaction
            ))
        
        return violations
    
    def validate_agent_actions(
        self,
        actions: List[AgentAction],
        user_id: str,
        agent_id: Optional[str] = None
    ) -> MCPValidationResult:
        """
        Validate multiple agent actions.
        All actions must pass validation for the result to be valid.
        """
        all_violations: List[PolicyViolation] = []
        approved: List[AgentAction] = []
        blocked: List[AgentAction] = []
        
        policy = self.data_store.get_policy(user_id)
        if not policy:
            return MCPValidationResult(
                is_valid=False,
                violations=[],
                message=f"No policy found for user {user_id}",
                approved_actions=[],
                blocked_actions=actions
            )
        
        for action in actions:
            if action.action_type == "payment" and action.transaction:
                result = self.validate_transaction(
                    action.transaction,
                    policy,
                    agent_id
                )
                
                if result.is_valid:
                    approved.append(action)
                else:
                    blocked.append(action)
                    all_violations.extend(result.violations)
        
        is_valid = len(blocked) == 0
        
        if is_valid:
            message = f"✅ All {len(approved)} action(s) approved"
        else:
            message = f"❌ {len(blocked)} action(s) blocked, {len(approved)} approved"
        
        return MCPValidationResult(
            is_valid=is_valid,
            violations=all_violations,
            message=message,
            approved_actions=approved,
            blocked_actions=blocked
        )


# Global policy engine instance
policy_engine = PolicyEngine()