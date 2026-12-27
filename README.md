# Project Building Plan

## Description

Designing a building on a particular terrain, with a building footprint area, a number of stories, and a uniform story height in mind presents a complex engineering problem. Our project offers a streamlined solution to this challenge by calculating the building's structural details when the user provides an elevation workbook, a building footprint area, a number of stories, and uniform story height.

## Installation

```
conda install numpy
conda install pandas
conda install matplotlib
conda install streamlit
pip install python-calamine
```

## Usage

```
streamlit run app.py
```

## Features

- Computes cut and fill volumes, accounting for soil compaction.
- Estimates costs for on-site soil movement, importing fill, and removing excess soil.
- Tests uniform elevation shifts in 2-inch increments to find the lowest-cost option.
- Reports the selected elevations, volumes, and cost, and displays a contour plot of cut and fill.
- Sifts through every possible candidate spacing in both directions
- Calculates the tributary area for a central column for each candidate spacing
- Calculates the dead and live loads per column for each candidate spacing
- Calculates the required column width
- Selects the best reinforcement ratio for the columns
- Calculates the footing loads from the column grid column design selected
- Calculates the service load and factored load for each footing
- Checks every candidate footing thickness from 12 to 36 in (in 2 in steps) at the same time using NumPy arrays
- Checks two-way shear at half the effective depth and one-way shear at the effective depth
- Applies the minimum steel requirement, rounds bar count up to a whole number of #7 bars providing reinforecment in both directions
- Reports footing width and thickness, steel area, and bar count per direction, and total cost, and reports when no thickness passes every check
- Passes the footing area on to the wind check so soil bearing is checked against the real footing size
- Selects the design which is the most feasible and the smallest reinforcement ratio possible with that spacing
- Calculates the overturning moment experienced by a windward column. 
- Calculates the wind tension and compression couple. 
- Checks if the building experiences uplift.
- Checks if the allowable soil bearing is exceeded.

## Running Tests

The project files include an elevation workbook labeled "cut_fill_data.xls" for testing. Use $22500ft^2$ as the footprint area, 5 as the number of stories, and 13ft as the uniform story height. The project will select 24x17ft for column spacing with a column width of 15.49in. It will select 10ft for the footing width with a footing thickness of 24in and 11 #7 steel bars for a cost of $1424.61. It will calculate the earthwork cost to be $8644.63.

## Roadmap

In the future, we plan to accomodate for different column shapes, such as circular columns. We also plan to allow for more variety in the materials that the buildings use, such as different types of steel, concrete, and different dead and live loads for each floor (assuming that they are known). In general, our program could use more customization and input from the user instead of relying on a common dataset for constants. The user may be using different types of steel or concrete as well as different floor thicknesses, which would result in different values for steel yield strength and dead and live loads. We also plan to replace the current simplified model for overturning moment with a more exact model that calculates the wind shear at every point along the height of the building instead of only at the midpoints of each floor.

## AI Use Statement

AI was used for research purposes in order to solve case-specific problems in our code. Prompts included questions about specific documentation and tools for particular algorithmic implementations. AI-generated code was only used in the construction of the project's website.

## Authors and Acknowledgment
Authors: Ali Aljamal, Beckham Lieu, Daniel Gonzalez, Lilly Lakireddy

We would like to thank Dr. Lipp, Conner Bolen and our TA Amir for their input and advice throughout the project. 


