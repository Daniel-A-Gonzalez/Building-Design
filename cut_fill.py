"""Cut and fill earthwork calculator.
 
Reads original and proposed site elevations from an Excel workbook, finds the
uniform vertical shift of the proposed grade that minimizes total earthwork
cost, and plots the resulting cut/fill volume for every grid cell.
 
Other modules should call cut_fill_design(workbook). Importing this module
runs nothing and prints nothing.
 
Sign convention: cut (removing soil) is positive, fill (adding soil) is negative.
"""
 
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
 
file = "cut_fill_data.xls"  # default workbook, used only when run as a script
spacing = 10                # distance between grid points (ft)
cell_area = 100             # plan area of one grid cell (ft^2)
compaction = 0.85           # 15% compaction: fill needs 1/0.85 as much soil
onsite_rate = 5             # $/yd^3 to move soil on site
offsite_cut_rate = 15       # $/yd^3 to haul excess cut away
offsite_fill_rate = 25      # $/yd^3 to import extra fill
step = 2/12                 # shift increment: 2 inches expressed in feet
 
 
def read_grid(workbook, sheet_name, first_row, first_col):
    """Read one sheet into a 2D numpy array, skipping the title and label cells."""
    raw = pd.read_excel(workbook, sheet_name=sheet_name, header=None)
    return raw.iloc[first_row:, first_col:].to_numpy(dtype=float)
 
 
def compute_differences(original, proposed):
    """Compute and return elevation differences between original and proposed elevations."""
    return original - proposed
 
 
def apply_compaction(differences):
    """Divide fill (negative differences) by 0.85 to account for soil compaction."""
    # np.where keeps the grid shape; boolean indexing would flatten it and drop the cuts.
    return np.where(differences < 0, differences / compaction, differences)
 
 
def compute_volumes(differences):
    """Find each cell's volume in cubic yards from the elevation differences at its corners.
 
    Average height of the 4 corners times cell area gives ft^3; divide by 27
    to convert to yd^3.
 
    Parameters
    ----------
    differences : numpy.ndarray
        2D array of (compaction-adjusted) elevation differences in feet at the
        grid points, shape (rows, cols).
 
    Returns
    -------
    numpy.ndarray
        2D array of cell volumes in yd^3, shape (rows - 1, cols - 1);
        positive = cut, negative = fill.
    """
    # Each slice is the grid shifted by one row/column, so together they line
    # up as the four corners of every cell at once (no loops needed).
    avg = (differences[:-1, :-1] + differences[1:, :-1]
           + differences[:-1, 1:] + differences[1:, 1:]) / 4
    return (cell_area * avg) / 27
 
 
def calc_total_cut(volumes):
    """Add all positive cell volumes to get total cut (positive)."""
    return volumes[volumes > 0].sum()
 
 
def calc_total_fill(volumes):
    """Add all negative cell volumes to get total fill (negative)."""
    return volumes[volumes < 0].sum()
 
 
def calc_earthwork(total_cut, total_fill):
    """Compute total earthwork cost from total cut and total fill.
 
    On-site cost applies to all soil handled (cut plus the magnitude of fill).
    Off-site cost depends on the net imbalance: excess cut is hauled away,
    while a shortage of fill must be imported.
 
    Parameters
    ----------
    total_cut : float
        Total cut volume in yd^3 (positive).
    total_fill : float
        Total fill volume in yd^3 (negative).
 
    Returns
    -------
    float
        Total earthwork cost in dollars (on-site plus off-site).
    """
    onsite = onsite_rate * (total_cut + abs(total_fill))
 
    # Fill is negative, so a positive net means leftover cut and a negative
    # net means we are short of fill.
    imbalance = total_cut + total_fill
    if imbalance > 0:
        offsite = imbalance * offsite_cut_rate
    else:
        offsite = abs(imbalance) * offsite_fill_rate  # also covers 0 (cost 0)
    return onsite + offsite
 
 
def calc_cell_volumes(original, proposed):
    """Compute the cut/fill volume (yd^3) of every cell for one proposed grade."""
    differences = apply_compaction(compute_differences(original, proposed))
    return compute_volumes(differences)
 
 
