from wind_resist import wind_checks
import cut_fill
import column_design_b as cd
import numpy as np
import footing_design as fd

def main(workbook, footprint_area, stories, story_height):
    uplift1 = uplift2 = soil_bearing_exceeded1 = soil_bearing_exceeded2 = True
    building_width = np.sqrt(footprint_area)  # Buildings are assumed to be square
    spacings, t_area = cd.spacings_and_tributary(10,40,1,1)
    dead_lpc, live_lpc, pu = cd.load_and_demand(t_area,stories)
    ratios, width, pn = cd.cand_reinforcement_ratios(0.01, 0.04, 0.005)
    if cd.select_feasible(spacings, t_area, dead_lpc, live_lpc, pu, pn) is None:
        print('No candidate design passes.')
        return None
    else:
        delta_x, delta_y, dead, live, feasible, scores  = cd.select_feasible(spacings, t_area, dead_lpc, live_lpc, pu, pn) # type: ignore
    while any((uplift1,uplift2,soil_bearing_exceeded1,soil_bearing_exceeded2)):
        best_dx, best_dy, column_width, best_ratio, best_dead, best_live = cd.select_best(delta_x, delta_y, dead, live, width, ratios, feasible, scores)
        footing = fd.design_footing(best_dx, best_dy, column_width, stories)
        if footing is None:
            print("No footing design passes. Unsuccessful.")
            return None
        uplift1,soil_bearing_exceeded1 = wind_checks(best_dx, building_width, stories, story_height, best_dead,best_live,footing["area"], 4) #Double check if it is hardcoded as 4
        uplift2,soil_bearing_exceeded2 = wind_checks(best_dy, building_width, stories, story_height, best_dead,best_live,footing["area"], 4,)
        cut_fill.cut_fill_design(workbook) 
        if any((uplift1,uplift2,soil_bearing_exceeded1,soil_bearing_exceeded2)):
            if np.isfinite(scores).any():
                delta_pair = (delta_x == best_dx) & (delta_y == best_dy) # Creates a list of Boolean values where True indicates that there exists an ordered pair of selected deltas at an index value in the arrays and False that there isn't
                swapped_delta_pair = (delta_x == best_dy) & (delta_y ==  best_dx) # Creates another list of Boolean values but it now checks for the inverse of the ordered pair of deltas above
                scores[delta_pair | swapped_delta_pair] = -np.inf # Joins both Booolean lists to identify if a pair of deltas is being repeated, eliminating both in a single check
            else:
                print('No candidate design passes.')
                return None
    return None 

if __name__ == "__main__":
    main('cut_fill_data.xls',150**2,5,13)
