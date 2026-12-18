import streamlit as st
import pandas as pd
import math
import re

st.set_page_config(page_title="KRILLION: Algebra 1 Functions Dive", page_icon="🤿", layout="wide")

# ==============================================================================
# FLEXIBLE PARSERS FOR ALGEBRA 1 NUMBERS, SETS, FUNCTIONS & YES/NO RESPONSES
# ==============================================================================
def safe_eval_math(expr_str):
    if not expr_str:
        return None
    s = str(expr_str).strip().lower()
    s = s.replace("^", "**").replace("−", "-").replace("–", "-").replace("$", "")
    s = re.sub(r"(\d)(sqrt)", r"\1*\2", s)
    if not re.match(r"^[0-9\+\-\*\/\.\(\)\s]+$", s):
        return None
    try:
        val = eval(s, {"__builtins__": None}, {"sqrt": math.sqrt})
        if isinstance(val, (int, float)) and not math.isnan(val) and not math.isinf(val):
            return float(val)
    except Exception:
        return None
    return None


def parse_typed_values(user_text):
    if not user_text or not str(user_text).strip():
        return []
    raw = str(user_text).strip()
    nums = []
    for piece in re.split(r"[,;]|(?:\band\b)|(?:\bor\b)", raw, flags=re.IGNORECASE):
        piece = re.sub(r"^[a-zA-Z\(\)]+\s*=\s*", "", piece.strip()).replace("$", "").strip()
        v = safe_eval_math(piece)
        if v is not None:
            nums.append(v)
        for tok in re.findall(r"-?\d+(?:\.\d+)?(?:\s*/\s*-?\d+(?:\.\d+)?)?", piece):
            v2 = safe_eval_math(tok)
            if v2 is not None:
                nums.append(v2)
    return nums


def check_number_set(user_text, targets, tol=0.05):
    vals = parse_typed_values(user_text)
    if not vals:
        return False
    return all(any(abs(v - t) <= tol for v in vals) for t in targets)


def check_yes_no(user_text, expected_yes=True):
    if not user_text or not user_text.strip():
        return False
    low = user_text.strip().lower()
    has_yes = bool(re.search(r"\byes\b", low))
    has_no = bool(re.search(r"\bno\b|\bnot\b", low))
    if expected_yes:
        return has_yes and not has_no
    return has_no and not has_yes


def check_func_notation(user_text, func_letter, arg_val, out_val):
    """Checks expressions like B(5) = 62."""
    if not user_text or not user_text.strip():
        return False
    s = user_text.lower().replace(" ", "")
    pattern = rf"{func_letter.lower()}\({arg_val}\)={out_val}"
    return bool(re.search(pattern, s))


def check_linear_formula(user_text, slope_target, intercept_target, tol=0.05):
    """Checks linear equations like 'F(d) = 2.10*d + 4.50' or '96 - 12*m'."""
    if not user_text or not user_text.strip():
        return False
    s = user_text.strip().lower()
    s = re.sub(r"^[a-z]\([a-z]\)\s*=\s*", "", s)
    s = re.sub(r"^[yfd]\s*=\s*", "", s)
    s = s.replace("−", "-").replace("–", "-").replace("$", "")
    # Normalize variable d, m, t to x
    s = re.sub(r"[dmt]", "x", s)
    s = re.sub(r"(\d)(x|\()", r"\1*\2", s)
    if "x" not in s:
        return False
    try:
        y0 = eval(s, {"__builtins__": None}, {"x": 0.0})
        y10 = eval(s, {"__builtins__": None}, {"x": 10.0})
        exp0 = intercept_target
        exp10 = slope_target * 10.0 + intercept_target
        return abs(y0 - exp0) <= tol and abs(y10 - exp10) <= tol
    except Exception:
        return False


# ==============================================================================
# DIVE DEPTH TIERS (KRILLION.IO DIFFICULTY & DEPTH PROGRESSION)
# ==============================================================================
DIVE_TIERS = {
    "🌊 Shallow Reef (1x Depth — Foundational)": {
        "key": "shallow",
        "label": "Shallow Reef (1x)",
        "depth_gain": 120,
        "cash_reward": 150,
        "o2_penalty": 15,
        "badge": "🌊 1x Shallow Reef"
    },
    "🌑 Twilight Zone (2x Depth — Standard Application)": {
        "key": "twilight",
        "label": "Twilight Zone (2x)",
        "depth_gain": 260,
        "cash_reward": 325,
        "o2_penalty": 20,
        "badge": "🌑 2x Twilight Zone"
    },
    "🐙 Abyssal Trench (3x Depth — Multi-Step Mastery)": {
        "key": "abyssal",
        "label": "Abyssal Trench (3x)",
        "depth_gain": 450,
        "cash_reward": 550,
        "o2_penalty": 25,
        "badge": "🐙 3x Abyssal Trench"
    }
}

