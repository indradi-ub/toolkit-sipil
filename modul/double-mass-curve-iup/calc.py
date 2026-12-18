"""
Rainfall Data Correction, Double Mass Curve method - calculation module.
Code taken from the students' Colab program (Joseph Evanto & Valena Moreira Pinto, IUP Group 4),
unchanged except: it is wrapped in run(df, BY1, BY2), print() goes to a log list, and the
plots/file saving are done by the web page instead of plt.show()/to_csv().
"""
import numpy as np
import pandas as pd


def stop_program(message):
    raise ValueError(message)


def run(df, BY1, BY2):
    df = df.copy()
    log = []
    _log = lambda *a: log.append(" ".join(str(x) for x in a))
    station_tables = {}
    # Read the input data
    year_column = df.columns[0]                                      # first column = observation years (Y)
    station_columns = list(df.columns[1:])                           # station names, left to right: TS, RS1, RS2, RS3


    raw_years = pd.to_numeric(df[year_column], errors="coerce")      # Year
    raw_rainfall = df[station_columns].copy()                        # rainfall data as written in the CSV
    rainfall = raw_rainfall.apply(pd.to_numeric, errors="coerce")    # TS, RS1, RS2, RS3 (numeric)
    P = len(df)                                                      # number of periods


    # Years must be chronological
    valid_years = raw_years.dropna()
    if valid_years.is_monotonic_increasing and valid_years.is_unique :
        pass
    else:
        stop_program("Years must be arranged chronologically")


    # Years must be integers
    if raw_years.notna().all() and np.all(raw_years % 1 == 0):
        years = raw_years.astype(int)
        df[year_column] = years
        years_list = years.tolist()
    else:
        stop_program("Observation years must be integers")


    # Rainfall data must be positive
    filled_cells = raw_rainfall.notna()
    if ((filled_cells) & (rainfall.isna() | (rainfall <= 0))).any().any():
        stop_program("Rainfall data must be positive value")
    else:
        df[station_columns] = rainfall  # numeric version


    # Number of periods must be more than 2
    if P > 2:
        pass
    else:
        stop_program("Insufficient number of periods")

    # Missing rainfall data
    original_data = df[station_columns].copy()      # keep the data before filling (for the output file)


    if df[station_columns].isna().any().any():
        # Step 13: missing value = mean of the other stations in the same year
        base = original_data.copy()
        for station in station_columns:
            others = [c for c in station_columns if c != station]
            df[station] = base[station].fillna(base[others].mean(axis=1))
        if df[station_columns].isna().any().any():
            stop_program("There is empty data in all station")
    else:
        pass


    # Baseline year check
    try:
        BY1 = int(BY1)
        BY2 = int(BY2)
        by_ok = (years.min() <= BY1 < BY2 <= years.max()) and (BY1 in years_list) and (BY2 in years_list)
    except Exception:
        by_ok = False


    if by_ok:
        index_BY1 = years_list.index(BY1)
        index_BY2 = years_list.index(BY2)
        _log(f"Using baseline years: BY1 = {BY1} to BY2 = {BY2}")
    else:
        stop_program("Invalid baseline year")





    # ========= INITIALIZE DATA ==========
    original_data = df[station_columns].copy()


    correction_factors = pd.DataFrame(1.0, index=df.index, columns=station_columns)
    corrected_data = pd.DataFrame(index=df.index, columns=station_columns, dtype=float)


    cumulative_reference_results = {}
    cumulative_target_before = {}
    cumulative_target_after = {}
    baseline_slopes = {}   # m of y = mx + c, per station
    intercepts = {}        # c of y = mx + c, per station


    # ========== PROCESS STATIONS SEQUENTIALLY ==============
    # df is overwritten after each station, so later stations use corrected references.
    station_index = 0
    while station_index < len(station_columns):


        TS = station_columns[station_index]
        _log("TARGET STATION:", TS)


        # Reference stations
        reference_stations = [col for col in station_columns if col != TS]
        # Mean of the other 3 stations
        mean_reference_rainfall = df[reference_stations].mean(axis=1).to_numpy()


        # Copy the target station rainfall data
        target_rainfall = df[TS].to_numpy()


        # Calculate
        cumulative_reference = np.cumsum(mean_reference_rainfall)  # X axis [mm]
        cumulative_target = np.cumsum(target_rainfall)             # Y axis [mm]
        pre_corrected_slope = target_rainfall / mean_reference_rainfall
        delta_Y_baseline = cumulative_target[index_BY2] - cumulative_target[index_BY1]
        delta_X_baseline = cumulative_reference[index_BY2] - cumulative_reference[index_BY1]
        baseline_slope = delta_Y_baseline / delta_X_baseline
        _log(f"Baseline slope (S_baseline): {baseline_slope:.6f}")


        # Calculate CF
        CF = baseline_slope / pre_corrected_slope
        # CF in year 1 must be one
        CF[0] = 1.0


        # Calculate corrected rainfall
        corrected_rainfall = target_rainfall * CF
        cumulative_corrected = np.cumsum(corrected_rainfall)


        # Next stations must use the corrected values
        df[TS] = corrected_rainfall


        # Calculate c
        c_coeff = cumulative_target[0] - baseline_slope * cumulative_reference[0]


        # Store the correction factor
        correction_factors[TS] = CF
        corrected_data[TS] = corrected_rainfall
        cumulative_reference_results[TS] = cumulative_reference
        cumulative_target_before[TS] = cumulative_target
        cumulative_target_after[TS] = cumulative_corrected
        baseline_slopes[TS] = baseline_slope
        intercepts[TS] = c_coeff




        station_results = pd.DataFrame({
            "Year": years,
            "Original Rainfall (mm)": original_data[TS].round(3),
            "Mean Reference (mm)": np.round(mean_reference_rainfall, 3),
            "Cum Reference (mm)": np.round(cumulative_reference, 3),
            "Cum Target (mm)": np.round(cumulative_target, 3),
            "Pre Corrected Slope": np.round(pre_corrected_slope, 3),
            "Baseline Slope": np.round(baseline_slope, 3),
            "Correction Factor": np.round(CF, 3),
            "Corrected Rainfall (mm)": np.round(corrected_rainfall, 3),
            "Cum Corrected (mm)": np.round(cumulative_corrected, 3)
        })
        station_tables[TS] = station_results

        station_index += 1


        if station_index < len(station_columns):
            continue
        else:
            break


    before_table = original_data.add_suffix(" (mm)")
    before_table.insert(0, "YEAR", years)


    after_table = corrected_data.add_suffix(" (mm)")
    after_table.insert(0, "YEAR", years)


    final_results = after_table.copy()
    final_results["Regional Average (mm)"] = corrected_data.mean(axis=1)


    correction_factors.insert(0, "YEAR", years)


    metrics = {}
    for station in station_columns:
        cum_ref = cumulative_reference_results[station]
        cum_tar_before = cumulative_target_before[station]
        cum_tar_after = cumulative_target_after[station]
        m_final = baseline_slopes[station]
        c_final = intercepts[station]
        mae_final = np.mean(np.abs(cum_tar_after - cum_tar_before))
        y_pred_final = m_final * cum_ref + c_final
        sst_final = np.sum((cum_tar_before - np.mean(cum_tar_before)) ** 2)
        sse_final = np.sum((cum_tar_before - y_pred_final) ** 2)
        r_sq_final = 1 - (sse_final / sst_final) if sst_final != 0 else 0.0
        r_pct_final = r_sq_final * 100


        metrics[station] = {"m": m_final, "c": c_final, "MAE": mae_final, "R2": r_sq_final}
    return {
        "years": years, "station_columns": station_columns,
        "before_table": before_table, "after_table": after_table, "final_results": final_results,
        "correction_factors": correction_factors, "station_tables": station_tables,
        "cum_ref": cumulative_reference_results, "cum_before": cumulative_target_before,
        "cum_after": cumulative_target_after, "metrics": metrics, "log": log,
    }
