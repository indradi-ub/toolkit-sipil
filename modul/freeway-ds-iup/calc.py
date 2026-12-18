"""
Freeway Segment Degree of Saturation (PKJI 2023) - calculation module.
Code taken from the students' program (Irfan Haqiqi Zen & Muhammad Ariq Alhafizi, IUP Group 5),
steps 8-14, unchanged. Only the file opening and table printing are handled by the web page.
"""

PARAMETER_UNITS = {
    "n": "lanes/dir", "c0": "PCU/hr/lane", "fcle": "-",
    "mp": "veh/hr", "ks": "veh/hr", "bb": "veh/hr", "tb": "veh/hr",
    "emp_mp": "-", "emp_ks": "-", "emp_bb": "-", "emp_tb": "-",
}


def read_parameters(data):
    """Step 8: read 'parameter,value' lines (data = list of text lines)."""
    # 8. Read Input Values from CSV File (comma-separated values: parameter,value)
    parameters = {}
    for line in data:
        clean_line = line.strip()
        if not clean_line:
            continue

        columns = clean_line.split(",")
        if len(columns) < 2:
            continue

        param_name = columns[0].strip().lower()
        value_text = columns[1].strip()

        try:
            value = float(value_text)
        except ValueError:
            continue

        parameters[param_name] = value
    return parameters


def analyse(parameters):
    # Extract parameter values according to the algorithm
    number_of_lanes = parameters["n"]
    base_capacity = parameters["c0"]
    effective_lane_width_adjustment_factor = parameters["fcle"]

    passenger_car_volume = parameters["mp"]
    medium_vehicle_volume = parameters["ks"]
    large_bus_volume = parameters["bb"]
    large_truck_volume = parameters["tb"]

    emp_mp = parameters["emp_mp"]
    emp_ks = parameters["emp_ks"]
    emp_bb = parameters["emp_bb"]
    emp_tb = parameters["emp_tb"]

    # 9. Calculate Traffic Flow Rate in PCU/hr (q)
    traffic_flow = (
        (passenger_car_volume * emp_mp) +
        (medium_vehicle_volume * emp_ks) +
        (large_bus_volume * emp_bb) +
        (large_truck_volume * emp_tb)
    )

    # 10. Calculate Carriageway Capacity (C)
    capacity = (
        number_of_lanes *
        base_capacity *
        effective_lane_width_adjustment_factor
    )

    # 11. Calculate Degree of Saturation (DS)
    degree_of_saturation = traffic_flow / capacity

    # 12 - 14. Evaluate Degree of Saturation against Design Criteria (DS <= 0.85)
    ds_limit = 0.85
    if degree_of_saturation <= ds_limit:
        evaluation_status = (
            "Meets design criteria (Traffic performance is still good and stable)"
        )
    else:
        evaluation_status = (
            "Does not meet design criteria (Needs geometric improvement such as adding lanes or traffic management)"
        )
    return {"q": traffic_flow, "C": capacity, "DS": degree_of_saturation,
            "limit": ds_limit, "status": evaluation_status}
