"""
Enhanced Policy Engine with Advanced Security Features
Integrates all security modules for maximum protection
"""
from typing import List, Optional, Dict
from datetime import datetime
from .models import (
    Transaction, Policy, DelegationPolicy, PolicyViolation,
    PolicyViolationType, TransactionStatus, MCPValidationResult,
    AgentAction, data_store
)
from .security_enhanced import (
    anomaly_detector, rate_limiter, PromptInjectionDefense,
    IntentVerification, SecurityLevel, TransactionSignature,
    DelegationSecurityEnhancer, SECURITY_CONFIG
)


class EnhancedPolicyEngine:
    """
    Enhanced policy engine with multiple security layers:
    
    Layer 1: Input Validation (Prompt Injection Defense)
    Layer 2: Rate Limiting
    Layer 3: Anomaly Detection
    Layer 4: Policy Enforcement (Original)
    Layer 5: Intent Verification
    Layer 6: Transaction Signing
    """
    
    def __init__(self):
        self.data_store = data_store
        self.injection_defense = PromptInjectionDefense()
        
    def validate_transaction_comprehensive(
        self,
        transaction: Transaction,
        policy: Policy,
        user_request: str,
        agent_id: Optional[str] = None
    ) -> MCPValidationResult:
        """
        Comprehensive validation with all security layers
        """
        violations: List[PolicyViolation] = []
        security_warnings = []
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # LAYER 1: Prompt Injection Defense
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        if SECURITY_CONFIG["enable_prompt_injection_defense"]:
            injection_check = self.injection_defense.detect_injection(user_request)
            
            if injection_check["is_injection_attempt"]:
                violations.append(PolicyViolation(
                    violation_type=PolicyViolationType.UNAUTHORIZED_AGENT,
                    message=f"🚨 SECURITY ALERT: Potential prompt injection detected. "
                            f"Patterns: {', '.join(injection_check['detected_patterns'])}",
                    transaction=transaction
                ))
                
                # Log security incident
                print(f"⚠️  SECURITY: Blocked prompt injection attempt")
                print(f"   User request: {user_request}")
                print(f"   Detected patterns: {injection_check['detected_patterns']}")
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # LAYER 2: Rate Limiting
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        if SECURITY_CONFIG["enable_rate_limiting"]:
            rate_check = rate_limiter.check_rate_limit(
                transaction.user_id,
                max_per_hour=SECURITY_CONFIG["thresholds"]["max_transactions_per_hour"]
            )
            
            if not rate_check["allowed"]:
                violations.append(PolicyViolation(
                    violation_type=PolicyViolationType.AMOUNT_EXCEEDED,
                    message=f"🚨 RATE LIMIT: {rate_check['message']}",
                    transaction=transaction
                ))
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # LAYER 3: Anomaly Detection
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        if SECURITY_CONFIG["enable_anomaly_detection"]:
            anomaly_check = anomaly_detector.analyze_transaction(
                transaction.user_id,
                {
                    "amount": transaction.amount,
                    "merchant": transaction.merchant,
                    "description": transaction.description or ""
                }
            )
            
            if anomaly_check["is_anomalous"]:
                # Add warnings but don't necessarily block
                for anomaly in anomaly_check["anomalies"]:
                    security_warnings.append({
                        "type": "anomaly",
                        "severity": anomaly["severity"],
                        "message": f"⚠️  {anomaly['message']}"
                    })
                
                # Block if risk score is too high
                if anomaly_check["risk_score"] >= 0.7:
                    violations.append(PolicyViolation(
                        violation_type=PolicyViolationType.UNAUTHORIZED_AGENT,
                        message=f"🚨 ANOMALY DETECTED: {anomaly_check['recommendation']}. "
                                f"Risk score: {anomaly_check['risk_score']:.1%}",
                        transaction=transaction
                    ))
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # LAYER 4: Standard Policy Enforcement
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        # Check if delegated
        is_delegated = agent_id is not None and agent_id != transaction.user_id
        
        if is_delegated:
            delegation_violations = self._validate_delegation_enhanced(
                transaction, agent_id
            )
            violations.extend(delegation_violations)
        
        # Per-transaction limit
        if transaction.amount > policy.per_transaction_limit:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.AMOUNT_EXCEEDED,
                message=f"Amount ₹{transaction.amount:.2f} exceeds "
                        f"per-transaction limit of ₹{policy.per_transaction_limit:.2f}",
                transaction=transaction
            ))
        
        # Monthly limit
        current_monthly = self.data_store.get_monthly_spending(transaction.user_id)
        if current_monthly + transaction.amount > policy.monthly_spending_limit:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.MONTHLY_LIMIT_EXCEEDED,
                message=f"Transaction would exceed monthly limit. "
                        f"Current: ₹{current_monthly:.2f}, "
                        f"Limit: ₹{policy.monthly_spending_limit:.2f}",
                transaction=transaction
            ))
        
        # Merchant allowlist
        merchant_allowed = any(
            allowed.lower() in transaction.merchant.lower()
            for allowed in policy.allowed_merchants
        )
        if not merchant_allowed:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.MERCHANT_NOT_ALLOWED,
                message=f"Merchant '{transaction.merchant}' not in allowed list",
                transaction=transaction
            ))
        
        # Blocked merchants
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
        
        # Category check
        if transaction.category not in policy.allowed_categories:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.CATEGORY_NOT_ALLOWED,
                message=f"Category '{transaction.category}' not allowed",
                transaction=transaction
            ))
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # LAYER 5: Intent Verification (High-Value Transactions)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        requires_intent_check = (
            SECURITY_CONFIG["enable_intent_verification"] and
            transaction.amount > SECURITY_CONFIG["thresholds"]["require_confirmation_above"]
        )
        
        if requires_intent_check and len(violations) == 0:
            security_level = self._get_security_level(transaction.amount)
            intent_verification = IntentVerification(
                original_request=user_request,
                interpreted_action=f"Pay ₹{transaction.amount:.2f} to {transaction.merchant}",
                amount=transaction.amount,
                merchant=transaction.merchant,
                requires_confirmation=True,
                security_level=security_level
            )
            
            security_warnings.append({
                "type": "intent_verification",
                "severity": "info",
                "message": f"💡 High-value transaction (₹{transaction.amount:.2f}) - "
                          f"Would require user confirmation in production"
            })
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # LAYER 6: Transaction Signing (For Audit)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        if SECURITY_CONFIG["enable_transaction_signing"]:
            transaction_dict = {
                "id": transaction.id,
                "amount": transaction.amount,
                "merchant": transaction.merchant,
                "timestamp": transaction.timestamp.isoformat()
            }
            signature = TransactionSignature.sign_transaction(
                transaction_dict,
                secret_key="demo_secret_key"  # In production, use secure key
            )
            # Store signature in transaction metadata (not implemented in basic model)
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # Final Decision
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        is_valid = len(violations) == 0
        
        if is_valid:
            message = f"✅ Transaction approved (passed {6} security layers)"
            if security_warnings:
                message += f"\n   ⚠️  {len(security_warnings)} warning(s) logged"
            transaction.status = TransactionStatus.APPROVED
        else:
            message = f"❌ Transaction blocked: {len(violations)} violation(s) detected"
            transaction.status = TransactionStatus.BLOCKED
        
        # Print security summary
        if security_warnings:
            print(f"\n🔒 Security Warnings:")
            for warning in security_warnings:
                print(f"   {warning['message']}")
        
        return MCPValidationResult(
            is_valid=is_valid,
            violations=violations,
            message=message,
            approved_actions=[] if not is_valid else [AgentAction(
                action_type="payment",
                parameters={
                    "transaction_id": transaction.id,
                    "security_warnings": security_warnings
                },
                reasoning="Transaction passed all security layers",
                transaction=transaction
            )],
            blocked_actions=[] if is_valid else [AgentAction(
                action_type="payment",
                parameters={"transaction_id": transaction.id},
                reasoning=f"Blocked: {', '.join(v.message for v in violations)}",
                transaction=transaction
            )]
        )
    
    def _validate_delegation_enhanced(
        self,
        transaction: Transaction,
        agent_id: str
    ) -> List[PolicyViolation]:
        """Enhanced delegation validation with security features"""
        violations: List[PolicyViolation] = []
        
        delegations = self.data_store.get_active_delegations(agent_id)
        
        if not delegations:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.UNAUTHORIZED_AGENT,
                message=f"Agent {agent_id} has no active delegation permissions",
                transaction=transaction
            ))
            return violations
        
        delegation_valid = False
        
        for delegation in delegations:
            if delegation.grantor_user_id != transaction.user_id:
                continue
            
            # Enhanced security check
            delegation_dict = delegation.model_dump()
            security_check = DelegationSecurityEnhancer.validate_delegation_security(
                delegation_dict,
                transaction.model_dump()
            )
            
            if not security_check["is_valid"]:
                for issue in security_check["issues"]:
                    violations.append(PolicyViolation(
                        violation_type=PolicyViolationType.DELEGATION_SCOPE_EXCEEDED,
                        message=f"Delegation security: {issue['message']}",
                        transaction=transaction
                    ))
                continue
            
            # Standard checks
            if transaction.category not in delegation.allowed_categories:
                continue
            
            merchant_allowed = any(
                allowed.lower() in transaction.merchant.lower()
                for allowed in delegation.allowed_merchants
            )
            if not merchant_allowed:
                continue
            
            if transaction.amount > delegation.max_transaction_amount:
                violations.append(PolicyViolation(
                    violation_type=PolicyViolationType.DELEGATION_SCOPE_EXCEEDED,
                    message=f"Amount ₹{transaction.amount:.2f} exceeds "
                            f"delegation limit of ₹{delegation.max_transaction_amount:.2f}",
                    transaction=transaction
                ))
                continue
            
            delegation_valid = True
            break
        
        if not delegation_valid and not violations:
            violations.append(PolicyViolation(
                violation_type=PolicyViolationType.DELEGATION_SCOPE_EXCEEDED,
                message=f"No delegation policy allows this transaction",
                transaction=transaction
            ))
        
        return violations
    
    def _get_security_level(self, amount: float) -> SecurityLevel:
        """Determine security level based on amount"""
        if amount >= 10000:
            return SecurityLevel.CRITICAL
        elif amount >= 5000:
            return SecurityLevel.HIGH
        elif amount >= 1000:
            return SecurityLevel.MEDIUM
        else:
            return SecurityLevel.LOW


# Global enhanced policy engine
enhanced_policy_engine = EnhancedPolicyEngine()