# ==============================================================================
# 4 PLAYABLE VERSIONS — ALL SKILLS FROM ALG_1_HW_11.PDF (FRESH SCENARIOS)
# ==============================================================================
GAME_VERSIONS = {
    "Version 1 — Edition Alpha (Functions Foundations)": [
        {
            "stage": "Dive 1: Recognizing Functions (Tables & Relations)",
            "shallow": {
                "prompt": "Consider the relation $\\{(1, 4), (2, 7), (3, 4), (5, 9)\\}$, where $x$ is the input and $y$ is the output. Is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=True),
                "solution": "Yes! Every input ($1, 2, 3, 5$) has only **one** output. Repeated outputs ($4$) are allowed in a function."
            },
            "twilight": {
                "prompt": "Consider the relation $\\{(-3, 5), (0, 2), (4, 8), (0, -1)\\}$, where $x$ is the input and $y$ is the output. Is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! The input $x = 0$ is paired with **two different outputs** ($y = 2$ and $y = -1$)."
            },
            "abyssal": {
                "prompt": "For the relation $\\{(-6, 4), (-2, 1), (3, 7), (8, 1), (k, 9)\\}$, list **all** values of $k$ that would make this relation **NOT** a function. (Separate with commas.)",
                "placeholder": "Format: a, b, c, d (e.g., -5, 0, 2, 6)",
                "check": lambda t: check_number_set(t, [-6, -2, 3, 8]),
                "solution": "To fail the function test, $k$ must repeat an existing input: $k = -6, -2, 3,$ or $8$."
            }
        },
        {
            "stage": "Dive 2: Real-World Functions & Uniqueness",
            "shallow": {
                "prompt": "A weather app records the daily high temperature in Hartford for every date in June. Does the **date in June** uniquely determine the daily high temperature (is it a function)? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=True),
                "solution": "Yes! Each specific date in June has exactly **one** daily high temperature."
            },
            "twilight": {
                "prompt": "Using the same June weather data, does knowing the **daily high temperature** uniquely determine the date in June (is date a function of temperature)? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! Two different days in June can have the **exact same** high temperature, so one input (temperature) could give multiple outputs (dates)."
            },
            "abyssal": {
                "prompt": "Let $x$ = a student's birthday (month and day) and $y$ = the student's shoe size. In a large high school, is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! Two different students can share the same birthday ($x$) while having different shoe sizes ($y$)."
            }
        },
        {
            "stage": "Dive 3: Function Notation & Context",
            "shallow": {
                "prompt": "Let $B(t)$ be a laptop's battery percentage $t$ hours after unplugging at 9:00 AM. Write the sentence *\"Five hours after unplugging, the laptop has 62% battery remaining\"* in function notation.",
                "placeholder": "Format: B(t) = value (e.g., B(2) = 85)",
                "check": lambda t: check_func_notation(t, "B", "5", "62"),
                "solution": "$B(5) = 62$. The input is $t = 5$ hours and the output is $62\\%$."
            },
            "twilight": {
                "prompt": "Let $C(t)$ be the number of customers inside a bakery $t$ hours after opening at 7:00 AM. If $C(4) = 32$, how many hours after opening are there 32 customers inside?",
                "placeholder": "Enter a number (e.g., 7)",
                "check": lambda t: check_number_set(t, [4]),
                "solution": "In $C(4) = 32$, the input is $t = 4$, meaning **4 hours** after opening (11:00 AM)."
            },
            "abyssal": {
                "prompt": "A store's total daily profit is modeled by $P(h)$ at $h$ hours after opening. If $P(2) = P(6)$, does the store have the **same** profit at both times? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=True),
                "solution": "Yes! $P(2) = P(6)$ means the output (profit) at 2 hours after opening equals the output at 6 hours after opening."
            }
        },
        {
            "stage": "Dive 4: Evaluating Piecewise Linear Functions from a Table",
            "shallow": {
                "prompt": "Use the function $g(x)$ defined by the pairs $\\{(-3, 1), (-1, 5), (2, 5), (4, 2), (6, -2)\\}$. Find $g(4)$.",
                "placeholder": "Enter a number (e.g., 9)",
                "check": lambda t: check_number_set(t, [2]),
                "solution": "When the input is $x = 4$, the output is $g(4) = 2$."
            },
            "twilight": {
                "prompt": "Using $g(x) = \\{(-3, 1), (-1, 5), (2, 5), (4, 2), (6, -2)\\}$, list **both** values of $x$ for which $g(x) = 5$. (Separate with a comma.)",
                "placeholder": "Format: a, b (e.g., -4, 3)",
                "check": lambda t: check_number_set(t, [-1, 2]),
                "solution": "The output $y = 5$ occurs at $x = -1$ and $x = 2$."
            },
            "abyssal": {
                "prompt": "Using $g(x) = \\{(-3, 1), (-1, 5), (2, 5), (4, 2), (6, -2)\\}$, evaluate the expression $3\\cdot g(4) - g(6)$.",
                "placeholder": "Enter a number (e.g., 14)",
                "check": lambda t: check_number_set(t, [8]),
                "solution": "$g(4) = 2$ and $g(6) = -2$, so $3(2) - (-2) = 6 + 2 = 8$."
            }
        },
        {
            "stage": "Dive 5: Writing Linear Function Rules",
            "shallow": {
                "prompt": "A scooter rental charges USD 2.50 per mile plus a flat USD 4.00 unlock fee. Find the total cost (in dollars) for a **6-mile** ride.",
                "placeholder": "Enter dollar amount (e.g., 24.50)",
                "check": lambda t: check_number_set(t, [19.0]),
                "solution": "$C(6) = 2.50(6) + 4.00 = 15 + 4 = 19$ dollars."
            },
            "twilight": {
                "prompt": "A scooter rental charges USD 2.50 per mile plus a flat USD 4.00 unlock fee. Write the equation for $F(d)$ representing the total fare for a $d$-mile ride.",
                "placeholder": "Format: m*d + b (e.g., 1.75*d + 3.00)",
                "check": lambda t: check_linear_formula(t, 2.50, 4.00),
                "solution": "$F(d) = 2.50d + 4.00$."
            },
            "abyssal": {
                "prompt": "A rideshare company charges USD 1.60 per mile plus a flat USD 5.50 booking fee. If a trip costs **USD 21.50**, how many miles long was the trip?",
                "placeholder": "Enter number of miles (e.g., 15)",
                "check": lambda t: check_number_set(t, [10.0]),
                "solution": "$1.60d + 5.50 = 21.50 \\implies 1.60d = 16.00 \\implies d = 10$ miles."
            }
        },
        {
            "stage": "Dive 6: Linear Depth & Ascent Modeling",
            "shallow": {
                "prompt": "A submarine's depth (in feet) $m$ minutes after starting its ascent is $D(m) = 120 - 15m$. Find $D(4)$.",
                "placeholder": "Enter depth in feet (e.g., 45)",
                "check": lambda t: check_number_set(t, [60]),
                "solution": "$D(4) = 120 - 15(4) = 120 - 60 = 60$ feet."
            },
            "twilight": {
                "prompt": "For $D(m) = 120 - 15m$, find the value of $m$ (in minutes) when $D(m) = 30$.",
                "placeholder": "Enter minutes (e.g., 9)",
                "check": lambda t: check_number_set(t, [6]),
                "solution": "$120 - 15m = 30 \\implies 15m = 90 \\implies m = 6$ minutes."
            },
            "abyssal": {
                "prompt": "For $D(m) = 120 - 15m$, how many minutes does it take the submarine to reach the surface ($D(m) = 0$)?",
                "placeholder": "Enter minutes (e.g., 12)",
                "check": lambda t: check_number_set(t, [8]),
                "solution": "$120 - 15m = 0 \\implies 15m = 120 \\implies m = 8$ minutes."
            }
        }
    ],

    "Version 2 — Edition Beta (Fresh Scenarios & Rules)": [
        {
            "stage": "Dive 1: Recognizing Functions (Tables & Relations)",
            "shallow": {
                "prompt": "Consider $\\{(2, 6), (4, 6), (6, 6), (8, 6)\\}$. Is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=True),
                "solution": "Yes! Every input ($2, 4, 6, 8$) is paired with exactly one output ($6$)."
            },
            "twilight": {
                "prompt": "Consider $\\{(5, 1), (5, 2), (5, 3), (5, 4)\\}$. Is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! The single input $x = 5$ maps to four different outputs."
            },
            "abyssal": {
                "prompt": "For $\\{(-4, 2), (1, 5), (6, 5), (m, 8)\\}$, list **all** values of $m$ that make this relation **NOT** a function. (Separate with commas.)",
                "placeholder": "Format: a, b, c (e.g., -2, 3, 9)",
                "check": lambda t: check_number_set(t, [-4, 1, 6]),
                "solution": "Repeating any existing input breaks the function rule: $m = -4, 1,$ or $6$."
            }
        },
        {
            "stage": "Dive 2: Real-World Functions & Uniqueness",
            "shallow": {
                "prompt": "Can a function graph pass through the $x$-axis more than once (have multiple $x$-intercepts)? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=True),
                "solution": "Yes! Multiple $x$-intercepts simply mean different inputs share the output $y = 0$ (like $y = x^2 - 4$)."
            },
            "twilight": {
                "prompt": "Can a function graph pass through the $y$-axis more than once (have two different $y$-intercepts)? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! Two $y$-intercepts would give the single input $x = 0$ two different outputs, violating the function rule."
            },
            "abyssal": {
                "prompt": "If a circle centered at $(0, 0)$ is drawn on the coordinate plane, is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! A vertical line through the circle intersects it twice, failing the Vertical Line Test."
            }
        },
        {
            "stage": "Dive 3: Function Notation & Context",
            "shallow": {
                "prompt": "Let $H(t)$ be a drone's height $t$ seconds after takeoff. Write *\"At 8 seconds, the drone is 45 feet high\"* in function notation.",
                "placeholder": "Format: H(t) = value (e.g., H(3) = 20)",
                "check": lambda t: check_func_notation(t, "H", "8", "45"),
                "solution": "$H(8) = 45$."
            },
            "twilight": {
                "prompt": "If $T(m)$ is the temperature of water in a pot $m$ minutes after placing it on a stove, what is the input value when $T(12) = 195$?",
                "placeholder": "Enter a number (e.g., 195)",
                "check": lambda t: check_number_set(t, [12]),
                "solution": "The input is $m = 12$ minutes."
            },
            "abyssal": {
                "prompt": "Let $B(t)$ be a phone's battery percentage $t$ hours after 8:00 AM. If $B(0) = 100$, what was the battery percentage at 8:00 AM?",
                "placeholder": "Enter percentage number (e.g., 80)",
                "check": lambda t: check_number_set(t, [100]),
                "solution": "At $t = 0$ (8:00 AM), the battery was at **100%**."
            }
        },
        {
            "stage": "Dive 4: Evaluating Functions from Ordered Pairs",
            "shallow": {
                "prompt": "Given $f(x) = \\{(-2, 9), (0, 4), (3, -1), (5, 4)\\}$, find $f(3)$.",
                "placeholder": "Enter a number (e.g., 6)",
                "check": lambda t: check_number_set(t, [-1]),
                "solution": "$f(3) = -1$."
            },
            "twilight": {
                "prompt": "Given $f(x) = \\{(-2, 9), (0, 4), (3, -1), (5, 4)\\}$, list **both** values of $x$ where $f(x) = 4$.",
                "placeholder": "Format: a, b (e.g., -1, 7)",
                "check": lambda t: check_number_set(t, [0, 5]),
                "solution": "$f(x) = 4$ at $x = 0$ and $x = 5$."
            },
            "abyssal": {
                "prompt": "Given $f(x) = \\{(-2, 9), (0, 4), (3, -1), (5, 4)\\}$, evaluate $f(-2) + 2\\cdot f(3)$.",
                "placeholder": "Enter a number (e.g., 15)",
                "check": lambda t: check_number_set(t, [7]),
                "solution": "$f(-2) + 2f(3) = 9 + 2(-1) = 7$."
            }
        },
        {
            "stage": "Dive 5: Writing Linear Function Rules",
            "shallow": {
                "prompt": "A bike shop charges USD 3.00 per hour plus a USD 6.00 helmet fee. Find the total cost for a **5-hour** rental.",
                "placeholder": "Enter dollar amount (e.g., 28)",
                "check": lambda t: check_number_set(t, [21]),
                "solution": "$3(5) + 6 = 21$ dollars."
            },
            "twilight": {
                "prompt": "Write the equation for $F(d)$ if a delivery service charges USD 2.20 per mile plus a USD 5.00 service fee.",
                "placeholder": "Format: m*d + b (e.g., 1.50*d + 4.00)",
                "check": lambda t: check_linear_formula(t, 2.20, 5.00),
                "solution": "$F(d) = 2.20d + 5.00$."
            },
            "abyssal": {
                "prompt": "Using $F(d) = 2.20d + 5.00$, how many miles was a delivery that cost **USD 27.00**?",
                "placeholder": "Enter miles (e.g., 14)",
                "check": lambda t: check_number_set(t, [10]),
                "solution": "$2.20d + 5 = 27 \\implies 2.20d = 22 \\implies d = 10$ miles."
            }
        },
        {
            "stage": "Dive 6: Linear Depth & Ascent Modeling",
            "shallow": {
                "prompt": "A diver's depth is $D(m) = 80 - 10m$. Find $D(3)$.",
                "placeholder": "Enter depth (e.g., 35)",
                "check": lambda t: check_number_set(t, [50]),
                "solution": "$D(3) = 80 - 10(3) = 50$ feet."
            },
            "twilight": {
                "prompt": "For $D(m) = 80 - 10m$, find $m$ when $D(m) = 20$.",
                "placeholder": "Enter minutes (e.g., 4)",
                "check": lambda t: check_number_set(t, [6]),
                "solution": "$80 - 10m = 20 \\implies 10m = 60 \\implies m = 6$ minutes."
            },
            "abyssal": {
                "prompt": "For $D(m) = 80 - 10m$, how many minutes until the diver reaches the surface ($D(m) = 0$)?",
                "placeholder": "Enter minutes (e.g., 11)",
                "check": lambda t: check_number_set(t, [8]),
                "solution": "$80 - 10m = 0 \\implies m = 8$ minutes."
            }
        }
    ],

    "Version 3 — Edition Gamma (Graph & Notation Explorer)": [
        {
            "stage": "Dive 1: Recognizing Functions (Tables & Relations)",
            "shallow": {
                "prompt": "Consider $\\{(10, 2), (20, 4), (30, 6)\\}$. Is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=True),
                "solution": "Yes! Each input maps to exactly one output."
            },
            "twilight": {
                "prompt": "Consider $\\{(3, 7), (6, 2), (3, -5)\\}$. Is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! Input $x = 3$ has two different outputs ($7$ and $-5$)."
            },
            "abyssal": {
                "prompt": "For $\\{(-7, 3), (-1, 3), (5, 9), (k, 1)\\}$, list **all** values of $k$ that make this relation **NOT** a function.",
                "placeholder": "Format: a, b, c (e.g., -4, 0, 8)",
                "check": lambda t: check_number_set(t, [-7, -1, 5]),
                "solution": "$k = -7, -1,$ or $5$."
            }
        },
        {
            "stage": "Dive 2: Real-World Functions & Uniqueness",
            "shallow": {
                "prompt": "Does a person's Social Security / Student ID number uniquely determine their legal name? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=True),
                "solution": "Yes! Every Student ID is assigned to exactly one student."
            },
            "twilight": {
                "prompt": "Does knowing a student's first name uniquely determine their Student ID? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! Multiple students can share the same first name."
            },
            "abyssal": {
                "prompt": "A sideways parabola $x = y^2 - 3$ is graphed. Is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! For example, $x = 1$ gives both $y = 2$ and $y = -2$, failing the Vertical Line Test."
            }
        },
        {
            "stage": "Dive 3: Function Notation & Context",
            "shallow": {
                "prompt": "Let $S(t)$ be a skydiver's speed $t$ seconds after jumping. Write *\"At 6 seconds, speed is 125 ft/s\"* in function notation.",
                "placeholder": "Format: S(t) = value (e.g., S(2) = 60)",
                "check": lambda t: check_func_notation(t, "S", "6", "125"),
                "solution": "$S(6) = 125$."
            },
            "twilight": {
                "prompt": "In $S(10) = 152$, what is the speed (in ft/s) of the skydiver?",
                "placeholder": "Enter a number (e.g., 10)",
                "check": lambda t: check_number_set(t, [152]),
                "solution": "The output is $152$ ft/s."
            },
            "abyssal": {
                "prompt": "If $C(k) = 0$ represents the number of customers in a café $k$ hours after opening, how many customers are inside at time $k$?",
                "placeholder": "Enter a number (e.g., 5)",
                "check": lambda t: check_number_set(t, [0]),
                "solution": "The output is **$0$ customers** (the café is empty)."
            }
        },
        {
            "stage": "Dive 4: Evaluating Functions from Ordered Pairs",
            "shallow": {
                "prompt": "Given $h(x) = \\{(-5, 2), (-2, 8), (1, 8), (4, -3)\\}$, find $h(-5)$.",
                "placeholder": "Enter a number (e.g., 6)",
                "check": lambda t: check_number_set(t, [2]),
                "solution": "$h(-5) = 2$."
            },
            "twilight": {
                "prompt": "Given $h(x) = \\{(-5, 2), (-2, 8), (1, 8), (4, -3)\\}$, list **both** $x$-values where $h(x) = 8$.",
                "placeholder": "Format: a, b (e.g., -4, 3)",
                "check": lambda t: check_number_set(t, [-2, 1]),
                "solution": "$x = -2$ and $x = 1$."
            },
            "abyssal": {
                "prompt": "Given $h(x) = \\{(-5, 2), (-2, 8), (1, 8), (4, -3)\\}$, evaluate $2\\cdot h(-5) - h(4)$.",
                "placeholder": "Enter a number (e.g., 11)",
                "check": lambda t: check_number_set(t, [7]),
                "solution": "$2(2) - (-3) = 4 + 3 = 7$."
            }
        },
        {
            "stage": "Dive 5: Writing Linear Function Rules",
            "shallow": {
                "prompt": "A taxi charges USD 2.00 per mile plus a USD 3.50 pickup fee. Find the fare for an **8-mile** trip.",
                "placeholder": "Enter dollar amount (e.g., 14.50)",
                "check": lambda t: check_number_set(t, [19.5]),
                "solution": "$2(8) + 3.50 = 19.50$ dollars."
            },
            "twilight": {
                "prompt": "Write $F(d)$ for a taxi charging USD 2.00 per mile plus a USD 3.50 pickup fee.",
                "placeholder": "Format: m*d + b (e.g., 1.80*d + 2.50)",
                "check": lambda t: check_linear_formula(t, 2.00, 3.50),
                "solution": "$F(d) = 2.00d + 3.50$."
            },
            "abyssal": {
                "prompt": "Using $F(d) = 2.00d + 3.50$, find $d$ when the fare is **USD 25.50**.",
                "placeholder": "Enter miles (e.g., 15)",
                "check": lambda t: check_number_set(t, [11]),
                "solution": "$2d + 3.50 = 25.50 \\implies 2d = 22 \\implies d = 11$ miles."
            }
        },
        {
            "stage": "Dive 6: Linear Depth & Ascent Modeling",
            "shallow": {
                "prompt": "A diver ascends according to $D(m) = 100 - 20m$. Find $D(2)$.",
                "placeholder": "Enter depth (e.g., 45)",
                "check": lambda t: check_number_set(t, [60]),
                "solution": "$D(2) = 100 - 20(2) = 60$ feet."
            },
            "twilight": {
                "prompt": "For $D(m) = 100 - 20m$, find $m$ when $D(m) = 20$.",
                "placeholder": "Enter minutes (e.g., 7)",
                "check": lambda t: check_number_set(t, [4]),
                "solution": "$100 - 20m = 20 \\implies 20m = 80 \\implies m = 4$ minutes."
            },
            "abyssal": {
                "prompt": "For $D(m) = 100 - 20m$, how many minutes to reach the surface ($D(m) = 0$)?",
                "placeholder": "Enter minutes (e.g., 9)",
                "check": lambda t: check_number_set(t, [5]),
                "solution": "$100 - 20m = 0 \\implies m = 5$ minutes."
            }
        }
    ],

    "Version 4 — Edition Delta (Abyssal Challenge Mix)": [
        {
            "stage": "Dive 1: Recognizing Functions (Tables & Relations)",
            "shallow": {
                "prompt": "Consider $\\{(0, 0), (1, 1), (-1, 1), (2, 4)\\}$. Is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=True),
                "solution": "Yes! Every input has exactly one output."
            },
            "twilight": {
                "prompt": "Consider $\\{(4, 2), (4, -2), (9, 3), (9, -3)\\}$. Is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! Inputs $4$ and $9$ each have two outputs."
            },
            "abyssal": {
                "prompt": "For $\\{(-8, 1), (0, 5), (3, 5), (7, 2), (m, 9)\\}$, list **all** values of $m$ that make this relation **NOT** a function.",
                "placeholder": "Format: a, b, c, d (e.g., -5, -1, 2, 6)",
                "check": lambda t: check_number_set(t, [-8, 0, 3, 7]),
                "solution": "$m = -8, 0, 3,$ or $7$."
            }
        },
        {
            "stage": "Dive 2: Real-World Functions & Uniqueness",
            "shallow": {
                "prompt": "If a vertical line $x = 5$ is graphed, is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=False),
                "solution": "No! A vertical line assigns infinitely many $y$-values to $x = 5$."
            },
            "twilight": {
                "prompt": "If a horizontal line $y = 5$ is graphed, is $y$ a function of $x$? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=True),
                "solution": "Yes! Every $x$ has exactly one output ($5$)."
            },
            "abyssal": {
                "prompt": "For a standard parabola $y = x^2 - 9$, is $y$ a function of $x$ even though it has two $x$-intercepts? (Type **Yes** or **No**.)",
                "placeholder": "Type Yes or No",
                "check": lambda t: check_yes_no(t, expected_yes=True),
                "solution": "Yes! It passes the Vertical Line Test."
            }
        },
        {
            "stage": "Dive 3: Function Notation & Context",
            "shallow": {
                "prompt": "Let $V(t)$ be water volume in a tank after $t$ minutes. Write *\"After 9 minutes, the tank holds 54 gallons\"* in function notation.",
                "placeholder": "Format: V(t) = value (e.g., V(4) = 22)",
                "check": lambda t: check_func_notation(t, "V", "9", "54"),
                "solution": "$V(9) = 54$."
            },
            "twilight": {
                "prompt": "In $V(15) = 80$, how many gallons are in the tank?",
                "placeholder": "Enter a number (e.g., 15)",
                "check": lambda t: check_number_set(t, [80]),
                "solution": "$80$ gallons."
            },
            "abyssal": {
                "prompt": "If $V(0) = 12$, how many gallons were already in the tank at the start ($t = 0$)?",
                "placeholder": "Enter a number (e.g., 25)",
                "check": lambda t: check_number_set(t, [12]),
                "solution": "$12$ gallons."
            }
        },
        {
            "stage": "Dive 4: Evaluating Functions from Ordered Pairs",
            "shallow": {
                "prompt": "Given $p(x) = \\{(-4, 6), (-1, 2), (2, 6), (5, -1)\\}$, find $p(5)$.",
                "placeholder": "Enter a number (e.g., 4)",
                "check": lambda t: check_number_set(t, [-1]),
                "solution": "$p(5) = -1$."
            },
            "twilight": {
                "prompt": "Given $p(x) = \\{(-4, 6), (-1, 2), (2, 6), (5, -1)\\}$, list **both** $x$-values where $p(x) = 6$.",
                "placeholder": "Format: a, b (e.g., -3, 4)",
                "check": lambda t: check_number_set(t, [-4, 2]),
                "solution": "$x = -4$ and $x = 2$."
            },
            "abyssal": {
                "prompt": "Given $p(x) = \\{(-4, 6), (-1, 2), (2, 6), (5, -1)\\}$, evaluate $p(-4) + 3\\cdot p(5)$.",
                "placeholder": "Enter a number (e.g., 12)",
                "check": lambda t: check_number_set(t, [3]),
                "solution": "$6 + 3(-1) = 3$."
            }
        },
        {
            "stage": "Dive 5: Writing Linear Function Rules",
            "shallow": {
                "prompt": "A streaming plan charges USD 1.50 per movie rental plus USD 8.00 per month. Find the total cost if you rent **4 movies**.",
                "placeholder": "Enter dollar amount (e.g., 19)",
                "check": lambda t: check_number_set(t, [14]),
                "solution": "$1.50(4) + 8 = 14$ dollars."
            },
            "twilight": {
                "prompt": "Write $F(d)$ for a plan charging USD 1.50 per movie ($d$) plus USD 8.00 per month.",
                "placeholder": "Format: m*d + b (e.g., 2.00*d + 5.00)",
                "check": lambda t: check_linear_formula(t, 1.50, 8.00),
                "solution": "$F(d) = 1.50d + 8.00$."
            },
            "abyssal": {
                "prompt": "Using $F(d) = 1.50d + 8.00$, how many movies ($d$) were rented if the bill was **USD 20.00**?",
                "placeholder": "Enter number of movies (e.g., 12)",
                "check": lambda t: check_number_set(t, [8]),
                "solution": "$1.50d + 8 = 20 \\implies 1.50d = 12 \\implies d = 8$ movies."
            }
        },
        {
            "stage": "Dive 6: Linear Depth & Ascent Modeling",
            "shallow": {
                "prompt": "A diver ascends according to $D(m) = 108 - 12m$. Find $D(4)$.",
                "placeholder": "Enter depth (e.g., 45)",
                "check": lambda t: check_number_set(t, [60]),
                "solution": "$D(4) = 108 - 48 = 60$ feet."
            },
            "twilight": {
                "prompt": "For $D(m) = 108 - 12m$, find $m$ when $D(m) = 36$.",
                "placeholder": "Enter minutes (e.g., 4)",
                "check": lambda t: check_number_set(t, [6]),
                "solution": "$108 - 12m = 36 \\implies 12m = 72 \\implies m = 6$ minutes."
            },
            "abyssal": {
                "prompt": "For $D(m) = 108 - 12m$, how many minutes until the diver reaches the surface ($D(m) = 0$)?",
                "placeholder": "Enter minutes (e.g., 14)",
                "check": lambda t: check_number_set(t, [9]),
                "solution": "$108 - 12m = 0 \\implies m = 9$ minutes."
            }
        }
    ]
}


