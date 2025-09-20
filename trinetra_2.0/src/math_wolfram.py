# -*- coding: utf-8 -*-
"""
Math Wolfram Module for Trinetra 2.0
Provides mathematical problem solving with fallback options
"""

import os
import re
import math
from dotenv import load_dotenv

# Try to load Wolfram Alpha API key from multiple locations
load_dotenv()  # Load from root .env
load_dotenv("../api_keys/.env")  # Load from api_keys folder (parent directory)
WOLFRAM_API_KEY = os.getenv("WOLFRAM_API_KEY")

# Try to import wolframalpha if API key is available
wolfram_client = None
if WOLFRAM_API_KEY:
    try:
        import wolframalpha
        wolfram_client = wolframalpha.Client(WOLFRAM_API_KEY)
    except ImportError:
        print("Warning: wolframalpha not installed. Using basic math solver.")

def ask_wolfram(query):
    """Ask Wolfram Alpha with fallback to basic math solver"""
    try:
        # Try Wolfram Alpha first if available
        if wolfram_client:
            res = wolfram_client.query(query)
            answer = next(res.results).text
            return answer
        else:
            # Fallback to basic math solver
            return solve_basic_math(query)
    except Exception as e:
        # If Wolfram fails, try basic math solver
        return solve_basic_math(query)

def solve_basic_math(query):
    """Basic math solver for common questions"""
    query_lower = query.lower().strip()
    
    # Real numbers explanation
    if "real number" in query_lower or "real numbers" in query_lower:
        return """Real numbers are all the numbers on the number line, including:
• Natural numbers: 1, 2, 3, 4, 5...
• Whole numbers: 0, 1, 2, 3, 4, 5...
• Integers: ..., -3, -2, -1, 0, 1, 2, 3...
• Rational numbers: fractions like 1/2, 3/4, -5/7
• Irrational numbers: π (pi), √2, √3, e

Example: 3.14159... (π) is a real number because it can be placed on the number line between 3 and 4.

Real numbers include all positive numbers, negative numbers, and zero. They can be written as decimals (finite or infinite)."""

    # Basic arithmetic
    if any(op in query for op in ['+', '-', '*', '/', '×', '÷']):
        try:
            # Replace common symbols
            math_expr = query.replace('×', '*').replace('÷', '/').replace('x', '*')
            # Extract numbers and operators
            numbers = re.findall(r'-?\d+\.?\d*', math_expr)
            if len(numbers) >= 2:
                num1, num2 = float(numbers[0]), float(numbers[1])
                if '+' in query:
                    return f"{num1} + {num2} = {num1 + num2}"
                elif '-' in query:
                    return f"{num1} - {num2} = {num1 - num2}"
                elif '*' in query or '×' in query:
                    return f"{num1} × {num2} = {num1 * num2}"
                elif '/' in query or '÷' in query:
                    if num2 != 0:
                        return f"{num1} ÷ {num2} = {num1 / num2}"
                    else:
                        return "Error: Division by zero is not allowed"
        except:
            pass

    # Square root
    if "square root" in query_lower or "sqrt" in query_lower:
        try:
            numbers = re.findall(r'\d+', query)
            if numbers:
                num = float(numbers[0])
                if num >= 0:
                    return f"√{num} = {math.sqrt(num)}"
                else:
                    return f"√{num} is not a real number (negative number)"
        except:
            pass

    # Power/exponent
    if "power" in query_lower or "squared" in query_lower or "cube" in query_lower:
        try:
            numbers = re.findall(r'\d+', query)
            if len(numbers) >= 2:
                base, exp = float(numbers[0]), float(numbers[1])
                return f"{base}^{exp} = {base ** exp}"
            elif len(numbers) == 1:
                num = float(numbers[0])
                if "squared" in query_lower:
                    return f"{num}² = {num ** 2}"
                elif "cube" in query_lower:
                    return f"{num}³ = {num ** 3}"
        except:
            pass

    # Percentage
    if "%" in query or "percent" in query_lower:
        try:
            numbers = re.findall(r'\d+', query)
            if len(numbers) >= 2:
                num, percent = float(numbers[0]), float(numbers[1])
                result = (num * percent) / 100
                return f"{percent}% of {num} = {result}"
        except:
            pass

    # Common math concepts
    math_concepts = {
        "pi": "π (pi) ≈ 3.14159... is the ratio of a circle's circumference to its diameter",
        "e": "e ≈ 2.71828... is Euler's number, the base of natural logarithms",
        "infinity": "∞ (infinity) represents a value that is larger than any real number",
        "zero": "0 is the additive identity - when you add 0 to any number, you get the same number",
        "one": "1 is the multiplicative identity - when you multiply any number by 1, you get the same number",
        "negative": "Negative numbers are less than zero, like -1, -2, -3.5, etc.",
        "positive": "Positive numbers are greater than zero, like 1, 2, 3.5, etc.",
        "integer": "Integers are whole numbers (positive, negative, or zero): ..., -3, -2, -1, 0, 1, 2, 3, ...",
        "fraction": "A fraction represents a part of a whole, like 1/2 (one half) or 3/4 (three quarters)",
        "decimal": "A decimal is a way to write fractions using a decimal point, like 0.5 for 1/2 or 0.75 for 3/4"
    }

    for concept, explanation in math_concepts.items():
        if concept in query_lower:
            return explanation

    # If no specific math operation found, provide general help
    return """I can help with various math topics:
• Basic arithmetic: addition (+), subtraction (-), multiplication (×), division (÷)
• Square roots: "square root of 16"
• Powers: "5 squared" or "2 to the power 3"
• Percentages: "20% of 50"
• Math concepts: real numbers, integers, fractions, decimals, pi, e, infinity
• Examples: "what is 15 + 27?" or "square root of 25"

Try asking a specific math question!"""

def solve_math_problem(problem):
    """Solve mathematical problems using available methods"""
    return ask_wolfram(problem)

# For testing
if __name__ == "__main__":
    print("Testing math solver:")
    print(ask_wolfram("what is a real number"))
    print(ask_wolfram("15 + 27"))
    print(ask_wolfram("square root of 16"))
    print(ask_wolfram("5 squared"))