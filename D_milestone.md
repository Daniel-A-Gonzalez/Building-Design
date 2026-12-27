# Our Super Awesome Project

## Team Resources

- [Discussion guidelines](https://docs.google.com/document/d/1J4dzJjN0NM5xEP7kfHljugptf8HQiZlW21d4xrK5hlU/edit?usp=sharing)
- [Team Charter](https://docs.google.com/document/d/1RHkPi5SbdfHiVdaa9_Jy3jaOJ1aYlBpXG0NGyxRUegM/edit?usp=sharing)
- [Planning Document](https://trello.com/invite/b/6aa2f5f069c3f7404c332b29/ATTI27b756cfd2f74c47bde48bb0e2aa756333A49D49/egr105-building-plan-project)

## Background

Cut and fill is a method used in developing sites to determine how much soil needs to be removed/added to create the proposed elevation of the site. Elevation data is collected and each point in the grid has an elevation value. The difference between the original elevation and the proposed elevation determine whether a location requires cut or fill. Positive differences represent cut, meaning the soil is going to be removed, and negative differences represent fill, meaning that soil is going to be added. The volume of each grid cell is calculated by taking the average elevation difference at the 4 points of the cell and multiplying it by the cell area. The volumes of all the cells can be added together to determine the total amount of cut and fill needed for the site. However, this fill volume does not account for soil compaction. When fill soil is compacted, it occupies less volume than it did as loose soil, so more loose soil must actually be brought to the site than the raw fill volume amount. To account for this, the total fill volume is divided by a compaction factor, which represents the fraction of loose soil volume that remains after soil compaction. 

Load and Resistance Factor Design, or LRFD, is a limit state design that uses different factors applied to the loads and material resistances as opposed to using a single factor for both. This design is very similar to strength design, which is almost exclusively used in reinforced concrete. The formula for LRFD is as follows:

λΣ(γiQi) ≤ φRn 

where γi represents load factors, φ represents in the strength reduction factors, Q represents the loads and their effects on structural elements, R represents the resistance of said structural elements, and λ is an additional factor (smaller than 1.0) that is used when all loads being at maximum intensity due to multiple load factors being in use is unlikely. A strength reduction factor is a factor of safety applied to a moment capacity of a section; in other words, strength reduction factors are used to prevent a worst case scenario structural collapse. For axial compression, two different strength reduction factors are given by the building code: 0.65 for tied columns and 0.75 for spiral columns. For shear and bending, the strength reduction factors are 0.75 and 0.9 respectively. Loads are calculated with tributary areas using the following formula:

w = (D + L)(tributary area)

where w is the total distributed weight, D represents the dead load, and L represents the live load. 

Reinforced concrete is concrete with steel bars placed inside in order to provide extra stability. These bars are built to withstand both tension and compression, making reinforced concrete a very good option to support heavy loads. The formulas for reinforced concrete often involve finding the area of the different components. The net area of the concrete can be calculated using the following formula:

Ac = Ag - As

where Ac represents the net concrete area, Ag represents the gross cross-sectional area of the concrete column, and As represents the cross-sectional area of the longitudinal reinforcement. Another formula using areas is the equation for reinforcement ratio:

ρg = As/Ag 

where ρg is the reinforcement ratio of the longitudinal steel to the gross area. The last equation essential to this project and understanding the structural integrity of reinforced concrete is the formula for calculating the axial compressive strength of a reinforced concrete member:

Pn = 0.85fc'(Ac) + fyAs

where Pn is the ultimate failure load of the axially loaded column, fc' is the cylinder strength of the concrete, and fy is the yield stress of the steel used in the concrete column. Another formula for calculating the axial compressive strength of a reinforced concrete column is the following:

Pu = 1.2D + 1.6L ≤ ϕα(0.85fc'Ac + fyAs)

where Pu is the factored load, or "design load;" D represents the dead load; L represents the live load; ϕ represents strength reduction factors, and α represents another reduction factor that accounts for accidental eccentricities.

Some important units and vocabulary to know for this project are the following: -  PSF (Pounds per Square Foot): A unit of pressure or distributed load equal to a force of one pound-force applied over an area of one square foot (1lbf/ft^2). - PSI (Pounds per Square Inch): A unit of pressure or stress equal to a force of one pound-force over an area of one square inch (1lbf/in^2). - Kip (Kilopound): A unit of force equal to 1,000 pounds-force, used to simplify large numbers when calculating heavy loads in buildings and bridges. The allowable soil bearing is the maximum safe load per unit area (pressure) that the ground (soil) can support before it completely shears or breaks. Usually measured in pounds per square foot (psf) or kilopascals (kPa).
Footing is the lowest, widening part of a building’s foundation that makes direct contact with the ground to safely spread and support a structure’s weight into the earth. There are three important failure modes in construction. First is one-way shear, which happens when a footing cracks across its entire width because the concrete couldn’t resist the vertical forces acting on it. Second is a two-way shear, also known as the punching shear, which occurs when the column pushes down through the footing, causing the concrete around the column to fail. Lastly is bending or flexure, which happens when the footing bends under the loads acting on it. The cracks usually form on the bottom surface of the footing where tension develops.
Footing width, footing thickness, and area of steel in reinforcement are governed by the different failure modes. Footing width is governed by soil bearing pressure since the footing must be wide enough to spread the building load safely to the soil. Footing thickness is governed by the one-way shear, two-way shear failure modes since a thicker footing can resist larger shear forces and reduce the risk of cracking or punching shear failure. While the area of steel reinforcement is governed by bending (flexure). The steel reinforcement is added to resist the tension caused by bending. More bending usually requires more steel.

MWFRS, or main wind frame resisting system, is the main structure of the building designed to resist the shear forces exerted by wind. In our case, we will assume that the main wind frame resisting system is the outermost columns of the building on both the windward and leeward side. 

Wind pressure is calculated using the equation:
	 	P = G(qCp-qiCpi)
G is the gust factor and equals 0.85.
Cp is the wall pressure coefficient for the windward side and equals 0.8
Cpi is the wall pressure coefficient for the leeward side and it varies according to the ratio of building length to building breadth. Because in our case the building is square, Cpi equals -0.5. 
q is the wind velocity pressure and is calculated as 0.00256*Kz*Kzt*Kd*V2 
Kz is the velocity pressure exposure coefficient and is calculated as 
2.01*(z/zg)2/α where z is a given height >=15 feet and a varies in relation to zg 
(the atmospheric boundary layer) as follows: (11.5, 700); (9.5, 900); (7, 1200).
 qi is calculated in the same way as q but z is the max height of the building
 Kzt is the topographic factor which we are assuming to be 1.0 in this case.
 Kd is the wind directionality factor (0.85)
 V is the velocity of the wind (115mph by default)  
For our initial algorithm we will work with fixed wind pressure zones, however, this equation above will serve for more accurate calculations in future milestones. 

The shear force exerted by the wind on a given column can be calculated as the distance between columns times the wind pressure at the column height times the height of the column. This force is distributed evenly between the top and bottom diaphragm of each column. In this project we will assume that the floor of each story is a solid diaphragm. 

Overturning moment is the clockwise rotational force exerted by the wind on a building. It can be calculated as the sum of the wind shear forces exerted on the building’s diaphragms times their respective lever arms, that is the distance between the floor of each story and the base of the building. 

Overturning moment creates force couples. Force couples are forces that are equal and in opposite directions. In our case, the force couples will be the tension caused by the wind on the windward, or unloaded, side of the building and the compression caused by the wind on the leeward, or loaded, side. (See attached image 'BuildingForces.png' for a visual representation of the forces as applied on the building.)

Overturning moment causes strain on the building. On the windward side, the overturning moment exerts ‘uplift’ or a vertical force on the building that pushes it out of the ground. This uplift is mitigated by the dead load, or weight, of the building itself. The resulting net force causes the windward columns to experience tension. On the leeward side, the overturning moment pushes the building into the ground causing the leeward columns to experience compression. This compression is increased by the dead load, or weight, of the building itself. This compression is counteracted by the normal force exerted by the soil. Allowable soil bearing is the soil’s ability to exert a normal force that counteracts the combined compression force of the overturning moment and the dead load. 

References: 
https://steelcalculator.app/reference/concrete-footing-design/
https://jonochshorn.com/structuralelements/Ochshorn-Structural-Elements-3.3.pdf
https://www.ce.memphis.edu/1112/notes/project_3/ponds/cut-and-fill_1.pdf
https://www.ce.memphis.edu/1112/homework/Spring_2026/assignment_13_part2.html
![Failure Modes Sketches](Milestone_D_Sketches.jpg)
https://mcvicker.com/vwall/page001.htm
https://www.bgstructuralengineering.com/BGSMA/BGTribArea/BGSMA_TA_03.htm
https://www.littlepeng.com/single-post/wind-load-calculation-as-per-asce-7-16

## Algorithms

### Role 1 -Lilly Lakireddy
Cut and Fill
#### Input Data
* existing elevation grid = imported from cut_fill_1.py
* cell area = imported from cut_fill_1.py (ft^2)
* starting proposed elevation = 95 ft
* increment = 3 in
* upper_bound = celing above highest elevation, to stop increasing
* compaction factor = tbd
* on_site_rate = $5 per yd^3 (cost to move material within the site)
* off_site_cut_rate = $15 per yd^3 (cost to take away excess cut)
* off_site_fill_rate = $25 per yd^3 (cost to bring in additional fill)



#### Steps

Function compute_differences(original_elevations, proposed_elevations):

1. For each point, subtract proposed elevation from original elevation (positive = cut, negative = fill)
2. Store differences in a grid matching the input shape
3. Return the grid of differences

Function compute_volumes(elevation_differences, cell_area):

1. For each grid cell (bounded by 4 neighboring points):
   1. Average the 4 corner differences
   2. Multiply the average by cell_area to get the volume in cubic feet
2. Return the list of cell volumes (ft^3)

Function calc_total_cut(volumes):

1. Sum all positive volumes
2. Ignore zero and negative volumes
3. Return the total cut (ft^3)

Function calc_total_fill(volumes):

1. Sum all negative volumes
2. Ignore zero and positive volumes
3. Take the absolute value of the sum
4. Return the total fill (ft^3)

Function adjust_fill_for_compaction(total_fill, compaction_factor):

1. Divide total_fill by compaction_factor, since compacted fill takes up less volume than the loose soil used to create it
2. Return the compaction-adjusted total fill (ft^3)

Function convert_cf_to_cy(volume_cf):

1. Divide volume_cf by 27, since 1 cubic yard = 27 cubic feet
2. Return the volume in cubic yards

Function calc_earthwork_cost(total_cut_cy, total_fill_cy, on_site_rate, off_site_cut_rate, off_site_fill_rate):

1. Calculate on-site cost as on_site_rate times (total_cut_cy + total_fill_cy), since every yard moved on-site costs the same regardless of whether it ends up balanced
2. Determine the off-site cost:
   1. If total_cut_cy is greater than total_fill_cy, there is surplus cut: off-site cost = off_site_cut_rate × (total_cut_cy − total_fill_cy)
   2. Otherwise there is a fill shortfall: off-site cost = off_site_fill_rate × (total_fill_cy − total_cut_cy)
3. Add on-site cost and off-site cost together
4. Return the total earthwork cost ($)

Function main():

1. Import original_elevations and cell_area
2. Set compaction_factor, proposed_elevation, increment, and upper_bound
3. Initialize best_proposed_elevation, best_total_cut, best_total_fill, best_total_cost, and best_total_imbalance as empty
4. While proposed_elevation ≤ upper_bound:
   1. Build a proposed elevation grid at the current value
   2. Call compute_differences to get the differences grid
   3. Call compute_volumes to get the volumes list
   4. Call calc_total_cut and calc_total_fill to get total cut and raw total fill
   5. Call adjust_fill_for_compaction to get the compaction-adjusted total fill
   6. Call convert_cf_to_cy on both total cut and adjusted total fill
   7. Call calc_earthwork_cost to get the total cost for this elevation
   8. Set imbalance = |total cut − adjusted total fill|
   9. If no best value exists yet, or imbalance < best_total_imbalance, save the current proposed_elevation, total cut, total fill, total cost, and imbalance as the new best
   10. Increase proposed_elevation by increment
5. Report best_proposed_elevation, best_total_cut, best_total_fill, and best_total_cost

'''
analytic equations:

Elevation difference at a point:
difference = original elevation − proposed elevation
(positive = cut, negative = fill)

Volume of one grid cell:
volume = cell area × (average of the 4 corner differences)

Total cut:
total cut = sum of all positive cell volumes

Total fill (raw):
total fill = absolute value of (sum of all negative cell volumes)

Compaction-adjusted fill:
adjusted fill = total fill ÷ compaction factor

Cubic feet to cubic yards:
volume (yd^3) = volume (ft)^3 ÷ 27

On-site cost:
on-site cost = $5 × (total cut in yd^3 + adjusted fill in yd^3)

Off-site cost:
if total cut > adjusted fill: off-site cost = $15 × (total cut − adjusted fill), in yd^3
otherwise: off-site cost = $25 × (adjusted fill − total cut), in yd^3

Total cost:
total cost = on-site cost + off-site cost
'''


---

### Role 2 - Beckham
Structural Engineering

#### Input Data

design_load = (1.2 * 120 + 1.6 * 100), in kips
phi = strength reduction factor = 0.65
alpha = secondary reduction factor = 0.80

#### Steps


### acceptable_reinforcement_ratios()

- when acceptable_reinforcement_ratios is called for, run the following commands
	- create an empty list, acceptable_ratios
  - Count by some increment, i, from some starting ratio, r1, to some ending ratio, r2,
    - for a load of design_load kips
		  - if design_load is less than or equal to bearing capacity (0.65*0.80(0.85*[strength of concrete]*[net concrete area] + [yield strength]*[rebar area]))
		    - add i to acceptable_ratios

### design_column()

- when design_column is called for, run the following commands
	- create an empty list, dimensions_with_ratios
  - Count each item in the list acceptable_ratios, for a load of design_load kips
	- calculate net concrete area using the formula (design_load/0.85*0.80*[strength of concrete]*0.65)-([yield strength]*[rebar area]) and assign it to a number, ac
	calculate the gross cross-sectional area of the concrete column using the formula ac+[rebar area] and assign it a number, ag
	- calculate 0.85*[strength of concrete]*ac + [yield strength]*[rebar area] and assign it a number, pn
	- if pn, rounded up to the nearest 2 inches, meets or exceeds design_load,
		- add pn and the current value in acceptable_ratios to dimensions_with_ratios

### main()

- run acceptable reinforcement ratios with load design_load and ratios of r1 and r2 with an increment of i



---

### Role 3 - Ali Aljamal
Footing Design

#### Input Data
Symbols:
* d = effective depth
* t = total footing thickness(in)
* cover = 3 in
* db = bar diameter of bottom reinforcement (in) = ?
* qu = factored net upward pressure
* Mu = factored bending moment at column face
* B = sqrt(Af). Square root of required footing area
* L_cant = cantilever length from column face to footing edge
* c = column dimension (in)
* Pu = factored column load
* As_min = minimum reinforcement
* b = footing width (in)
* As_req = required steel area
* flexure_phi = 0.9 (flexure)
* two_way_shear_phi = 0.75 (shear strength reduction factor)
* fy = steel strength = 60,000 psi
* a = stress block depth guess
* f'c = specified compressive strength = ???
* Af = Required footing area = P_service / qa
* qa = allowable soil bearing pressure =?
* P_service = unfactored column load = dead load + live load + footing self-weight + soil overburden
* bo = punching perimeter = 4 * (c + d)
* Vu = punching force
* phi_Vc = concrete punching shear capacity
* lambda = 1
* Service load = dead load + live load = 120 + 100 = 220 kips
* Steel strength = 60,000 psi
* Concrete compressive strength = 4000 psi
* Ab = Area of bar = 0.6 in^2
* Factored load = the service load with safety margins built in: it is 1.2 * dead load + 1.6 * live load. In this case for milestone D it will be (1.2*120) + (1.6*100) = 304kips
* Cover is the minimum thickness of concrete between the outer surface of the footing and the rebar inside it which is a minimum of 3in.

#### Steps

### main()

1- Set the known values: dead load, live load, column width, soil bearing, material strengths, cover, and rebar size.

2- Required footing area = service load / allowable soil bearing

3- Footing dimension =  square root of the required footing area, rounded up to the next multiple of 3in. Rounding down would overload the soil.
* B = sqrt(Af) 

4- Cantilever length from column face to footing edge is (footing width - column width) / 2 (ft)
* L_cant = (B - c) / 2

5- Stress block depth is guessed block depth * steel strength / (0.85 * concrete compressive strength * footing width)

6- Soil pressure is factored load / footing width^2

7- Call design_thickness_area_steel with the factored load, footing width, and column width. It returns a list of thickness and a list of steel areas.

8- For each thickness that came back:
    - Find the number of bars needed. This is the required steal area / area of one bar and round up to the next whole number to get a whole bar.

    - Find the length of one bar: footing width minus 2 * cover.

    - Total rebar length = 2 directions * number of bars * length of one bar.

9- Pick the thickness with the smallest total rebar length. If two tie, pick the thinner one, since it uses less concrete.

10- If no thickness passed the shear check, say none did and stop.

11- Report the footing width, thickness, number of bars, bar size, and total rebar length.


### design_thickness_area_steel()

1 -Start with two empty lists: one for thicknesses, one for steel areas

2 - For each thickness from 12 in to 28 in, in 1 in increments:

  - Find the effective depth. It is the total footing thickness - cover (3in) - (bar diameter of bottom reinforcement / 2):
  - d = t - cover - db/2


  - Two-way shear check. 
    - Find the critical perimeter, 4 x (column width dimension + effective depth).
      - Punching perimeter = 4 * (c + d)
    - Find the punching force, which is soil pressure * [footing width^2 - (column width + effective depth)^2]
    - Find the concrete’s punching shear capacity, which is 0.75 * 4 * sqrt (of concrete strength or specified compressive strength in psi) * critical perimeter * effective depth. Divide by 1000 to get kips.
      - phi_Vc = phi * 4 * lambda * sqrt(f'c) * bo * d / 1000

  - If the force is bigger than the capacity, this thickness is too thin. Skip it and move to the next.

  - Otherwise, call design_area_steel function to get the steel area.

- Add the thickness and steel area to the lists.

Return both lists.



### design_area_steel()

1- Find the cantilever length, the distance from the column face to the footing edge = (footing width - column width) / 2
  - L_cant = (b - c) / 2

2- Find factored net upward pressure equation:  
  - qu = Pu / (B^2)

3- Find the bending moment at the column face = soil pressure * sqrt req footing area * (cantilever length from column^2)  / 2
  - Mu = qu * B * L_cant^2 /2



4- Guess the stress block depth = 0.1 * effective depth

5- Repeat the following:

  - Update the stress block depth = steel area * steel strength / (0.85 * concrete strength * footing width)
   a = As * fy / (0.85 *f'c * b)


  - Steel area = moment / (0.9 * steel strength * (effective depth - guessed stress block depth /2))
    - As_req = Mu / (flexure_phi * fy * (d - a/2))

  - Number of bars = steel area / area of one bar, rounded up to a whole bar.
  - num_bar = ?


  If the number of bars is the same as last time, stop. Otherwise repeat.

Minimum reinforcement check. Minimum steel = 0.0018 * footing width * total footing thickness

* minimum reinforecement equation:
As_min = 0.0018 * b * t

Return the steel area.

---

### Role 4 -Daniel Gonzalez
Wind Resisting System

#### calculate_wind_shear()
The purpose of this algorithm is to calculate the wind shear given a number of stories ‘n’, the height of building’s stories ‘H’, and a spacing between columns.

### Input Data
* The number of stories 'n'
* The height of the building's stories 'H'
* The spacing between columns 

### Steps
(Note: The roof is considered a story in my algorithm so n = n + 1. 
  I also use ‘floor’ to indicate the bottom diaphragm of each story) 

Shear force (SF) equals wind pressure of the given zone [given by wind_pressure() of the current z] times column spacing times a height ‘h’ (h has a max of half the height of a story).

* n = n + 1
* The height ‘z’ of a floor equals 0
* for every story of the building	 	
  * If z minus H/2 and z are within the same wind zone.
	  * Calculate SF with h equaling H/2.
  * Otherwise, calculate SF for an h that equals [wind zone height - (z - H/2)] and then Calculate SF for an h that equals (z - wind zone height).
  * Add (SF, z) to a list
  * If z height does not equal (n-1) times H.
    * If z plus H/2 and z are within the same wind zone.
      * Calculate SF with h equaling H/2.
	  * Otherwise calculate SF for h equaling (wind zone height - z) and then
    Calculate SF for an h that equals (z + H/2 - wind zone height).
	    * Add (SF, z) to a list
  * Add the height of a story ‘H’ to z to pass to the next floor.

#### wind_pressure()
The purpose of this algorithm is to find the wind pressure at a given height ‘z’ given a list of wind zones and their associated pressures.

### Input Data
The wind zones found in common.py
A height 'z'

### Steps
* Previous wind zone max height = 0
* For every pair of wind zone max height and associated pressure in the list		
	* If height z is between previous wind zone max height and wind zone height
		  * Write down the associated pressure and the distance between the next wind zone max height and the current height ‘z’ and don't continue the algorithm.
  * Previous wind zone max height = wind zone max height

### main()
Add all the overturning moments where each moment[i] equals the product of a wind shear created by calculate_wind_shear() and its associated floor height.
  *   Overturning Moments = calculate_wind_shear()
  *   Overturning Moment = ∑(Overturning moments[i]*Associated Floor Height[i])

Calculate the tension and compression couple by dividing the total overturning moment by the depth of the building (the distance between the windward and leeward columns).
  *   Wind_Tension = Wind_Compression = Overturning Moment/Depth of Building
      
Calculate the uplift by subtracting the dead load from the tension.
  *   Uplift = Wind_Tension - 0.9*Dead Load (conservative estimate of the dead load)

Check if the allowable soil bearing is at the footing is greater or less than the sum of the compression caused by the overturning moment, the dead load, and the live load. 
  *   Total Compression = Wind_Compression + Dead Load + Live Load
  *   Is Allowable Soil Bearing >= Total Compression?
