import numpy as np
from common import q_allow
def calculate_wind_pressure(midpoint_building_heights:np.ndarray)->np.ndarray:
    '''Return an array of wind pressures given an array of story midpoint heights in feet.

    This function uses a simplified version of the wind pressure equation: P = G(qCp-qiCpi)
    G = 0.85, Cp = 0.8, Cpi = -0.5, q and qi = 0.00256*Kz*Kzt*Kd*V**2 where Kzt = 1.0, Kd = 0.85, V = wind speed, and Kz = 2.01*(height/900)**(2/9.5). Kz uses the array of heights provided as an argument for q and the height of the roof for qi.
    In our simplified model we assume no wind pressure below 15 feet.  
    '''  
    wind_speed = 105    #(Vmph) according to ASCE/SEI 7-22, Fig. 26.5-1A and Figs. CC.2-1–CC.2-4, and Section 26.5.2
    gust_factor = 0.85
    windward_wall_pressure_coef = 0.8
    leeward_wall_pressure_coef = -0.5  #Varies according to the ratio of building length to building breadth. Because in our case the building is square, Cpi equals -0.5. 
    topographic_factor = 1.0
    wind_directionality_factor = 0.85
    wind_v_exposure_coef = 2.01*(midpoint_building_heights/900)**(2/9.5) #wind_v_exposure_coef = 2.01*(z/zg)2/α where z is a given height >=15 feet and a varies in relation to zg (the atmospheric boundary layer) as follows: (11.5, 700); (9.5, 900); (7, 1200). We have selected 900ft for this implementation.
    max_building_height = midpoint_building_heights[-1]+midpoint_building_heights[0]
    max_wind_v_exposure_coef = 2.01*(max_building_height/900)**(2/9.5)
    wind_velocity_pressure = 0.00256*wind_v_exposure_coef*topographic_factor*wind_directionality_factor*wind_speed**2
    max_wind_velocity_pressure = 0.00256*max_wind_v_exposure_coef*topographic_factor*wind_directionality_factor*wind_speed**2
    wind_pressure = gust_factor*(wind_velocity_pressure*windward_wall_pressure_coef-max_wind_velocity_pressure*leeward_wall_pressure_coef) 
    for index, height in enumerate(midpoint_building_heights): #Starting from the lowest height in the array it sets wind pressure to 0 if the height is below 15ft.
        if height < 15:
            wind_pressure[index] = 0
        elif height >= 15:
            break
    return wind_pressure

def calculate_wind_shear(story_count:int,
                         story_height:int, 
                         column_spacing:float)-> tuple:
    '''Return a tuple containing an array of wind shear calculations in pounds-force and an array of their associated heights in feet given a number of stories, the height of each story, and the building's column spacing.

    The wind pressure for each floor was calculated at the floor's midpoint and the tributary area for both floor's diaphragms was calculated as column_spacing*story_height/2.
    Wind shear force was calculated as the product of the wind's pressure at the floor's midpoint and the tributary area.
    Wind shear force was distributed evenly between the diaphragms created by the floor and ceiling of each floor.
     '''
    lowest_midpoint_height = 1*story_height/2
    highest_midpoint_height = story_count*story_height+story_height/2
    floor_midpoint_heights = np.arange(lowest_midpoint_height,highest_midpoint_height,story_height) # Creates a 1D array that contains all the midpoints of a building of x floors.
    floor_midpoint_wind_pressures = calculate_wind_pressure(floor_midpoint_heights) # Creates a 1D array of wind pressures given a 1D array of midpoint floor heights (from the ground)
    diaphragms = np.array([])
    for diaphragm_number in range(story_count+1): # Creates a 1D array of a diaphragm numbers with 0 representing floor zero, then adds every single subsequent story number twice, and then adds a final number for the roof
        if diaphragm_number == 0 or diaphragm_number == story_count:
            diaphragms = np.append(diaphragms,diaphragm_number)
        else:
            diaphragms = np.append(diaphragms,[diaphragm_number,diaphragm_number])
    shear_force_heights = diaphragms*story_height # Creates a 1D array containing the heights of each diaphragm in the array above.
    tributary_area = story_height/2*column_spacing # The tributary area of a column whose force will be distributed to a diaphragm (the shear force exerted on the tributary area of each floor column is distributed evenly the floor and roof diaphragm of the floor).
    shear_forces = floor_midpoint_wind_pressures*tributary_area # The shear force experienced at the midpoint of a floor. 
    shear_forces = np.repeat(shear_forces,2) # Duplicates the wind shear force calculations at each floor midpoint to properly distribute the force between the diaphragms created above. 
    return (shear_forces,shear_force_heights) # Returns a tuple containing to 1D arrays: the shear forces distributed to each diaphragm and the height of the diaphragm from the ground. 
