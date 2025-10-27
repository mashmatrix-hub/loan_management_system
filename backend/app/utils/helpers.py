"""
Utility functions for the Loan Management System
"""

import logging
import os
from datetime import datetime
from typing import Optional
import uuid
import json


def setup_logger(name: str, level: str = "INFO") -> logging.Logger:
    """Setup logging configuration"""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    # Add handler if not already added
    if not logger.handlers:
        logger.addHandler(console_handler)
    
    return logger


def generate_loan_number() -> str:
    """Generate unique loan number"""
    timestamp = datetime.now().strftime("%Y%m%d")
    unique_id = str(uuid.uuid4()).replace('-', '')[:8].upper()
    return f"LN{timestamp}{unique_id}"


def calculate_monthly_payment(principal: float, annual_rate: float, term_months: int) -> float:
    """Calculate monthly payment using PMT formula"""
    if annual_rate == 0:
        return principal / term_months
    
    monthly_rate = annual_rate / 100 / 12
    payment = principal * (monthly_rate * (1 + monthly_rate) ** term_months) / ((1 + monthly_rate) ** term_months - 1)
    return round(payment, 2)


def calculate_total_interest(principal: float, monthly_payment: float, term_months: int) -> float:
    """Calculate total interest paid"""
    total_paid = monthly_payment * term_months
    return round(total_paid - principal, 2)


def validate_email(email: str) -> bool:
    """Validate email format"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def mask_sensitive_data(data: dict, fields_to_mask: list) -> dict:
    """Mask sensitive fields in data"""
    masked_data = data.copy()
    
    for field in fields_to_mask:
        if field in masked_data and masked_data[field]:
            value = str(masked_data[field])
            if len(value) > 8:
                masked_data[field] = f"{value[:4]}{'*' * (len(value) - 8)}{value[-4:]}"
            else:
                masked_data[field] = '*' * len(value)
    
    return masked_data


def format_currency(amount: float, currency: str = "USD") -> str:
    """Format amount as currency"""
    try:
        import locale
        locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
        return f"${amount:,.2f}"
    except:
        return f"${amount:.2f}"


def calculate_age(birth_date: datetime) -> int:
    """Calculate age from birth date"""
    today = datetime.now().date()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))


def business_days_between(start_date: datetime, end_date: datetime) -> int:
    """Calculate business days between two dates"""
    business_days = 0
    current_date = start_date
    
    while current_date <= end_date:
        # Monday=0, Sunday=6
        if current_date.weekday() < 5:  # Monday to Friday
            business_days += 1
        current_date += timedelta(days=1)
    
    return business_days


def generate_transaction_id() -> str:
    """Generate unique transaction ID"""
    import time
    timestamp = int(time.time())
    random_part = str(uuid.uuid4()).replace('-', '')[:8].upper()
    return f"TX{timestamp}{random_part}"


def is_weekend(date: datetime) -> bool:
    """Check if date is weekend"""
    return date.weekday() >= 5


def get_next_business_day(date: datetime) -> datetime:
    """Get next business day"""
    while is_weekend(date):
        date += timedelta(days=1)
    return date


def parse_credit_score(score: str) -> Optional[int]:
    """Parse and validate credit score"""
    try:
        score_int = int(score)
        if 300 <= score_int <= 850:
            return score_int
    except (ValueError, TypeError):
        pass
    return None


def calculate_risk_rating(credit_score: int, loan_to_value: float, debt_to_income: float) -> float:
    """Calculate risk rating based on various factors"""
    # Risk factors: 0.0 (low risk) to 1.0 (high risk)
    risk_score = 0.0
    
    # Credit score contribution (0.0 to 0.4)
    if credit_score >= 750:
        risk_score += 0.0
    elif credit_score >= 700:
        risk_score += 0.1
    elif credit_score >= 650:
        risk_score += 0.2
    elif credit_score >= 600:
        risk_score += 0.3
    else:
        risk_score += 0.4
    
    # Loan-to-value contribution (0.0 to 0.3)
    if loan_to_value <= 0.5:
        risk_score += 0.0
    elif loan_to_value <= 0.7:
        risk_score += 0.1
    elif loan_to_value <= 0.8:
        risk_score += 0.2
    else:
        risk_score += 0.3
    
    # Debt-to-income contribution (0.0 to 0.3)
    if debt_to_income <= 0.2:
        risk_score += 0.0
    elif debt_to_income <= 0.3:
        risk_score += 0.1
    elif debt_to_income <= 0.4:
        risk_score += 0.2
    else:
        risk_score += 0.3
    
    return round(risk_score, 2)


def validate_loan_amount(amount: float, min_amount: float, max_amount: float) -> bool:
    """Validate loan amount is within range"""
    return min_amount <= amount <= max_amount


def validate_loan_term(months: int, min_months: int, max_months: int) -> bool:
    """Validate loan term is within range"""
    return min_months <= months <= max_months


def format_phone_number(phone: str) -> str:
    """Format phone number to standard format"""
    # Remove all non-digits
    digits = ''.join(filter(str.isdigit, phone))
    
    # Format based on length
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    elif len(digits) == 11 and digits[0] == '1':
        return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
    else:
        return phone  # Return original if can't format


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage"""
    import re
    # Remove special characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255-len(ext)] + ext
    return filename


def get_file_extension(filename: str) -> str:
    """Get file extension from filename"""
    return os.path.splitext(filename)[1].lower()


def is_valid_file_type(filename: str, allowed_extensions: list) -> bool:
    """Check if file type is allowed"""
    extension = get_file_extension(filename)
    return extension in [ext.lower() for ext in allowed_extensions]


def format_percentage(value: float, decimals: int = 2) -> str:
    """Format value as percentage"""
    return f"{value * 100:.{decimals}f}%"


def calculate_compound_interest(principal: float, rate: float, time: float, compound_frequency: int = 12) -> float:
    """Calculate compound interest"""
    return principal * (1 + rate/compound_frequency) ** (compound_frequency * time)


def estimate_processing_fee(amount: float, percentage_fee: float = 0.02, flat_fee: float = 0.0) -> float:
    """Estimate processing fee"""
    percentage_part = amount * percentage_fee
    return percentage_part + flat_fee


def calculate_prepayment_penalty(remaining_balance: float, penalty_rate: float = 0.02) -> float:
    """Calculate prepayment penalty"""
    return remaining_balance * penalty_rate


def format_loan_number(loan_number: str) -> str:
    """Format loan number with separators"""
    # Format: LN202401000123 -> LN-2024-01-0001-23
    if len(loan_number) >= 12:
        return f"{loan_number[:2]}-{loan_number[2:6]}-{loan_number[6:8]}-{loan_number[8:12]}-{loan_number[12:]}"
    return loan_number


def validate_ssn(ssn: str) -> bool:
    """Validate Social Security Number format"""
    import re
    # Remove all non-digits
    digits = ''.join(filter(str.isdigit, ssn))
    
    # Check if it's a valid length (9 digits)
    if len(digits) != 9:
        return False
    
    # Check for invalid patterns (000, 666, 900-999 for area, 00 for group, 0000 for serial)
    area = int(digits[:3])
    group = int(digits[3:5])
    serial = int(digits[5:])
    
    if area in [0, 666] or area >= 900:
        return False
    
    if group == 0 or serial == 0:
        return False
    
    return True


def mask_ssn(ssn: str) -> str:
    """Mask SSN for display"""
    digits = ''.join(filter(str.isdigit, ssn))
    if len(digits) == 9:
        return f"XXX-XX-{digits[-4:]}"
    return "XXX-XX-XXXX"