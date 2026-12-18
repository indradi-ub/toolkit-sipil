"""
AASHTO Soil Classification - calculation module.
Functions copied from the students' program (Valid Fridavy Eldison & Muhammad Bintang Sula Safrula,
IUP Group 1). Numbers in the comments refer to the algorithm in the report.
Only change for the web: draw_graphs() returns the figure instead of plt.show().
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------------
# VALIDATION (numbers 30-56)
# ---------------------------------------------------------------------------
def validate(n4, n10, n40, n100, n200, ll, pi):
    errors = []                                              # 30
    for name, value in (("N4", n4), ("N10", n10), ("N40", n40),
                        ("N100", n100), ("N200", n200)):     # 31-40
        if value < 0 or value > 100:
            errors.append(f"{name} must be between 0 and 100")
    if n10 > n4:                                             # 41-42
        errors.append("N10 cannot be greater than N4")
    if n40 > n10:                                            # 43-44
        errors.append("N40 cannot be greater than N10")
    if n100 > n40:                                           # 45-46
        errors.append("N100 cannot be greater than N40")
    if n200 > n100:                                          # 47-48
        errors.append("N200 cannot be greater than N100")
    if ll < 0:                                               # 49-50
        errors.append("LL cannot be negative")
    if pi < 0:                                               # 51-52
        errors.append("PI cannot be negative")
    if pi > ll:                                              # 53-54
        errors.append("PI cannot be greater than LL")
    return errors


# ---------------------------------------------------------------------------
# CLASSIFICATION (numbers 57-94)
# ---------------------------------------------------------------------------
def classify(n10, n40, n200, ll, pi, is_np):
    """Return category, rating, group, material, GI and PL."""
    pl = None
    material = ""

    if n200 <= 35:                                           # 57
        # ---- Coarse-grained (granular) soils: 58-72
        category = "Coarse-Grained Soil (CGS) / Granular Materials"   # 58
        rating = "Excellent to good"
        if n200 <= 15 and n40 <= 30 and n10 <= 50 and pi <= 6:        # 59
            group, material = "A-1-a", "Stone fragments, gravel and sand"  # 60
        elif n200 <= 25 and n40 <= 50 and pi <= 6:                    # 61
            group, material = "A-1-b", "Stone fragments, gravel and sand"  # 62
        elif n200 <= 10 and n40 > 50 and is_np:                       # 63
            group, material = "A-3", "Fine sand"                      # 64
        else:
            material = "Silty or clayey gravel and sand"              # 65
            if ll <= 40 and pi <= 10:                                 # 66
                group = "A-2-4"                                       # 67
            elif ll > 40 and pi <= 10:                                # 68
                group = "A-2-5"                                       # 69
            elif ll <= 40 and pi > 10:                                # 70
                group = "A-2-6"                                       # 71
            else:
                group = "A-2-7"                                       # 72
    else:
        # ---- Fine-grained (silt-clay) soils: 73-83
        category = "Fine-Grained Soil (FGS) / Silt-Clay Materials"    # 73
        rating = "Fair to poor"
        pl = ll - pi                                                  # 74
        if ll <= 40 and pi <= 10:                                     # 75
            group, material = "A-4", "Silty soils"                    # 76
        elif ll <= 40 and pi > 10:                                    # 77
            group, material = "A-6", "Clayey soils"                   # 78
        elif ll > 40 and pi <= 10:                                    # 79
            group, material = "A-5", "Silty soils"                    # 80
        elif pl >= 30:                                                # 81
            group, material = "A-7-5", "Clayey soils"                 # 82
        else:
            group, material = "A-7-6", "Clayey soils"                 # 83

    # ---- Group Index: 84-94
    if group in ("A-1-a", "A-1-b", "A-3", "A-2-4", "A-2-5"):          # 84
        gi = 0                                                        # 85
    else:
        f1 = min(n200, 75)                                            # 86
        f2 = min(n200, 55)
        a = max(f1 - 35, 0) * (0.2 + 0.005 * (ll - 40))               # 87
        b = 0.01 * max(f2 - 15, 0) * (pi - 10)                        # 88
        if group in ("A-2-6", "A-2-7"):                               # 89
            gi = b                                                    # 90
        else:
            gi = a + b                                                # 91
        if gi < 0:                                                    # 92
            gi = 0                                                    # 93
        gi = int(gi + 0.5)                                            # 94
    return category, rating, group, material, gi, pl


# ---------------------------------------------------------------------------
# GRAPHS (numbers 100-108)
# ---------------------------------------------------------------------------
def draw_graphs(n4, n10, n40, n100, n200, ll, pi, group, gi):
    diameter = [4.75, 2.00, 0.425, 0.150, 0.075]                     # 100
    passing = [n4, n10, n40, n100, n200]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

    # Graph 1: grain size distribution curve (101-102)
    ax1.plot(diameter, passing, marker="o", color="#1f77b4", linewidth=2,
             label="Grain size curve")
    ax1.set_xscale("log")
    ax1.invert_xaxis()                      # large to small
    ax1.set_ylim(0, 100)
    ax1.axvline(0.075, color="red", linestyle="--", label="No. 200 (0.075 mm)")
    ax1.set_xlabel("Diameter (mm, log scale)")
    ax1.set_ylabel("Percent passing (%)")
    ax1.set_title("Graph 1: Grain Size Distribution Curve")
    ax1.grid(True, which="both", alpha=0.3)
    ax1.legend()

    # Graph 2: plasticity chart (103-106)
    max_axis = max(ll, 60) + 10
    ax2.scatter([ll], [pi], color="red", s=90, zorder=5,
                label=f"Sample (LL={ll:g}, PI={pi:g})")
    ax2.axvline(40, color="gray", linestyle="--", label="LL = 40")
    ax2.axhline(10, color="green", linestyle="--", label="PI = 10")
    ax2.plot([30, max_axis], [0, max_axis - 30], color="purple",
             linestyle="-.", label="PI = LL - 30")
    ax2.set_xlim(0, max_axis)
    ax2.set_ylim(0, max(pi, 40) + 10)
    ax2.set_xlabel("Liquid Limit, LL (%)")
    ax2.set_ylabel("Plasticity Index, PI (%)")
    ax2.set_title("Graph 2: Plasticity Chart")
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    fig.suptitle(f"AASHTO Classification: {group}({gi})",
                 fontsize=15, fontweight="bold")                     # 107
    plt.tight_layout()
    return fig                                                       # 108 (web: return the figure)