def calc_cost(original, proposed):
    """Compute the total earthwork cost ($) for one proposed grade."""
    volumes = calc_cell_volumes(original, proposed)
    return calc_earthwork(calc_total_cut(volumes), calc_total_fill(volumes))
 
 
def find_best_shift(original, proposed):
    """Find the uniform vertical shift of the proposed grade with the lowest cost.
 
    Tries shifts in 2 inch steps over the full range where any soil movement
    happens, and prints the cost of each shift.
 
    Parameters
    ----------
    original : numpy.ndarray
        2D array of original elevations (ft).
    proposed : numpy.ndarray
        2D array of proposed elevations (ft), same shape as original.
 
    Returns
    -------
    float
        The shift (ft) to add to every proposed elevation; positive is up.
    """
    # Lowest shift: proposed grade entirely below the original (all cut).
    # Highest shift: proposed grade entirely above the original (all fill).
    # Cost only gets worse outside this range, so there is no need to go further.
    low = original.min() - proposed.max()
    high = original.max() - proposed.min()
    # Build shifts from an integer count rather than accumulating float error.
    n_steps = int(np.ceil((high - low) / step)) + 1
    shifts = low + step * np.arange(n_steps)
 
    best_shift = None
    best_cost = None
    for shift in shifts:
        cost = calc_cost(original, proposed + shift)
        print(f"Shift: {shift:8.3f} ft   Cost: ${cost:12,.2f}")
        if best_cost is None or cost < best_cost:
            best_shift = shift
            best_cost = cost
    return best_shift
 
 
def print_summary(proposed, total_cut, total_fill, cost):
    """Print the selected proposed elevations, cut and fill volumes, and total cost."""
    print("\nSelected proposed elevations (ft):\n", np.round(proposed, 2))
    print("Total cut (yd^3):", round(total_cut, 2))
    print("Total fill (yd^3):", round(total_fill, 2))
    print("Total earthwork cost ($):", round(cost, 2))
 
 
def plot_volumes(volumes):
    """Draw a filled contour plot of cut (+) / fill (-) volume per cell."""
    n_rows, n_cols = volumes.shape
    # Volumes belong to cells, so plot them at the cell centers (half a
    # spacing in from the grid points).
    x = (np.arange(n_cols) + 0.5) * spacing
    y = (np.arange(n_rows) + 0.5) * spacing
    plt.contourf(x, y, volumes)
    plt.colorbar(label="Cut (+) / Fill (-) volume (yd$^3$)")
    plt.xlabel("Site distance, x (ft)")
    plt.ylabel("Site distance, y (ft)")
    plt.title("Cut/Fill Volume per Cell")
    plt.show()
 
 
def cut_fill_design(workbook):
    """Run the full cut and fill design, report it, and return the results.
 
    Reads the elevations, finds the lowest-cost shift of the proposed grade,
    prints every shift's cost and the final summary, and shows the contour plot.
 
    Parameters
    ----------
    workbook : str
        Path to the Excel workbook with the "Original elevations" and
        "Proposed Elevations" sheets.
 
    Returns
    -------
    dict
        Results for the selected design, with keys:
        "shift" (ft), "proposed" (2D array of selected proposed elevations, ft),
        "volumes" (2D array of cell volumes, yd^3), "cut" (yd^3, positive),
        "fill" (yd^3, negative), and "cost" (total earthwork cost, $).
    """
    original = read_grid(workbook, "Original elevations", 8, 1)
    proposed = read_grid(workbook, "Proposed Elevations", 8, 1)
 
    shift = find_best_shift(original, proposed)
 
    # Recompute everything once for the winning shift so we can report it.
    best_proposed = proposed + shift
    volumes = calc_cell_volumes(original, best_proposed)
    total_cut = calc_total_cut(volumes)
    total_fill = calc_total_fill(volumes)
    cost = calc_earthwork(total_cut, total_fill)
 
    print(f"\nSelected shift (ft): {shift:.3f}")
    print_summary(best_proposed, total_cut, total_fill, cost)
    plot_volumes(volumes)
 
    return {"shift": shift, "proposed": best_proposed, "volumes": volumes,
            "cut": total_cut, "fill": total_fill, "cost": cost}
 
 
def main():
    """Run the cut and fill design on the default workbook"""
    cut_fill_design(file)
 
 
if __name__ == "__main__":
    main()
