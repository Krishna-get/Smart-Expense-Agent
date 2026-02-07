"""
Data models for the Smart Expense Manager Agent
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum
import uuid


class TransactionStatus(str, Enum):
    """Status of a transaction"""
    PENDING = "pending"
    APPROVED = "approved"
    BLOCKED = "blocked"
    EXECUTED = "executed"
    FAILED = "failed"


class TransactionCategory(str, Enum):
    """Categories for transactions"""
    UTILITIES = "utilities"
    GROCERIES = "groceries"
    SUBSCRIPTIONS = "subscriptions"
    SHOPPING = "shopping"
    ENTERTAINMENT = "entertainment"
    HEALTHCARE = "healthcare"
    TRANSPORT = "transport"
    OTHER = "other"


class PolicyViolationType(str, Enum):
    """Types of policy violations"""
    AMOUNT_EXCEEDED = "amount_exceeded"
    MERCHANT_NOT_ALLOWED = "merchant_not_allowed"
    CATEGORY_NOT_ALLOWED = "category_not_allowed"
    MONTHLY_LIMIT_EXCEEDED = "monthly_limit_exceeded"
    UNAUTHORIZED_AGENT = "unauthorized_agent"
    DELEGATION_SCOPE_EXCEEDED = "delegation_scope_exceeded"


class Transaction(BaseModel):
    """Represents a financial transaction"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    amount: float
    merchant: str
    category: TransactionCategory
    description: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    status: TransactionStatus = TransactionStatus.PENDING
    user_id: str
    agent_id: Optional[str] = None
    
    class Config:
        use_enum_values = True


class Policy(BaseModel):
    """User-defined policy for transaction controls"""
    user_id: str
    monthly_spending_limit: float
    per_transaction_limit: float
    allowed_merchants: List[str]
    allowed_categories: List[TransactionCategory]
    require_approval_above: float
    blocked_merchants: List[str] = Field(default_factory=list)
    
    class Config:
        use_enum_values = True


class DelegationPolicy(BaseModel):
    """Delegation policy allowing another agent to act on behalf of user"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    grantor_user_id: str  # User granting permission
    grantee_agent_id: str  # Agent receiving permission
    allowed_categories: List[TransactionCategory]
    allowed_merchants: List[str]
    max_transaction_amount: float
    monthly_limit: float
    valid_from: datetime
    valid_until: datetime
    is_active: bool = True
    
    class Config:
        use_enum_values = True


class PolicyViolation(BaseModel):
    """Represents a policy violation"""
    violation_type: PolicyViolationType
    message: str
    transaction: Transaction
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        use_enum_values = True


class AgentAction(BaseModel):
    """Represents an action planned by the agent"""
    action_type: str  # e.g., "payment", "subscription_cancel", etc.
    parameters: Dict[str, Any]
    reasoning: str
    transaction: Optional[Transaction] = None


class AgentResponse(BaseModel):
    """Response from the agent including reasoning and planned actions"""
    user_request: str
    reasoning: str
    planned_actions: List[AgentAction]
    requires_mcp_validation: bool = True


class MCPValidationResult(BaseModel):
    """Result of MCP server validation"""
    is_valid: bool
    violations: List[PolicyViolation] = Field(default_factory=list)
    message: str
    approved_actions: List[AgentAction] = Field(default_factory=list)
    blocked_actions: List[AgentAction] = Field(default_factory=list)


class ExecutionResult(BaseModel):
    """Result of action execution"""
    success: bool
    message: str
    transaction: Optional[Transaction] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class AuditLog(BaseModel):
    """Audit log entry for traceability"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.now)
    user_id: str
    agent_id: Optional[str] = None
    action_type: str
    user_request: str
    agent_reasoning: str
    mcp_validation_result: MCPValidationResult
    execution_result: Optional[ExecutionResult] = None
    transaction: Optional[Transaction] = None


# In-memory storage for demo purposes
class DataStore:
    """Simple in-memory data store for demo"""
    def __init__(self):
        self.transactions: List[Transaction] = []
        self.policies: Dict[str, Policy] = {}
        self.delegation_policies: List[DelegationPolicy] = []
        self.audit_logs: List[AuditLog] = []
        self.monthly_spending: Dict[str, float] = {}  # user_id -> total spent this month
        
    def add_transaction(self, transaction: Transaction):
        """Add a transaction to the store"""
        self.transactions.append(transaction)
        
    def add_audit_log(self, log: AuditLog):
        """Add an audit log entry"""
        self.audit_logs.append(log)
        
    def get_policy(self, user_id: str) -> Optional[Policy]:
        """Get policy for a user"""
        return self.policies.get(user_id)
    
    def set_policy(self, user_id: str, policy: Policy):
        """Set policy for a user"""
        self.policies[user_id] = policy
        
    def add_delegation_policy(self, delegation: DelegationPolicy):
        """Add a delegation policy"""
        self.delegation_policies.append(delegation)
        
    def get_active_delegations(self, grantee_agent_id: str) -> List[DelegationPolicy]:
        """Get active delegations for an agent"""
        now = datetime.now()
        return [
            d for d in self.delegation_policies
            if d.grantee_agent_id == grantee_agent_id
            and d.is_active
            and d.valid_from <= now <= d.valid_until
        ]
    
    def update_monthly_spending(self, user_id: str, amount: float):
        """Update monthly spending for a user"""
        current = self.monthly_spending.get(user_id, 0.0)
        self.monthly_spending[user_id] = current + amount
        
    def get_monthly_spending(self, user_id: str) -> float:
        """Get current monthly spending for a user"""
        return self.monthly_spending.get(user_id, 0.0)


# Global data store instance
data_store = DataStore()