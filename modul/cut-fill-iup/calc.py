"""
Cut and Fill Earthwork Volume - calculation module.
The body of calculate() is the students' program (Anthony Tobias Manalu & Mikaila Ardinsly Zeinaldo,
IUP Group 3), steps 9-31, unchanged. Reading the CSV file (steps 2-8) is done by the web page.
"""


def check(S, Ac, Af):
    """Steps 7-8: data checks. Returns a list of problems (empty if valid)."""
    problems = []
    N = len(S)
    if N < 2:
        problems.append("At least 2 stations are needed.")
    for i in range(N - 1):
        if S[i + 1] <= S[i]:
            problems.append(f"Station {S[i + 1]} must be greater than station {S[i]}.")
    if N and (min(Ac) < 0 or min(Af) < 0):
        problems.append("Cut area Ac and fill area Af cannot be negative.")
    return problems


def calculate(S, Zex, Zde, Ac, Af):
    N = len(S)
    # Step 9-15: Classify every station
    label = []
    for i in range(N):
        if Ac[i] > 0 and Af[i] > 0:
            label.append("Mixed Section (Cut & Fill)")
        elif Ac[i] > 0 or Zex[i] > Zde[i]:
            label.append("Pure Cut")
        elif Af[i] > 0 or Zex[i] < Zde[i]:
            label.append("Pure Fill")
        else:
            label.append("Balanced")

    # Step 16-24: Average End Area method
    Vc_AEA = 0
    Vf_AEA = 0
    interval_rows = []
    for i in range(N - 1):
        L = S[i + 1] - S[i]

        if label[i] == "Pure Cut" and label[i + 1] == "Pure Fill" and Ac[i] + Af[i + 1] > 0:
            case = "Case A"
            Lc = Ac[i] / (Ac[i] + Af[i + 1]) * L
            Lf = L - Lc
            Vc = 0.5 * Ac[i] * Lc
            Vf = 0.5 * Af[i + 1] * Lf
        elif label[i] == "Pure Fill" and label[i + 1] == "Pure Cut" and Af[i] + Ac[i + 1] > 0:
            case = "Case B"
            Lf = Af[i] / (Af[i] + Ac[i + 1]) * L
            Lc = L - Lf
            Vf = 0.5 * Af[i] * Lf
            Vc = 0.5 * Ac[i + 1] * Lc
        else:
            case = "Case C"
            Vc = (Ac[i] + Ac[i + 1]) / 2 * L
            Vf = (Af[i] + Af[i + 1]) / 2 * L

        Vc_AEA = Vc_AEA + Vc
        Vf_AEA = Vf_AEA + Vf
        interval_rows.append([S[i], S[i + 1], L, case, round(Vc, 2), round(Vf, 2)])

    # Step 25-28: Prismoidal Formula method (two intervals at a time)
    Vc_Prism = 0
    Vf_Prism = 0
    for i in range(0, N - 2, 2):
        d = S[i + 1] - S[i]
        Vc_Prism = Vc_Prism + d / 3 * (Ac[i] + 4 * Ac[i + 1] + Ac[i + 2])
        Vf_Prism = Vf_Prism + d / 3 * (Af[i] + 4 * Af[i + 1] + Af[i + 2])

    # Step 29-30: One interval left over uses Average End Area
    if (N - 1) % 2 == 1:
        i = N - 2
        L = S[i + 1] - S[i]
        Vc_Prism = Vc_Prism + (Ac[i] + Ac[i + 1]) / 2 * L
        Vf_Prism = Vf_Prism + (Af[i] + Af[i + 1]) / 2 * L

    # Step 31: Net balance and comparison
    net_AEA = Vc_AEA - Vf_AEA
    net_Prism = Vc_Prism - Vf_Prism
    diff_cut = Vc_Prism - Vc_AEA
    diff_fill = Vf_Prism - Vf_AEA
    diff_net = net_Prism - net_AEA
    return {
        "label": label, "interval_rows": interval_rows,
        "Vc_AEA": Vc_AEA, "Vf_AEA": Vf_AEA, "Vc_Prism": Vc_Prism, "Vf_Prism": Vf_Prism,
        "net_AEA": net_AEA, "net_Prism": net_Prism,
        "diff_cut": diff_cut, "diff_fill": diff_fill, "diff_net": diff_net,
    }
