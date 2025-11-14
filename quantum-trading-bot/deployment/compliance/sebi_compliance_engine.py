# SEBI Compliance Automation System
# Phase 4: Scale - Regulatory Compliance
# Handles all SEBI requirements for algorithmic trading

import json
import logging
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import hashlib
import smtplib
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart

class ComplianceLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class TradeType(Enum):
    EQUITY = "equity"
    DERIVATIVE = "derivative"
    COMMODITY = "commodity"
    CURRENCY = "currency"

@dataclass
class ComplianceRule:
    rule_id: str
    name: str
    description: str
    level: ComplianceLevel
    category: str
    regulation_ref: str

@dataclass
class TradingTransaction:
    transaction_id: str
    timestamp: datetime
    client_id: str
    symbol: str
    quantity: int
    price: float
    trade_type: TradeType
    order_type: str
    algorithm_id: str
    strategy_name: str
    ip_address: str
    user_agent: str
    risk_parameters: Dict[str, Any]

@dataclass
class ComplianceViolation:
    rule_id: str
    transaction_id: str
    violation_type: str
    severity: ComplianceLevel
    description: str
    timestamp: datetime
    auto_corrected: bool
    human_review_required: bool

class SEBIComplianceEngine:
    """SEBI Compliance Engine for Algorithmic Trading"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.violations: List[ComplianceViolation] = []
        self.compliance_rules = self._load_compliance_rules()
        self.notification_config = config.get('notifications', {})
        
    def _load_compliance_rules(self) -> List[ComplianceRule]:
        """Load SEBI compliance rules"""
        return [
            # Order-to-Trade Ratio (OTR) Rules
            ComplianceRule(
                rule_id="SEBI_001",
                name="Order-to-Trade Ratio Compliance",
                description="Ensure OTR does not exceed 40:1 for algorithmic trading",
                level=ComplianceLevel.HIGH,
                category="trade_ratio",
                regulation_ref="SEBI/MRD/DoMS/Arith/35/2013"
            ),
            
            # Message Rate Limiting
            ComplianceRule(
                rule_id="SEBI_002",
                name="Message Rate Limiting",
                description="Limit message rate to 2000 messages per second",
                level=ComplianceLevel.HIGH,
                category="message_rate",
                regulation_ref="SEBI/MRD/DoMS/Arith/35/2013"
            ),
            
            # Circuit Limit Checks
            ComplianceRule(
                rule_id="SEBI_003",
                name="Circuit Limit Violation",
                description="Ensure orders do not violate circuit limits",
                level=ComplianceLevel.CRITICAL,
                category="price_limits",
                regulation_ref="SEBI/DoMS/Arith/35/2013"
            ),
            
            # Price Band Compliance
            ComplianceRule(
                rule_id="SEBI_004",
                name="Price Band Compliance",
                description="Orders must be within ±5% of previous closing price",
                level=ComplianceLevel.HIGH,
                category="price_limits",
                regulation_ref="SEBI/DoMS/Arith/35/2013"
            ),
            
            # Client Risk Limits
            ComplianceRule(
                rule_id="SEBI_005",
                name="Client Risk Limit Violation",
                description="Ensure client exposure does not exceed limits",
                level=ComplianceLevel.CRITICAL,
                category="risk_management",
                regulation_ref="SEBI/DoMS/Arith/35/2013"
            ),
            
            # Algorithm Validation
            ComplianceRule(
                rule_id="SEBI_006",
                name="Algorithm Validation",
                description="Algorithm must be validated before deployment",
                level=ComplianceLevel.CRITICAL,
                category="algorithm_validation",
                regulation_ref="SEBI/MRD/DoMS/Arith/35/2013"
            ),
            
            # Log Maintenance
            ComplianceRule(
                rule_id="SEBI_007",
                name="Transaction Log Maintenance",
                description="Maintain complete transaction logs for 5 years",
                level=ComplianceLevel.MEDIUM,
                category="record_keeping",
                regulation_ref="SEBI/DoMS/Arith/35/2013"
            ),
            
            # Market Surveillance
            ComplianceRule(
                rule_id="SEBI_008",
                name="Market Surveillance",
                description="Monitor for market manipulation indicators",
                level=ComplianceLevel.HIGH,
                category="market_surveillance",
                regulation_ref="SEBI/DoMS/Arith/35/2013"
            ),
            
            # Position Limits
            ComplianceRule(
                rule_id="SEBI_009",
                name="Position Limit Violation",
                description="Ensure position limits are not exceeded",
                level=ComplianceLevel.CRITICAL,
                category="position_limits",
                regulation_ref="SEBI/DoMS/Arith/35/2013"
            ),
            
            # Latency Requirements
            ComplianceRule(
                rule_id="SEBI_010",
                name="Latency Compliance",
                description="System latency must not exceed 3 milliseconds",
                level=ComplianceLevel.MEDIUM,
                category="performance",
                regulation_ref="SEBI/MRD/DoMS/Arith/35/2013"
            )
        ]
    
    async def validate_transaction(self, transaction: TradingTransaction) -> List[ComplianceViolation]:
        """Validate a trading transaction against SEBI rules"""
        violations = []
        
        # Rule 1: Order-to-Trade Ratio
        if await self._check_order_trade_ratio(transaction):
            violations.append(ComplianceViolation(
                rule_id="SEBI_001",
                transaction_id=transaction.transaction_id,
                violation_type="OTR_EXCEEDED",
                severity=ComplianceLevel.HIGH,
                description="Order-to-Trade ratio exceeds 40:1 limit",
                timestamp=datetime.utcnow(),
                auto_corrected=False,
                human_review_required=True
            ))
        
        # Rule 2: Message Rate Limiting
        if await self._check_message_rate(transaction):
            violations.append(ComplianceViolation(
                rule_id="SEBI_002",
                transaction_id=transaction.transaction_id,
                violation_type="MESSAGE_RATE_EXCEEDED",
                severity=ComplianceLevel.HIGH,
                description="Message rate exceeds 2000 messages per second",
                timestamp=datetime.utcnow(),
                auto_corrected=True,
                human_review_required=False
            ))
        
        # Rule 3: Circuit Limit Checks
        if await self._check_circuit_limits(transaction):
            violations.append(ComplianceViolation(
                rule_id="SEBI_003",
                transaction_id=transaction.transaction_id,
                violation_type="CIRCUIT_LIMIT_VIOLATION",
                severity=ComplianceLevel.CRITICAL,
                description="Order violates circuit limit boundaries",
                timestamp=datetime.utcnow(),
                auto_corrected=True,
                human_review_required=False
            ))
        
        # Rule 4: Price Band Compliance
        if await self._check_price_band(transaction):
            violations.append(ComplianceViolation(
                rule_id="SEBI_004",
                transaction_id=transaction.transaction_id,
                violation_type="PRICE_BAND_VIOLATION",
                severity=ComplianceLevel.HIGH,
                description="Order price outside allowed band",
                timestamp=datetime.utcnow(),
                auto_corrected=True,
                human_review_required=False
            ))
        
        # Rule 5: Client Risk Limits
        if await self._check_client_risk_limits(transaction):
            violations.append(ComplianceViolation(
                rule_id="SEBI_005",
                transaction_id=transaction.transaction_id,
                violation_type="RISK_LIMIT_EXCEEDED",
                severity=ComplianceLevel.CRITICAL,
                description="Client risk limit exceeded",
                timestamp=datetime.utcnow(),
                auto_corrected=True,
                human_review_required=True
            ))
        
        # Rule 6: Algorithm Validation
        if not await self._validate_algorithm(transaction.algorithm_id):
            violations.append(ComplianceViolation(
                rule_id="SEBI_006",
                transaction_id=transaction.transaction_id,
                violation_type="ALGORITHM_NOT_VALIDATED",
                severity=ComplianceLevel.CRITICAL,
                description="Algorithm not validated by SEBI",
                timestamp=datetime.utcnow(),
                auto_corrected=False,
                human_review_required=True
            ))
        
        # Rule 9: Position Limits
        if await self._check_position_limits(transaction):
            violations.append(ComplianceViolation(
                rule_id="SEBI_009",
                transaction_id=transaction.transaction_id,
                violation_type="POSITION_LIMIT_EXCEEDED",
                severity=ComplianceLevel.CRITICAL,
                description="Position limit exceeded",
                timestamp=datetime.utcnow(),
                auto_corrected=True,
                human_review_required=True
            ))
        
        # Rule 8: Market Surveillance
        if await self._check_market_surveillance(transaction):
            violations.append(ComplianceViolation(
                rule_id="SEBI_008",
                transaction_id=transaction.transaction_id,
                violation_type="MARKET_MANIPULATION_INDICATOR",
                severity=ComplianceLevel.HIGH,
                description="Market manipulation indicator detected",
                timestamp=datetime.utcnow(),
                auto_corrected=False,
                human_review_required=True
            ))
        
        self.violations.extend(violations)
        return violations
    
    async def _check_order_trade_ratio(self, transaction: TradingTransaction) -> bool:
        """Check if OTR ratio is within limits"""
        # Get orders and trades for the last hour
        hour_ago = datetime.utcnow() - timedelta(hours=1)
        
        # This would connect to your database to get actual counts
        # For demo purposes, we'll simulate the check
        orders_count = 1000  # Simulated
        trades_count = 20    # Simulated
        
        if trades_count > 0:
            otr_ratio = orders_count / trades_count
            return otr_ratio > 40  # SEBI limit
        
        return False
    
    async def _check_message_rate(self, transaction: TradingTransaction) -> bool:
        """Check if message rate is within limits"""
        # Check messages per second for the client
        # This would integrate with your message broker
        messages_per_second = 2500  # Simulated
        return messages_per_second > 2000  # SEBI limit
    
    async def _check_circuit_limits(self, transaction: TradingTransaction) -> bool:
        """Check if order violates circuit limits"""
        # This would connect to exchange APIs to get current circuit limits
        symbol = transaction.symbol
        
        # Simulated circuit limits (would come from exchange)
        circuit_limit_upper = 2550.0
        circuit_limit_lower = 2450.0
        
        price = transaction.price
        return price < circuit_limit_lower or price > circuit_limit_upper
    
    async def _check_price_band(self, transaction: TradingTransaction) -> bool:
        """Check if order price is within allowed band"""
        # Get previous closing price (would come from market data)
        previous_close = 2500.0  # Simulated
        
        # SEBI allows ±5% from previous closing price
        min_price = previous_close * 0.95
        max_price = previous_close * 1.05
        
        price = transaction.price
        return price < min_price or price > max_price
    
    async def _check_client_risk_limits(self, transaction: TradingTransaction) -> bool:
        """Check if transaction violates client risk limits"""
        # Get client's current exposure
        # This would connect to your risk management system
        current_exposure = 950000.0  # Simulated
        risk_limit = 1000000.0       # Simulated
        
        # Calculate additional exposure from this transaction
        additional_exposure = transaction.quantity * transaction.price
        
        return (current_exposure + additional_exposure) > risk_limit
    
    async def _validate_algorithm(self, algorithm_id: str) -> bool:
        """Check if algorithm is validated by SEBI"""
        # This would connect to your algorithm registry/database
        # Check if algorithm has been validated and approved
        validated_algorithms = ["ALGO_001", "ALGO_002", "ALGO_003"]  # Simulated
        return algorithm_id in validated_algorithms
    
    async def _check_position_limits(self, transaction: TradingTransaction) -> bool:
        """Check if position limits are exceeded"""
        # This would connect to your position management system
        # Get current position and calculate post-trade position
        current_position = 5000  # Simulated
        position_limit = 10000   # Simulated
        
        if transaction.quantity > 0:  # Buy order
            new_position = current_position + transaction.quantity
        else:  # Sell order
            new_position = abs(current_position - abs(transaction.quantity))
        
        return new_position > position_limit
    
    async def _check_market_surveillance(self, transaction: TradingTransaction) -> bool:
        """Check for market manipulation indicators"""
        # Check for patterns that might indicate manipulation
        # This would analyze trading patterns, volume, timing, etc.
        
        # Example checks:
        # 1. Unusual trading volume
        # 2. Circular trading patterns
        # 3. Price manipulation attempts
        # 4. Spoofing behavior
        
        # For demo purposes, simulate surveillance check
        surveillance_flags = await self._analyze_trading_patterns(transaction)
        return len(surveillance_flags) > 0
    
    async def _analyze_trading_patterns(self, transaction: TradingTransaction) -> List[str]:
        """Analyze trading patterns for manipulation indicators"""
        flags = []
        
        # Example pattern analysis
        # 1. Check if order is part of circular trading
        # 2. Check for wash trading patterns
        # 3. Check for layering/spoofing
        
        # For demo, simulate some checks
        if transaction.quantity == 1:  # Minimal quantity
            flags.append("minimal_quantity_trade")
        
        if abs(transaction.price - 2500) < 1:  # Price at specific level
            flags.append("price_concentration")
        
        return flags
    
    async def generate_compliance_report(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Generate compliance report for a date range"""
        violations_in_period = [
            v for v in self.violations
            if start_date <= v.timestamp <= end_date
        ]
        
        # Categorize violations by severity
        critical_violations = [v for v in violations_in_period if v.severity == ComplianceLevel.CRITICAL]
        high_violations = [v for v in violations_in_period if v.severity == ComplianceLevel.HIGH]
        medium_violations = [v for v in violations_in_period if v.severity == ComplianceLevel.MEDIUM]
        
        # Calculate compliance metrics
        total_transactions = 10000  # Would come from your trading system
        compliance_rate = ((total_transactions - len(violations_in_period)) / total_transactions) * 100
        
        report = {
            "report_id": hashlib.md5(f"{start_date.isoformat()}{end_date.isoformat()}".encode()).hexdigest(),
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            },
            "summary": {
                "total_transactions": total_transactions,
                "total_violations": len(violations_in_period),
                "compliance_rate": round(compliance_rate, 2),
                "critical_violations": len(critical_violations),
                "high_violations": len(high_violations),
                "medium_violations": len(medium_violations)
            },
            "violations_by_category": {},
            "rule_compliance": {},
            "auto_corrections": {
                "total_auto_corrected": len([v for v in violations_in_period if v.auto_corrected]),
                "requiring_human_review": len([v for v in violations_in_period if v.human_review_required])
            },
            "generated_at": datetime.utcnow().isoformat(),
            "regulatory_submission_ready": len(critical_violations) == 0
        }
        
        # Group violations by category
        for violation in violations_in_period:
            rule = next((r for r in self.compliance_rules if r.rule_id == violation.rule_id), None)
            if rule:
                category = rule.category
                if category not in report["violations_by_category"]:
                    report["violations_by_category"][category] = 0
                report["violations_by_category"][category] += 1
        
        # Calculate compliance rate by rule
        for rule in self.compliance_rules:
            rule_violations = [v for v in violations_in_period if v.rule_id == rule.rule_id]
            rule_compliance_rate = ((total_transactions - len(rule_violations)) / total_transactions) * 100
            report["rule_compliance"][rule.rule_id] = {
                "rule_name": rule.name,
                "compliance_rate": round(rule_compliance_rate, 2),
                "violations": len(rule_violations),
                "severity": rule.level.value
            }
        
        return report
    
    async def notify_violation(self, violation: ComplianceViolation):
        """Send notification for compliance violations"""
        if not self.notification_config.get('enabled', False):
            return
        
        # Send email notification for critical violations
        if violation.severity == ComplianceLevel.CRITICAL:
            await self._send_email_notification(violation)
        
        # Send webhook notification
        if 'webhook' in self.notification_config:
            await self._send_webhook_notification(violation)
        
        # Log to audit trail
        self.logger.critical(
            f"SEBI Compliance Violation: {violation.violation_type} "
            f"for transaction {violation.transaction_id}"
        )
    
    async def _send_email_notification(self, violation: ComplianceViolation):
        """Send email notification for critical violations"""
        smtp_config = self.notification_config.get('email', {})
        
        if not smtp_config.get('enabled', False):
            return
        
        try:
            msg = MimeMultipart()
            msg['From'] = smtp_config['from']
            msg['To'] = smtp_config['to']
            msg['Subject'] = f"SEBI Compliance Alert: {violation.violation_type}"
            
            body = f"""
            SEBI Compliance Violation Detected
            
            Rule ID: {violation.rule_id}
            Transaction ID: {violation.transaction_id}
            Violation Type: {violation.violation_type}
            Severity: {violation.severity.value}
            Description: {violation.description}
            Timestamp: {violation.timestamp.isoformat()}
            Auto Corrected: {violation.auto_corrected}
            Human Review Required: {violation.human_review_required}
            
            Please review and take appropriate action.
            
            Generated by Quantum Trading Bot - SEBI Compliance Engine
            """
            
            msg.attach(MimeText(body, 'plain'))
            
            server = smtplib.SMTP(smtp_config['server'], smtp_config['port'])
            server.starttls()
            server.login(smtp_config['username'], smtp_config['password'])
            server.send_message(msg)
            server.quit()
            
        except Exception as e:
            self.logger.error(f"Failed to send email notification: {e}")
    
    async def _send_webhook_notification(self, violation: ComplianceViolation):
        """Send webhook notification for violations"""
        webhook_config = self.notification_config['webhook']
        
        payload = {
            "alert_type": "sebi_compliance_violation",
            "violation": {
                "rule_id": violation.rule_id,
                "transaction_id": violation.transaction_id,
                "violation_type": violation.violation_type,
                "severity": violation.severity.value,
                "description": violation.description,
                "timestamp": violation.timestamp.isoformat(),
                "auto_corrected": violation.auto_corrected,
                "human_review_required": violation.human_review_required
            },
            "generated_at": datetime.utcnow().isoformat()
        }
        
        # This would use your preferred HTTP client library
        # For demo purposes, just log the payload
        self.logger.info(f"Webhook notification would be sent: {json.dumps(payload, indent=2)}")
    
    async def export_audit_trail(self, start_date: datetime, end_date: datetime) -> str:
        """Export audit trail for regulatory submission"""
        # This would generate a comprehensive audit trail
        # including all transactions, decisions, and compliance checks
        
        violations_in_period = [
            v for v in self.violations
            if start_date <= v.timestamp <= end_date
        ]
        
        audit_data = {
            "system_info": {
                "system_name": "Quantum Trading Bot",
                "version": "4.0",
                "operator": "MiniMax Agent",
                "compliance_engine": "SEBI Compliance Engine v1.0"
            },
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            },
            "compliance_summary": {
                "total_rules": len(self.compliance_rules),
                "total_violations": len(violations_in_period),
                "critical_violations": len([v for v in violations_in_period if v.severity == ComplianceLevel.CRITICAL])
            },
            "violations": [
                {
                    "rule_id": v.rule_id,
                    "transaction_id": v.transaction_id,
                    "violation_type": v.violation_type,
                    "severity": v.severity.value,
                    "description": v.description,
                    "timestamp": v.timestamp.isoformat(),
                    "auto_corrected": v.auto_corrected,
                    "human_review_required": v.human_review_required
                }
                for v in violations_in_period
            ],
            "generated_at": datetime.utcnow().isoformat(),
            "digital_signature": hashlib.sha256(
                json.dumps({
                    "generated_at": datetime.utcnow().isoformat(),
                    "violations_count": len(violations_in_period)
                }).encode()
            ).hexdigest()
        }
        
        return json.dumps(audit_data, indent=2)
    
    def get_compliance_dashboard_data(self) -> Dict[str, Any]:
        """Get data for compliance dashboard"""
        last_24h = datetime.utcnow() - timedelta(hours=24)
        last_7d = datetime.utcnow() - timedelta(days=7)
        
        violations_24h = [v for v in self.violations if v.timestamp >= last_24h]
        violations_7d = [v for v in self.violations if v.timestamp >= last_7d]
        
        return {
            "real_time_status": {
                "compliant": len(violations_24h) == 0,
                "total_violations_24h": len(violations_24h),
                "critical_violations": len([v for v in violations_24h if v.severity == ComplianceLevel.CRITICAL])
            },
            "weekly_trends": {
                "total_violations_7d": len(violations_7d),
                "violations_by_severity": {
                    "critical": len([v for v in violations_7d if v.severity == ComplianceLevel.CRITICAL]),
                    "high": len([v for v in violations_7d if v.severity == ComplianceLevel.HIGH]),
                    "medium": len([v for v in violations_7d if v.severity == ComplianceLevel.MEDIUM]),
                    "low": len([v for v in violations_7d if v.severity == ComplianceLevel.LOW])
                }
            },
            "rule_compliance": {
                rule.rule_id: {
                    "name": rule.name,
                    "status": "compliant" if rule.rule_id not in [v.rule_id for v in violations_24h] else "violation",
                    "last_check": datetime.utcnow().isoformat()
                }
                for rule in self.compliance_rules
            },
            "last_updated": datetime.utcnow().isoformat()
        }