# ==============================================================================
# STATE INITIALIZATION & RESET FUNCTION
# ==============================================================================
def reset_krillion_dive(version_name=None):
    if version_name is not None:
        st.session_state.kd_version = version_name
    elif "kd_version" not in st.session_state:
        st.session_state.kd_version = list(GAME_VERSIONS.keys())[0]

    st.session_state.kd_stage_idx = 0
    st.session_state.kd_depth = 0
    st.session_state.kd_cash = 500
    st.session_state.kd_o2 = 100
    st.session_state.kd_streak = 0
    st.session_state.kd_solved = 0
    st.session_state.kd_selected_tier = list(DIVE_TIERS.keys())[1]
    st.session_state.kd_status = None
    st.session_state.kd_log = []


if "kd_depth" not in st.session_state:
    reset_krillion_dive()


def get_ocean_zone(depth_m):
    if depth_m < 200:
        return "☀️ Sunlight Zone (0–200m)"
    elif depth_m < 1000:
        return "🌊 Twilight Zone (200–1,000m)"
    elif depth_m < 2000:
        return "🌑 Midnight Zone (1,000–2,000m)"
    else:
        return "🐙 Krillion Abyssal Trench (2,000m+)"


# ==============================================================================
# SIDEBAR: VERSION SELECTOR, SUBMARINE UPGRADES & RESET
# ==============================================================================
with st.sidebar:
    st.title("🤿 KRILLION DIVE")
    st.caption("Algebra 1: Intro to Functions (HW #11)")

    chosen_v = st.selectbox(
        "🎮 Choose Game Version (4 Editions):",
        list(GAME_VERSIONS.keys()),
        index=list(GAME_VERSIONS.keys()).index(st.session_state.kd_version)
    )
    if chosen_v != st.session_state.kd_version:
        reset_krillion_dive(chosen_v)
        st.rerun()

    if st.button("🔄 Reset Dive / Start New Game", type="primary", use_container_width=True):
        reset_krillion_dive(st.session_state.kd_version)
        st.rerun()

    st.divider()
    st.subheader("🛠️ Submarine Supply Bay")
    st.caption("Spend Krillion cash to refill Oxygen before diving deeper!")
    if st.button("🫧 Refill +30% Oxygen (USD 250)", use_container_width=True, disabled=(st.session_state.kd_cash < 250 or st.session_state.kd_o2 >= 100)):
        st.session_state.kd_cash -= 250
        st.session_state.kd_o2 = min(100, st.session_state.kd_o2 + 30)
        st.rerun()

    st.divider()
    st.markdown(
        "**How Krillion Diving Works:**\n"
        "- **1x Shallow Reef:** +120m depth, +USD 150\n"
        "- **2x Twilight Zone:** +260m depth, +USD 325\n"
        "- **3x Abyssal Trench:** +450m depth, +USD 550\n"
        "- Type your exact solution and click **Verify & Dive**. Step-by-step explanations unlock **only after** you solve the problem!"
    )

