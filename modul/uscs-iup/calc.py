"""
USCS Soil Classification - calculation module.
The body of classify() is the students' program (Kaisan Nouval Ali & Fawwaz Syamil Imtiyaz,
IUP Group 2), unchanged except that the input() lines became function parameters
and the printed results became the return value.
"""


def classify(F, P4, LL, PL, D10, D30, D60):
    """Return (PI, group symbol, group name)."""
    # ---------- 2. CALCULATE ----------
    # round() removes tiny decimal errors, such as 7.0000000001
    PI = round(LL - PL, 4)                  # Plasticity Index
    PI_A = round(0.73 * (LL - 20), 4)       # A-line
    PI_U = round(0.9 * (LL - 8), 4)         # U-line

    # ---------- 3. FINE-GRAINED SOIL ----------
    if F >= 50:
        if PI > PI_U:
            symbol = "ERROR"
            name = "Invalid data: PI is above the U-line"
        elif LL < 50:                       # low plasticity
            if PI >= PI_A and PI > 7:
                symbol = "CL"
                name = "Lean Clay"
            elif PI >= PI_A and PI >= 4:
                symbol = "CL-ML"
                name = "Silty Clay"
            else:
                symbol = "ML"
                name = "Silt"
        else:                               # high plasticity
            if PI >= PI_A:
                symbol = "CH"
                name = "Fat Clay"
            else:
                symbol = "MH"
                name = "Elastic Silt"

    # ---------- 4. COARSE-GRAINED SOIL ----------
    else:
        if D10 <= 0:
            symbol = "ERROR"
            name = "Invalid data: D10 must be greater than 0"
        else:
            Cu = D60 / D10                  # coefficient of uniformity
            Cc = D30 ** 2 / (D60 * D10)     # coefficient of curvature
            gravel = 100 - P4
            sand = P4 - F

            # base group: gravel or sand
            if gravel > sand:
                base = "G"
                base_name = "Gravel"
            else:
                base = "S"
                base_name = "Sand"

            # gradation: well-graded (W) or poorly-graded (P)
            if (base == "G" and Cu >= 4 and Cc >= 1 and Cc <= 3) or (base == "S" and Cu >= 6 and Cc >= 1 and Cc <= 3):
                grade = "W"
                grade_name = "Well-graded"
            else:
                grade = "P"
                grade_name = "Poorly-graded"

            # type of fines: clay (C) or silt (M)
            if PI >= PI_A:
                fines = "C"
                fines_name = "Clay"
                adjective = "Clayey"
            else:
                fines = "M"
                fines_name = "Silt"
                adjective = "Silty"

            # combine the letters based on the fines content
            if F < 5:                       # clean soil
                symbol = base + grade
                name = grade_name + " " + base_name
            elif F <= 12:                   # borderline soil
                symbol = base + grade + "-" + base + fines
                name = grade_name + " " + base_name + " with " + fines_name
            else:                           # dirty soil
                symbol = base + fines
                name = adjective + " " + base_name
    return PI, symbol, name
