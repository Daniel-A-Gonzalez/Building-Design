"""Footing Design (B Milestone): Ali Aljamal

Designs a square spread footing for an interior column using the column
spacing and width from column design. Imported by main.py; running this
file directly runs a test with an 18 ft spacing, 14 in column, 5 stories.
"""
import numpy as np
import common


# Symbols:
# * d = effective depth
# * t = total footing thickness(in)
# * cover = 3 in
# * db = bar diameter of bottom reinforcement (in)
# * qu = factored net upward pressure (soil pressure)
# * Mu = factored bending moment at column face
# * B = sqrt(Af). Square root of required footing area
# * L_cant = cantilever length from column face to footing edge
# * c = column dimension (in)
# * Pu = factored column load
# * As_min = minimum reinforcement
# * b = footing width (in)
# * As_req = required steel area
# * flexure_phi = 0.9 (flexure)
# * two_way_shear_phi = 0.75 (shear strength reduction factor)
# * fy = steel strength = 60,000 psi
# * a = stress block depth guess
# * ccs = specified compressive strength = 4000 psi
# * Af = Required footing area = P_service / q_allow
# * q_allow = 4500 psf
# * bo = punching perimeter = 4 * (c + d)
# * Vu = punching force
# * phi_Vc = concrete punching shear capacity
# * lambda = 1 (normal-weight concrete)
# * Ab = Area of one bar = 0.6 in^2
# * Cover is the minimum thickness of concrete between the outer surface of the footing and the rebar inside it which is a minimum of 3in.

#----------------Inputs--------------#
cover = common.cover      # in
db = common.rebar_dia #in
Ab = common.rebar_area        # in^2 

fy = common.fy #psi
ccs = common.fcp #psi
q_allow = common.q_allow #psf

flexure_phi = 0.9
shear_phi = 0.75
lambda_1 = 1
max_iterations = 50


# P_service = service_load


def design_footing(spacing_x, spacing_y, c, n_stories):
    """Calculates the column loads from tributary area and story count,
    sizes the footing width from service load and allowable soil bearing, then checks every candidate thickness
    for shear and flexure and keeps the design with the lowest concrete plus rebar cost
    Parameters:
        spacing_x (float): column spacing in the x direction (ft)
        spacing_y (float): column spacing in the y direction (ft)        c (float): square column width
        n_stories (int): number of stories; one roos is added on top
        
    Returns:
        dict: the selcted design, with keys
            "width" inches, "thickness" inches, "area" ft^2 will be used by
             wind resistence, "steel_area" in^2 per direction, "num_bars" per direction,
              and "cost" in dollars
        None: if not candidate thickness passes the checks """
    trib_area = spacing_x * spacing_y
    dead_load = trib_area * (n_stories * common.dead_load_floor + common.dead_load_roof) / 1000
    live_load = trib_area * (n_stories * common.live_load_floor + common.live_load_roof) / 1000
    service_load = dead_load + live_load
    factored_load = 1.2 * dead_load + 1.6 * live_load


    Af = service_load * 1000 / q_allow

    # Footing side length = sqrt(area), converted ft->in x12
    B = (Af ** 0.5) * 12
    # Round 'up' to the next multiple of 3 in. Rounding down means overload
    b = np.ceil(B / 3) * 3

    # Get every thickness that passes the shear check, with its required steel area.
    thicknesses, steel_areas = design_thickness_area_steel(factored_load, b, c)

    # If the lists are empty, no thickness passed the shear check; stop
    if len(thicknesses) == 0:
        print("No footing thickness passed the shear and flexure checks.")
        return None

    num_bars = np.ceil(steel_areas / Ab)
    bar_length = b - 2 * cover
    total_length_ft = 2 * num_bars * bar_length / 12
    concrete_yd3 = b ** 2 * thicknesses / 46656
    cost = (concrete_yd3 * common.concr_cost_per_yd3 + total_length_ft * common.rebar_cost_per_foot)
    i = np.argmin(cost)

    # Report the winning design
    print(f"Footing width: {b} in")
    print(f"Thickness: {thicknesses[i]} in")
    print(f"Required steel area (per direction): {steel_areas[i]:.2f} in^2")
    print(f"Number of bars (each way): {num_bars[i]:.0f} bars")
    print(f"Bar size: (db = {db} in, Ab = {Ab} in^2)")
    print(f"Total cost: ${cost[i]:,.2f}")

    #values needed for integration:
    return {
        "width": b,
        "thickness": thicknesses[i],
        "area": (b/12) ** 2,
        "steel_area": steel_areas[i],
        "num_bars": num_bars[i],
        "cost": cost[i]
    }


