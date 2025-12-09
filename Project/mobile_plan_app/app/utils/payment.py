"""
Payment processing utilities (Mock implementation for development)
In production, integrate with actual payment gateways like Razorpay, Stripe, PayU, etc.
"""
import uuid
import random
from datetime import datetime
from typing import Dict, Any, Optional
from app.database import get_db_connection
from app.config import settings

class PaymentGateway:
    """Mock Payment Gateway for development"""
    
    SUPPORTED_METHODS = [
        "upi", "credit_card", "debit_card", "net_banking",
        "wallet", "account_balance"
    ]
    
    @staticmethod
    def process_payment(
        amount: float,
        payment_method: str,
        user_id: int,
        order_id: str,
        payment_details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process payment (Mock implementation)
        In production, integrate with actual payment gateway API
        """
        
        if payment_method not in PaymentGateway.SUPPORTED_METHODS:
            return {
                "success": False,
                "error": f"Unsupported payment method: {payment_method}"
            }
        
        # Handle account balance payment
        if payment_method == "account_balance":
            return PaymentGateway._process_account_balance_payment(user_id, amount, order_id)
        
        # Mock payment processing for other methods
        transaction_id = f"TXN{uuid.uuid4().hex[:12].upper()}"
        
        # Simulate 95% success rate
        success = random.random() < 0.95
        
        if success:
            # Record transaction
            PaymentGateway._record_transaction(
                order_id=order_id,
                user_id=user_id,
                amount=amount,
                payment_method=payment_method,
                transaction_id=transaction_id,
                status="success"
            )
            
            return {
                "success": True,
                "transaction_id": transaction_id,
                "payment_method": payment_method,
                "amount": amount,
                "timestamp": datetime.now().isoformat(),
                "message": "Payment processed successfully"
            }
        else:
            # Record failed transaction
            PaymentGateway._record_transaction(
                order_id=order_id,
                user_id=user_id,
                amount=amount,
                payment_method=payment_method,
                transaction_id=transaction_id,
                status="failed"
            )
            
            return {
                "success": False,
                "transaction_id": transaction_id,
                "error": "Payment gateway declined the transaction",
                "message": "Payment failed. Please try again."
            }
    
    @staticmethod
    def _process_account_balance_payment(user_id: int, amount: float, order_id: str) -> Dict[str, Any]:
        """Process payment using account balance"""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Check current balance
            cursor.execute("SELECT account_balance FROM users WHERE id = ?", (user_id,))
            result = cursor.fetchone()
            
            if not result:
                return {
                    "success": False,
                    "error": "User not found"
                }
            
            current_balance = result[0]
            
            if current_balance < amount:
                return {
                    "success": False,
                    "error": f"Insufficient balance. Available: ₹{current_balance:.2f}, Required: ₹{amount:.2f}"
                }
            
            # Deduct amount from balance
            new_balance = current_balance - amount
            cursor.execute(
                "UPDATE users SET account_balance = ? WHERE id = ?",
                (new_balance, user_id)
            )
            conn.commit()
            
            transaction_id = f"BAL{uuid.uuid4().hex[:12].upper()}"
            
            # Record transaction
            PaymentGateway._record_transaction(
                order_id=order_id,
                user_id=user_id,
                amount=amount,
                payment_method="account_balance",
                transaction_id=transaction_id,
                status="success"
            )
            
            return {
                "success": True,
                "transaction_id": transaction_id,
                "payment_method": "account_balance",
                "amount": amount,
                "remaining_balance": new_balance,
                "timestamp": datetime.now().isoformat(),
                "message": "Payment successful using account balance"
            }
    
    @staticmethod
    def _record_transaction(
        order_id: str,
        user_id: int,
        amount: float,
        payment_method: str,
        transaction_id: str,
        status: str
    ):
        """Record payment transaction in database"""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            transaction_uuid = str(uuid.uuid4())
            
            cursor.execute('''
                INSERT INTO payment_transactions (
                    id, order_id, user_id, amount, payment_method,
                    transaction_id, status, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                transaction_uuid, order_id, user_id, amount,
                payment_method, transaction_id, status,
                datetime.now().isoformat()
            ))
            
            conn.commit()
    
    @staticmethod
    def initiate_refund(transaction_id: str, amount: float, reason: str = "User request") -> Dict[str, Any]:
        """Initiate refund (Mock implementation)"""
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Find original transaction
            cursor.execute('''
                SELECT user_id, payment_method, amount
                FROM payment_transactions
                WHERE transaction_id = ? AND status = 'success'
            ''', (transaction_id,))
            
            result = cursor.fetchone()
            
            if not result:
                return {
                    "success": False,
                    "error": "Transaction not found or already refunded"
                }
            
            user_id, payment_method, original_amount = result
            
            if amount > original_amount:
                return {
                    "success": False,
                    "error": "Refund amount exceeds original transaction amount"
                }
            
            # If payment was from account balance, credit it back
            if payment_method == "account_balance":
                cursor.execute('''
                    UPDATE users
                    SET account_balance = account_balance + ?
                    WHERE id = ?
                ''', (amount, user_id))
            
            refund_id = f"RFD{uuid.uuid4().hex[:12].upper()}"
            
            # Record refund
            cursor.execute('''
                INSERT INTO payment_transactions (
                    id, order_id, user_id, amount, payment_method,
                    transaction_id, status, gateway_response
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                str(uuid.uuid4()), "REFUND", user_id, -amount,
                payment_method, refund_id, "refunded",
                f"Refund for {transaction_id}. Reason: {reason}"
            ))
            
            conn.commit()
            
            return {
                "success": True,
                "refund_id": refund_id,
                "amount": amount,
                "message": "Refund processed successfully"
            }
    
    @staticmethod
    def verify_payment_status(transaction_id: str) -> Dict[str, Any]:
        """Verify payment status"""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT status, amount, payment_method, created_at
                FROM payment_transactions
                WHERE transaction_id = ?
            ''', (transaction_id,))
            
            result = cursor.fetchone()
            
            if not result:
                return {
                    "success": False,
                    "error": "Transaction not found"
                }
            
            status, amount, payment_method, created_at = result
            
            return {
                "success": True,
                "transaction_id": transaction_id,
                "status": status,
                "amount": amount,
                "payment_method": payment_method,
                "created_at": created_at
            }

# Helper functions
def get_available_payment_methods() -> list:
    """Get list of available payment methods"""
    return [
        {"id": "account_balance", "name": "Account Balance", "icon": "💰"},
        {"id": "upi", "name": "UPI", "icon": "📱"},
        {"id": "credit_card", "name": "Credit Card", "icon": "💳"},
        {"id": "debit_card", "name": "Debit Card", "icon": "💳"},
        {"id": "net_banking", "name": "Net Banking", "icon": "🏦"},
        {"id": "wallet", "name": "Digital Wallet", "icon": "👛"},
    ]

def validate_payment_details(payment_method: str, payment_details: Dict[str, Any]) -> tuple[bool, str]:
    """Validate payment details"""
    
    if payment_method == "account_balance":
        return True, "Valid"
    
    if payment_method == "upi":
        if not payment_details.get("upi_id"):
            return False, "UPI ID is required"
        return True, "Valid"
    
    if payment_method in ["credit_card", "debit_card"]:
        required = ["card_number", "expiry_month", "expiry_year", "cvv", "card_holder_name"]
        for field in required:
            if not payment_details.get(field):
                return False, f"{field.replace('_', ' ').title()} is required"
        return True, "Valid"
    
    if payment_method == "net_banking":
        if not payment_details.get("bank_code"):
            return False, "Bank selection is required"
        return True, "Valid"
    
    if payment_method == "wallet":
        if not payment_details.get("wallet_type"):
            return False, "Wallet type is required"
        return True, "Valid"
    
    return False, "Invalid payment method"