# ==============================================================================
# TOP SUBMARINE TELEMETRY HUD
# ==============================================================================
stages = GAME_VERSIONS[st.session_state.kd_version]
total_stages = len(stages)
s_idx = st.session_state.kd_stage_idx

st.title(f"🤿 KRILLION: {st.session_state.kd_version}")

h1, h2, h3, h4 = st.columns(4)
h1.metric("⚓ Current Depth", f"{st.session_state.kd_depth:,} m", get_ocean_zone(st.session_state.kd_depth))
h2.metric("💰 Krillion Cash", f"${st.session_state.kd_cash:,}", f"Streak: {st.session_state.kd_streak} 🔥")
h3.metric("🫧 Oxygen Tank", f"{st.session_state.kd_o2}%", "Refill in Supply Bay" if st.session_state.kd_o2 <= 40 else "Hull Nominal")
h4.metric("🧭 Expedition Stage", f"Stage {min(s_idx + 1, total_stages)} / {total_stages}", f"{st.session_state.kd_solved} Cleared")

st.progress(min(s_idx / total_stages, 1.0))

# ==============================================================================
# END-OF-DIVE SUMMARY & RESET SCREEN
# ==============================================================================
if s_idx >= total_stages or st.session_state.kd_o2 <= 0:
    st.divider()
    if st.session_state.kd_o2 <= 0:
        st.error("🚨 **OXYGEN DEPLETED!** Your submarine had to emergency-surface before reaching the bottom of the trench.")
    else:
        st.balloons()
        st.success(f"🏆 **EXPEDITION COMPLETE!** You reached a depth of **{st.session_state.kd_depth:,} meters** ({get_ocean_zone(st.session_state.kd_depth)}) with **USD {st.session_state.kd_cash:,}**!")

    m1, m2, m3 = st.columns(3)
    m1.metric("Max Depth Reached", f"{st.session_state.kd_depth:,} m")
    m2.metric("Final Krillion Cash", f"${st.session_state.kd_cash:,}")
    m3.metric("Stages Cleared", f"{st.session_state.kd_solved} / {total_stages}")

    if st.session_state.kd_log:
        st.subheader("📜 Submarine Dive Log")
        st.dataframe(pd.DataFrame(st.session_state.kd_log), hide_index=True, use_container_width=True)

    st.subheader("🎮 Surface & Play Again")
    rc1, rc2 = st.columns(2)
    with rc1:
        if st.button("🔁 Replay This Version (Reset Depth & Cash)", type="primary", use_container_width=True):
            reset_krillion_dive(st.session_state.kd_version)
            st.rerun()
    with rc2:
        other_vers = [v for v in GAME_VERSIONS.keys() if v != st.session_state.kd_version]
        pick_next = st.selectbox("Switch to Another Version:", other_vers)
        if st.button("🚀 Launch Selected Version", use_container_width=True):
            reset_krillion_dive(pick_next)
            st.rerun()