def wind_checks(column_spacing:float,
                building_width:int,
                story_count:int,
                story_height:int,
                dead_load_column:float,
                live_load_column:float,
                footing_area:float,
                footing_reference_level_distance:int=4)->tuple:
    '''Print overturning moment, wind tension, wind compression, uplift, and if the soil bearing has been exceeded and return a tuple of two Booleans indicating if there was uplift and if the soil bearing was exceeded.

    Overturning moment is calculated as sum(shear_force*(diaphragm_height+footing_height)/1000) in kip-ft.
    Wind tension is calculated as overturning moment divided by building width. Wind compression equals wind tension.
    Uplift is calculated as wind tension minus 0.9*dead load on a column. Total compression is calculated as (wind compression + dead load per column + live load per column)*1000/footing area in pounds per square foot. 
    The building experiences uplift if uplift is greater than 0. The soil bearing is exceeded if the total compression is greater than the allowable soil compression. 
    '''
    shear_force_data = calculate_wind_shear(story_count, story_height, column_spacing)
    overturning_moment = 0
    wind_tension = 0
    uplift = 0 
    total_compression = 0
    #Values are in pound force
    dead_load = dead_load_column/1000 #convert to kips
    live_load = live_load_column/1000 #convert to kips
    allowable_soil_bearing = q_allow
    print("NOTE: All numbers are rounded to 2 decimal places for ease of display.")
    # Overturning moment is calculated as wind_pressure*(diaphragm_height+footing_height)
    overturning_moment = np.sum(shear_force_data[0]*(shear_force_data[1]+footing_reference_level_distance))/1000 # Dividing by 1000 transforms pounds-force*feet to kips-feet and adds the footing height to the lever arm 
    for i in range(story_count):
        floor_number = int(shear_force_data[1][2*i]/story_height+1) #My diaphragms start counting from 0 so we need to add 1 to properly display floor number 
        print(f"Floor {floor_number} Bottom Shear Force: {round(shear_force_data[0][2*i],2)} lb at {shear_force_data[1][2*i]} ft ")       
        print(f"Floor {floor_number} Top Shear Force: {round(shear_force_data[0][2*i+1],2)} lb at {shear_force_data[1][2*i+1]} ft ")
    print(f"Overturning Moment: {round(overturning_moment,2)} kip-feet")
    wind_tension = overturning_moment/building_width #This should be the length between the windward and leeward load columns (The building's outermost columns).
    wind_compression = wind_tension # Wind compression and wind tension are a force couple.
    print(f"Wind Tension: {round(wind_tension,2)} kips\nWind Compression: {round(wind_compression,2)} kips")
    uplift = wind_tension - 0.9*dead_load
    if uplift > 0:
        Uplift = True
        print(f"The wind caused an uplift of {round(uplift, 2)} kips.")
    else:
        Uplift = False
        print("The wind did not cause uplift.")
    total_compression = wind_compression + dead_load + live_load 
    total_compression_pressure = total_compression*1000/footing_area # Converts Kips to psf
    if total_compression_pressure > allowable_soil_bearing:
        Soil_bearing_exceeded = True
        print(f"Allowable soil bearing exceeded by {round(total_compression_pressure-allowable_soil_bearing, 2)} psf")
    else:
        Soil_bearing_exceeded = False
        print("Allowable soil bearing is not exceeded.")
    return (Uplift,Soil_bearing_exceeded) 

# Test example: (expected output of 11.66kips of overturning moment)
wind_checks(column_spacing=18,building_width=100,story_count=5,story_height=13,dead_load_column=150000,live_load_column=120000,footing_area=100,footing_reference_level_distance=4)