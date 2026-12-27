import numpy as np
import common

"""
Implement code that computes the column design in column_design.py.

Specifically, you should:

- Create an array of candidate column spacings (about 10 ft to 40 ft).
- Adjust each candidate spacing to fit a whole number of equal bays across the 
square footprint. Use the actual spacing to calculate the tributary area of an 
interior column.
- Calculate the total dead and live load per column using the number of stories, 
one roof, and the tributary area.
- Calculate factored column demand using 1.2 times the dead load plus 1.6 times the
 live load.
- Create an array of candidate reinforcement ratios from 1.0% to 4.0%. Assume tied
 columns and four reinforcing bars of the size provided in common.py.
- Calculate the column dimensions and axial capacity for each reinforcement ratio.
 Use gross cross-sectional area, including concrete and steel, to calculate the 
 square column width.
- Check combinations of spacing and reinforcement ratio for axial strength using 
the strength reduction factor of 0.65.
- Select the largest actual spacing with at least one feasible design. At that 
spacing, select the smallest reinforcement ratio that passes the strength check. 
The selected spacing and ratio must be feasible together.
- Report actual spacing (ft), column width (in), reinforcement ratio, and dead/live 
loads per column (lb). Report if no candidate design passes.

Note: Using NumPy, you can do this without any for loops!
"""


"""
CONSTANTS:
stories: 5
"""

def spacings_and_tributary(start: int, 
                           end: int, 
                           delta_x: int, 
                           delta_y: int):
    """
    This program will create the arrays for candidate column
    spacings and calculate tributary area of each column.

    start (int): where the column spacing increment should start
    end (int): where the column spacing increment should end
    delta_x (int): horizontal spacing between each column
    delta_y (int): vertical spacing between each column

    The output of this program will be an array of candidate
    column spacings following the format (Dx, Dy), and the
    tributary area given Dx and Dy.
    """

    spacing_x = np.arange(start, end + delta_x/2, delta_x)
    spacing_y = np.arange(start, end + delta_y/2, delta_y)
    # creates a meshed grid of the x and y spacings
    # creates two aligned arrays of x and y spacings, then
    # stacks them into one 3D array, then is reshaped into
    # a 2D array with 2 columns and the dependent amount of rows
    spacings = np.stack(np.meshgrid(spacing_x, spacing_y), axis=-1).reshape(-1,2)
    t_area = spacings[:, 0] * spacings[:, 1]

    return spacings, t_area


def load_and_demand(t_area: np.ndarray,
                    stories: int):
    """
    This function will calculate the total live and dead load
    per column using 5 stories, one roof, and the 
    calculated tributary area

    t_area (ndarray): tributary area calculated by
    spacings_and_tributary(), in ft^2
    stories (int): number of stories in the building

    The output of this function will be the dead load
    per column, the live load per column, and the 
    factored column demand.
    """

    dead = common.dead_load_roof + common.dead_load_floor * stories
    live = common.live_load_roof + common.live_load_floor * stories
    dead_lpc = t_area*dead
    live_lpc = t_area*live
    pu = 1.2*dead_lpc + 1.6*live_lpc

    return dead_lpc, live_lpc, pu


def cand_reinforcement_ratios(start: float, 
                              end: float, 
                              increment: float):
    """
    This function will calculate the column width and axial
    capacity for each reinforcement ratio. It will also check
    combinations of spacing and reinforcement ratio for axial
    strength using a SRF of 0.65.

    start (float): the starting reinforcement ratio
    end (float): the ending reinforcement ratio
    increment (float): the increments between each reinforcement
    ratio

    The output of this function will be an array of 
    candidate reinforcement ratios, the column dimensions
    that correspond to each ratio, and the Pn value, or
    the failure load of the column.
    """

    ratios = np.arange(start, end + increment/2, increment)
    ag = (4*common.rebar_area)/ratios
    width = np.sqrt(ag)
    pn = 0.65 * (0.85 * common.fcp * (ag - (4*common.rebar_area))
                 + common.fy * (4*common.rebar_area))
    
    return ratios, width, pn


