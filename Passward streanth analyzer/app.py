"""
Password Strength Analyzer
Programming Fundamentals Project
----------------------------------
A Flask web app that analyzes a password's strength based on:
  - Length
  - Character variety (uppercase, lowercase, digits, special chars)
  - Whether it appears in a common/weak password list
  - Entropy (a measure of randomness / unpredictability)

No OOP is used - everything is written using plain functions,
in line with the Programming Fundamentals course style.
"""

from flask import Flask, render_template, request, jsonify
import re
import math

app = Flask(__name__)

# ---------------------------------------------------------
# Load common passwords once when the app starts
# ---------------------------------------------------------
def load_common_passwords(filepath="common_passwords.txt"):
    common_passwords = set()
    try:
        with open(filepath, "r") as file:
            for line in file:
                common_passwords.add(line.strip().lower())
    except FileNotFoundError:
        pass
    return common_passwords


COMMON_PASSWORDS = load_common_passwords()


# ---------------------------------------------------------
# Individual check functions
# ---------------------------------------------------------
def check_length(password):
    """Returns points based on password length."""
    length = len(password)
    if length == 0:
        return 0
    elif length < 6:
        return 5
    elif length < 8:
        return 10
    elif length < 12:
        return 20
    elif length < 16:
        return 25
    else:
        return 30


def check_character_variety(password):
    """
    Checks which character types are present.
    Returns a dictionary of booleans and a total point score.
    """
    has_lower = bool(re.search(r"[a-z]", password))
    has_upper = bool(re.search(r"[A-Z]", password))
    has_digit = bool(re.search(r"[0-9]", password))
    has_special = bool(re.search(r"[^a-zA-Z0-9]", password))

    variety_count = sum([has_lower, has_upper, has_digit, has_special])
    points = variety_count * 10  # up to 40 points

    return {
        "has_lower": has_lower,
        "has_upper": has_upper,
        "has_digit": has_digit,
        "has_special": has_special,
        "variety_count": variety_count,
        "points": points,
    }


def check_common_password(password):
    """Checks if the password is in the common/weak password list."""
    return password.lower() in COMMON_PASSWORDS


def check_repeated_or_sequential(password):
    """
    Detects simple weak patterns:
      - repeated characters (aaaa, 1111)
      - sequential characters (abcd, 1234)
    Returns a penalty value.
    """
    penalty = 0

    # Repeated character check (4+ same char in a row)
    if re.search(r"(.)\1{3,}", password):
        penalty += 15

    # Sequential numbers/letters check
    sequences = ["0123456789", "abcdefghijklmnopqrstuvwxyz"]
    lowered = password.lower()
    for seq in sequences:
        for i in range(len(seq) - 3):
            chunk = seq[i:i + 4]
            if chunk in lowered:
                penalty += 15
                break

    return penalty


def calculate_entropy(password):
    """
    Calculates password entropy (bits) as a measure of randomness.
    Entropy = length * log2(pool_size)
    """
    pool_size = 0
    if re.search(r"[a-z]", password):
        pool_size += 26
    if re.search(r"[A-Z]", password):
        pool_size += 26
    if re.search(r"[0-9]", password):
        pool_size += 10
    if re.search(r"[^a-zA-Z0-9]", password):
        pool_size += 32

    if pool_size == 0 or len(password) == 0:
        return 0.0

    entropy = len(password) * math.log2(pool_size)
    return round(entropy, 2)


def estimate_crack_time(entropy):
    """
    Very rough estimate of offline crack time, assuming
    a guessing speed of 1 billion guesses/second.
    Returns a human-readable string.
    """
    if entropy == 0:
        return "Instantly"

    guesses = 2 ** entropy
    seconds = guesses / 1_000_000_000  # 1 billion guesses/sec

    if seconds < 1:
        return "Instantly"
    elif seconds < 60:
        return f"{seconds:.1f} seconds"
    elif seconds < 3600:
        return f"{seconds / 60:.1f} minutes"
    elif seconds < 86400:
        return f"{seconds / 3600:.1f} hours"
    elif seconds < 31536000:
        return f"{seconds / 86400:.1f} days"
    elif seconds < 31536000 * 100:
        return f"{seconds / 31536000:.1f} years"
    else:
        return "Centuries"


# ---------------------------------------------------------
# Main analysis function - combines all checks
# ---------------------------------------------------------
def analyze_password(password):
    feedback = []

    if len(password) == 0:
        return {
            "score": 0,
            "strength": "None",
            "feedback": ["Enter a password to analyze."],
            "entropy": 0,
            "crack_time": "N/A",
            "is_common": False,
            "variety": {},
        }

    length_points = check_length(password)
    variety = check_character_variety(password)
    is_common = check_common_password(password)
    penalty = check_repeated_or_sequential(password)
    entropy = calculate_entropy(password)
    crack_time = estimate_crack_time(entropy)

    score = length_points + variety["points"] - penalty

    # Heavy penalty if the password is a known common password
    if is_common:
        score = min(score, 15)
        feedback.append("This password is very common and easily guessed.")

    # Build feedback messages
    if len(password) < 8:
        feedback.append("Use at least 8 characters (12+ recommended).")
    if not variety["has_upper"]:
        feedback.append("Add uppercase letters (A-Z).")
    if not variety["has_lower"]:
        feedback.append("Add lowercase letters (a-z).")
    if not variety["has_digit"]:
        feedback.append("Add numbers (0-9).")
    if not variety["has_special"]:
        feedback.append("Add special characters (e.g. !@#$%).")
    if penalty > 0:
        feedback.append("Avoid repeated or sequential characters (e.g. aaaa, 1234).")

    if not feedback:
        feedback.append("Great job! This is a strong password.")

    # Clamp score between 0 and 100
    score = max(0, min(100, score))

    # Determine strength label
    if score < 30:
        strength = "Very Weak"
    elif score < 50:
        strength = "Weak"
    elif score < 70:
        strength = "Medium"
    elif score < 90:
        strength = "Strong"
    else:
        strength = "Very Strong"

    return {
        "score": score,
        "strength": strength,
        "feedback": feedback,
        "entropy": entropy,
        "crack_time": crack_time,
        "is_common": is_common,
        "variety": variety,
    }


# ---------------------------------------------------------
# Flask routes
# ---------------------------------------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    password = data.get("password", "")
    result = analyze_password(password)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)