def design_thickness_area_steel(factored_load, b, c):
    """Find the footing thicknesses that pass shear and the steel each needs.

    Checks all candidate thicknesses (12 to 36 in, 2 in steps) at once for
    two-way shear and one-way shear, then designs the
    flexural steel for the thicknesses that pass both.

    Parameters:
        factored_load (float): factored column load
        b (float) footing width (in)
        c (float) column width (in)

    Returns:
        tuple of arrays: (thicknesses in in, steel areas in in^2 per
        direction). Both are empty if no thickness passes or the flexure
        design does not converge."""
    # Factored soil pressure = factored load / footing area
    qu = factored_load / b ** 2

    t = np.arange(12, 37, 2)
    d = t - cover - db / 2

    bo = 4 * (c + d)
    Vu_two = qu * (b**2 - (c + d) ** 2)
    phi_Vc_two = shear_phi * 4 * lambda_1 * (ccs ** 0.5) * bo * d / 1000


    L_cant = (b - c) / 2
    Vu_one = qu * b * np.maximum(L_cant - d, 0)
    phi_Vc_one = shear_phi * 2 * lambda_1 * (ccs ** 0.5) * b * d / 1000

    passes = (Vu_two < phi_Vc_two) & (Vu_one < phi_Vc_one)
    t = t[passes]
    d = d[passes]

    steel_areas, converged = design_area_steel(t, d, qu, b, c)
    if not converged:
        print("Flexural design did not converge; those thicknesses were rejected.")
        return np.array([]), np.array([])
    return t, steel_areas



def design_area_steel(footing_thickness, d, qu, b, c):
    """Find the steel area needed to resist bending for each thickness.

    Starts with a stress block depth of a = 0.1d, then alternates between
    computing the steel area and updating a value for a until the number of bars stops
    changing. The result is then checked against the minimum steel area.

    Parameters:
        footing_thickness (array): candidate thicknesses (in)
        d (array): effective depths for those thicknesses (in)
        qu (float): factored soil pressure (kips/in^2)
        b (float): footing width (in)
        c (float): column width (in)

    Returns:
        tuple: (array of steel areas in in^2 per direction, True if the
        bar count converged within the iteration limit, otherwise False)"""
    # Cantilever length
    L_cant = (b - c) / 2
    # Factored bending moment at the column face
    Mu = qu * b * (L_cant ** 2) / 2

    # Strength in ksi so units match
    fy_ksi = fy / 1000
    ccs_ksi = ccs / 1000
    # Initial guess for the stress block depth
    a = 0.1 * d
    old_num_bar = None
    converged = False

    for _ in range(max_iterations):
        As_req = Mu / (flexure_phi * fy_ksi * (d - a / 2))
        num_bar = np.ceil(As_req / Ab)

        if old_num_bar is not None and np.array_equal(num_bar, old_num_bar):
            converged = True
            break
        old_num_bar = num_bar
        a = As_req * fy_ksi / (0.85 * ccs_ksi * b)

    As_min = 0.0018 * b * footing_thickness
    return np.maximum(As_req, As_min), converged

if __name__ == "__main__":
    design_footing(18, 18, 14, 5)