def select_feasible(spacings: np.ndarray, 
                    t_area: np.ndarray, 
                    dead_lpc: np.ndarray, 
                    live_lpc: np.ndarray, 
                    pu: np.ndarray, 
                    pn: np.ndarray):
    """
    This function will select the largest actual spacing
    with at least one feasible design, using the smallest
    possible reinforcement ratio. It will report the actual
    spacing, column width, reinforcement ratio, and dead/live
    loads per column. Each input to this program will be
    taken from the outputs of the other helper functions.

    The output of this function will be the x and y spacings,
    the dead and live loads per column, and the array of scores
    and feasible values. If no candidate design passes, the 
    program will indicate so.
    """

    # creates array of possible candidates, containing
    # True or False values
    # indexing creates extra row for pn and column for pu,
    # allowing for seamless comparison between pn and pu
    feasible = pn[None, :] >= pu[:, None]
    # checks for a True value in each row. 
    any_ok = feasible.any(axis=1)
    # if all values are False, no candidate passes
    if not any_ok.any():
        print('No candidate design passes.')
        return None
    
    delta_x, delta_y = spacings[:, 0], spacings[:, 1]
    # calculates the score to decide the best spacing
    # gives every infeasible solution a negative score
    score = np.where(any_ok, t_area - 1e-06 * 
                     np.abs(delta_x - delta_y), -np.inf)
    index = np.argsort(score)
    index = index[any_ok[index]]
    sorted_scores = score[index]
    delta_x = delta_x[index]
    delta_y = delta_y[index]
    dead = dead_lpc[index]
    live = live_lpc[index]
    feasible = feasible[index]

    return (delta_x, delta_y, dead, live, feasible, sorted_scores)


def select_best(delta_x: np.ndarray,
                delta_y: np.ndarray,
                dead_lpc: np.ndarray,
                live_lpc: np.ndarray,
                width: np.ndarray,
                ratios: np.ndarray,
                feasible: np.ndarray,
                score: np.ndarray):

    """
    This function takes data given from previous functions as well
    as the sorted data from select_feasible() in order to choose
    the best possible solution. 
    """

    # chooses the highest score out of the scoring array
    best_spacing = np.argmax(score)
    # finds the smallest feasible ratio
    best_ratio = np.argmax(feasible[best_spacing])


    print(f"Spacing: {delta_x[best_spacing]}x{delta_y[best_spacing]} ft \n" 
          f"Column width: {width[best_ratio]:.2f} in \n"
          f"Reinforcement ratio: {ratios[best_ratio]*100:.1f}% \n"
          f"Dead load per column: {dead_lpc[best_spacing]:,.0f} lbs \n"
          f"Live load per column: {live_lpc[best_spacing]:,.0f} lbs")

    return(delta_x[best_spacing],
           delta_y[best_spacing],
           width[best_ratio],
           ratios[best_ratio],
           dead_lpc[best_spacing],
           live_lpc[best_spacing])
            

def main():
    """
    This is the main function that will put all of the functions
    together in order to execute the full requirements of the B
    milestone, specified in specs_bms.md.
    """
    spacings, t_area = spacings_and_tributary(10,40,1,1)
    dead_lpc, live_lpc, pu = load_and_demand(t_area,5)
    ratios, width, pn = cand_reinforcement_ratios(0.01, 0.04, 0.005)
    if select_feasible(spacings, t_area, 
                       dead_lpc, live_lpc,
                       pu, pn) is not None:
        delta_x, delta_y, dead, live, feasible, score = select_feasible(spacings, t_area, 
                                                                        dead_lpc, live_lpc,
                                                                        pu, pn) # type: ignore
        best_feasible = select_best(delta_x, delta_y, dead, live,
                                    width, ratios, feasible, score)


if __name__ == "__main__":
    main()