# ==============================================================================
# ACTIVE DIVE STAGE: DEPTH DIFFICULTY SELECTOR + TYPE-IN VERIFIER
# ==============================================================================
else:
    stage_obj = stages[s_idx]

    with st.container(border=True):
        st.subheader(f"Stage {s_idx + 1} of {total_stages} — {stage_obj['stage']}")

        tier_choice = st.radio(
            "1️⃣ Choose Your Dive Depth (Higher Difficulty = Deeper Dive & Bigger Krillion Payout):",
            list(DIVE_TIERS.keys()),
            index=list(DIVE_TIERS.keys()).index(st.session_state.kd_selected_tier),
            horizontal=True,
            disabled=(st.session_state.kd_status == "correct"),
            key=f"tier_radio_{st.session_state.kd_version}_{s_idx}"
        )
        if tier_choice != st.session_state.kd_selected_tier and st.session_state.kd_status != "correct":
            st.session_state.kd_selected_tier = tier_choice
            st.session_state.kd_status = None
            st.rerun()

        tier_meta = DIVE_TIERS[st.session_state.kd_selected_tier]
        q_item = stage_obj[tier_meta["key"]]

        st.caption(
            f"**Selected Depth:** {tier_meta['badge']}  •  "
            f"**Reward:** `+{tier_meta['depth_gain']}m` depth & `+${tier_meta['cash_reward']}`  •  "
            f"**Miss Penalty:** `-{tier_meta['o2_penalty']}%` Oxygen"
        )

        st.divider()
        st.markdown(f"#### {q_item['prompt']}")

        in_c, btn_c = st.columns([3.2, 1])
        with in_c:
            typed_ans = st.text_input(
                "Type your solution:",
                placeholder=q_item["placeholder"],
                disabled=(st.session_state.kd_status == "correct"),
                key=f"ans_{st.session_state.kd_version}_{s_idx}_{tier_meta['key']}",
                label_visibility="collapsed"
            )
        with btn_c:
            verify_clicked = st.button(
                "🤿 Verify & Dive",
                type="primary",
                disabled=(st.session_state.kd_status == "correct"),
                use_container_width=True
            )

        if verify_clicked:
            if not typed_ans.strip():
                st.session_state.kd_status = "empty"
            elif q_item["check"](typed_ans):
                st.session_state.kd_status = "correct"
                st.session_state.kd_streak += 1
                streak_bonus = 50 * max(0, st.session_state.kd_streak - 1)
                earned_cash = tier_meta["cash_reward"] + streak_bonus
                st.session_state.kd_depth += tier_meta["depth_gain"]
                st.session_state.kd_cash += earned_cash
                st.session_state.kd_solved += 1
                st.session_state.kd_log.append({
                    "Stage": stage_obj["stage"],
                    "Dive Depth Tier": tier_meta["label"],
                    "Depth Gained": f"+{tier_meta['depth_gain']} m",
                    "Cash Earned": f"+${earned_cash}",
                    "Total Depth": f"{st.session_state.kd_depth:,} m"
                })
                st.rerun()
            else:
                st.session_state.kd_status = "wrong"
                st.session_state.kd_streak = 0
                st.session_state.kd_o2 = max(0, st.session_state.kd_o2 - tier_meta["o2_penalty"])
                st.rerun()

        if st.session_state.kd_status == "empty":
            st.warning("⚠️ Type your solution in the box before clicking **Verify & Dive**.")
        elif st.session_state.kd_status == "wrong":
            st.error(f"❌ **Incorrect!** (-{tier_meta['o2_penalty']}% Oxygen). Check your reasoning and try again—or switch dive depth above!")
        elif st.session_state.kd_status == "correct":
            st.success(f"✅ **Correct! Descended +{tier_meta['depth_gain']}m to {st.session_state.kd_depth:,}m!**")
            st.info(f"**Step-by-Step Solution:** {q_item['solution']}")

            if st.button("⬇️ Descend to Next Stage", type="primary", use_container_width=True):
                st.session_state.kd_stage_idx += 1
                st.session_state.kd_status = None
                st.rerun()
