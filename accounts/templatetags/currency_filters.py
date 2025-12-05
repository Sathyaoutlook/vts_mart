# Template filters for VTS Mart
# Place this in accounts/templatetags/ directory

from django import template
from decimal import Decimal

register = template.Library()

@register.filter
def inr(value):
    """
    Format value as Indian Rupees (₹)
    Usage: {{ price|inr }}
    Example: 1000|inr -> ₹1,000.00
    """
    try:
        if value is None or value == '':
            return '₹0.00'
        
        # Convert to float
        amount = float(value)
        
        # Format with thousand separators using Indian numbering system
        # Indian format: 1,00,000 (1 lakh) instead of 100,000
        
        # Split into rupees and paise
        rupees = int(amount)
        paise = int(round((amount - rupees) * 100))
        
        # Format rupees with commas (Indian style)
        if rupees >= 100000:
            # For numbers >= 1 lakh (100,000)
            formatted = format_indian_number(rupees)
        else:
            # For numbers < 1 lakh
            formatted = f"{rupees:,}"
        
        return f"₹{formatted}.{paise:02d}"
    except (ValueError, TypeError):
        return f"₹{value}"

@register.filter
def inr_short(value):
    """
    Format value as Indian Rupees (₹) without paise
    Usage: {{ price|inr_short }}
    Example: 1000|inr_short -> ₹1,000
    """
    try:
        if value is None or value == '':
            return '₹0'
        
        rupees = int(float(value))
        
        if rupees >= 100000:
            formatted = format_indian_number(rupees)
        else:
            formatted = f"{rupees:,}"
        
        return f"₹{formatted}"
    except (ValueError, TypeError):
        return f"₹{value}"

def format_indian_number(num):
    """
    Format number in Indian numbering system
    Example: 1000000 -> 10,00,000 (10 lakh)
    """
    num_str = str(num)
    
    # Handle numbers less than 1000
    if len(num_str) <= 3:
        return num_str
    
    # Separate the last 3 digits
    last_three = num_str[-3:]
    remaining = num_str[:-3]
    
    # Split remaining into groups of 2 from right
    formatted_remaining = ""
    for i, digit in enumerate(reversed(remaining)):
        if i > 0 and i % 2 == 0:
            formatted_remaining = "," + formatted_remaining
        formatted_remaining = digit + formatted_remaining
    
    return formatted_remaining + "," + last_three
