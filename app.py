"""Building Design Web App (A Milestone)

A Streamlit page for the integrated building design program. The user uploads
an elevation workbook and enters the building inputs; the page runs the
design and shows the cut/fill, column, footing, and wind results in tabs.

Run it from the project folder with:
    streamlit run app.py

What the page expects main.main() to return
-------------------------------------------
main.main(workbook, footprint_area, stories, story_height) must return None
when no feasible design exists, otherwise a dict shaped like this:

    {
      "passes": bool,                        # True if every check passes
      "cut_fill": {
          "figure": matplotlib Figure,       # the contour plot
          "shift_ft": float,                 # selected uniform shift (ft)
          "elevations": 2D array,            # selected proposed elevations (ft)
          "cut_yd3": float,                  # total cut, positive (yd^3)
          "fill_yd3": float,                 # total fill, negative (yd^3)
          "cost": float,                     # total earthwork cost ($)
      },
      "column": {
          "spacing_x": float, "spacing_y": float,    # actual spacing (ft)
          "width_in": float,                         # column width (in)
          "ratio": float,                            # e.g. 0.01 for 1%
          "dead_lb": float, "live_lb": float,        # optional, per column
      },
      "footing": {                           # footing_design.design_footing()
          "width": float, "thickness": float,        # (in)
          "area": float,                             # (ft^2)
          "steel_area": float,                       # per direction (in^2)
          "num_bars": float,                         # per direction
          "cost": float,                             # ($)
      },
      "wind": [                              # one entry per direction checked
          {"direction": str, "spacing_ft": float,
           "moment_kipft": float, "couple_kips": float,
           "uplift_ok": bool, "bearing_ok": bool},
          ...
      ],
    }
"""
import matplotlib

matplotlib.use("Agg")  # draw figures in memory; the web page displays them

import contextlib
import io
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from pathlib import Path
from io import BytesIO
# Set to False once main.main() returns the dict described above.
# While True, the page shows sample numbers so the layout can be built
# and tested before the rest of the program is finished.
USE_DEMO_DATA = False

# UNSAFE MODE: if main.main() returns None, rebuild the results by reading the
# text it printed. This breaks silently if anyone edits a print statement.
# Turn it off once main.main() returns the results dictionary.
PARSE_PRINTED_OUTPUT = True

# Sheet names required by the B Milestone workbook format
REQUIRED_SHEETS = ("Original elevations", "Proposed Elevations")
GRID_SPACING_FT = 10  # each workbook cell is 10 ft x 10 ft


# ---------------------------------------------------------------------------
# Input checks
# ---------------------------------------------------------------------------
def validate_numbers(footprint_area, stories, story_height):
    """Check the numeric inputs and return a list of error messages.

    Parameters:
        footprint_area (float): area of one floor (ft^2)
        stories (int): number of stories
        story_height (float): height of one story (ft)

    Returns:
        list of str: one message per problem; empty if all inputs are valid.
    """
    errors = []
    if footprint_area <= 0:
        errors.append("Footprint area must be greater than 0 ft².")
    elif np.sqrt(footprint_area) < 10:
        # The column search starts at 10 ft, so a narrower building has no
        # possible column grid.
        errors.append(
            f"A {footprint_area:,.0f} ft² footprint is only "
            f"{np.sqrt(footprint_area):.1f} ft wide; the building must be at "
            "least 10 ft wide (100 ft²) to fit one column bay.")
    if stories < 1:
        errors.append("Number of stories must be at least 1.")
    if story_height <= 0:
        errors.append("Story height must be greater than 0 ft.")
    return errors


def validate_workbook(uploaded_file):
    """Check that a workbook can be used by the design program.

    Only the basics are checked here: the file opens as an Excel workbook,
    it has the sheets "Original elevations" and "Proposed Elevations", and
    each sheet contains numbers. The exact grid layout (header rows, axis
    labels) is left to the cut/fill module, which reads the elevations; any
    problem it finds is shown on the page as an error.

    Parameters:
        uploaded_file: the file object from st.file_uploader, or None

    Returns:
        list of str: one message per problem; empty if the workbook is usable.
    """
    if uploaded_file is None:
        return ["Please upload an elevation workbook (.xls or .xlsx)."]

    try:
        sheets = pd.read_excel(uploaded_file, sheet_name=None, header=None)
    except ImportError as err:
        # Old .xls files need the xlrd package
        return [f"A package needed to read this file is missing: {err}"]
    except Exception as err:  # not an Excel file, or a damaged one
        return ["This file could not be read as an Excel workbook. Please "
                f"upload a .xls or .xlsx file. (Details: {err})"]
    finally:
        uploaded_file.seek(0)  # rewind so the design code can read it again

    missing = [name for name in REQUIRED_SHEETS if name not in sheets]
    if missing:
        return [f"The workbook is missing the sheet(s): {', '.join(missing)}. "
                f"Found: {', '.join(sheets) or 'none'}."]

    errors = []
    for name in REQUIRED_SHEETS:
        # Convert every cell to a number (text becomes NaN) and make sure
        # at least one elevation value is present
        numbers = sheets[name].apply(pd.to_numeric, errors="coerce")
        if numbers.notna().sum().sum() == 0:
            errors.append(f"The sheet '{name}' has no elevation numbers in it.")
    return errors


# ---------------------------------------------------------------------------
# Running the design
# ---------------------------------------------------------------------------
def demo_result():
    """Return sample results in the same shape main.main() should return."""
    # Sample grid: a slope with a bump, 20 x 20 cells at 10 ft spacing
    x = np.arange(20) * GRID_SPACING_FT
    xx, yy = np.meshgrid(x, x)
    elevations = 119.67 - xx / 10
    volumes = 4 * np.sin(xx / 40) * np.cos(yy / 50)  # yd^3 per cell

    fig, ax = plt.subplots(figsize=(6, 5))
    contour = ax.contourf(xx, yy, volumes, levels=15, cmap="RdBu")
    fig.colorbar(contour, ax=ax, label="Cut (+) / fill (−) volume (yd³)")
    ax.set_xlabel("Site distance, x (ft)")
    ax.set_ylabel("Site distance, y (ft)")
    ax.set_title("Cut/fill volume per cell (sample data)")

    return {
        "passes": False,
        "cut_fill": {"figure": fig, "shift_ft": -0.333, "elevations": elevations,
                     "cut_yd3": 755.94, "fill_yd3": -792.12, "cost": 8644.63},
        "column": {"spacing_x": 23.0, "spacing_y": 18.0, "width_in": 15.49,
                   "ratio": 0.01, "dead_lb": 227700, "live_lb": 215280},
        "footing": {"width": 120.0, "thickness": 24, "area": 100.0,
                    "steel_area": 6.48, "num_bars": 11, "cost": 1424.61},
        "wind": [
            {"direction": "x", "spacing_ft": 23.0, "moment_kipft": 1490.33,
             "couple_kips": 9.94, "uplift_ok": True, "bearing_ok": False},
            {"direction": "y", "spacing_ft": 18.0, "moment_kipft": 1166.34,
             "couple_kips": 7.78, "uplift_ok": True, "bearing_ok": False},
        ],
    }



# ---------------------------------------------------------------------------
# Reading results from printed text (unsafe: depends on exact print wording)
# ---------------------------------------------------------------------------
def last_number(text, pattern):
    """Return the last number matched by pattern in text, or None.

    Parameters:
        text (str): the captured program output
        pattern (str): regex with ONE group that captures the number

    Returns:
        float or None: the last match, with thousands commas removed.
    """
    matches = re.findall(pattern, text)
    return float(matches[-1].replace(",", "")) if matches else None


def parse_elevations(text):
    """Return the printed 'selected proposed elevations' grid as an array."""
    match = re.search(r"Selected proposed elevations.*?:\s*(.*?)Total cut",
                      text, re.S)
    if not match:
        return None
    rows = []
    for line in match.group(1).splitlines():
        numbers = re.findall(r"-?\d+\.?\d*", line)
        if numbers:
            rows.append([float(n) for n in numbers])
    # numpy prints each row over several lines; rebuild rows using the
    # number of '[' that start a row
    flat = [n for row in rows for n in row]
    n_rows = match.group(1).count("[") - 1
    if n_rows > 0 and len(flat) % n_rows == 0:
        return np.array(flat).reshape(n_rows, -1)
    return None


def parse_wind_blocks(text, spacing_x, spacing_y):
    """Return one wind-check dict per printed wind block (last two used)."""
    parts = text.split("Overturning Moment:")[1:]
    checks = []
    for part in parts:
        moment = re.match(r"\s*([\d,.]+)", part)
        couple = re.search(r"Wind Tension:\s*([\d,.]+)", part)
        # Only look at this block's own lines (up to the next report starts)
        block = re.split(r"Floor 1 Bottom|Shift:", part)[0]
        checks.append({
            "moment_kipft": float(moment.group(1).replace(",", "")) if moment else None,
            "couple_kips": float(couple.group(1).replace(",", "")) if couple else None,
            "uplift_ok": "did not cause uplift" in block,
            # Failure prints "exceeded by <n> psf"; passing prints "is not exceeded"
            "bearing_ok": re.search(r"exceeded by", block) is None,
        })
    checks = checks[-2:]
    for check, name, spacing in zip(checks, ("x", "y"), (spacing_x, spacing_y)):
        check["direction"], check["spacing_ft"] = name, spacing
    return checks


def parse_attempts(text, building_width):
    """Split the program output into one record per column grid it tried.

    Each attempt starts at a 'Spacing:' line and runs to the next one.

    Parameters:
        text (str): everything main.main() printed
        building_width (float): building width (ft), used for the sketch

    Returns:
        list of dict: one per attempt, in the order tried, each with
        spacing_x, spacing_y, column_width_in, footing (dict or None),
        wind (list of check dicts), passes (bool), and failed (list of str).
    """
    starts = [m.start() for m in re.finditer(r"Spacing:\s*[\d.]+\s*x", text)]
    attempts = []
    for begin, end in zip(starts, starts[1:] + [len(text)]):
        part = text[begin:end]
        sx, sy = (float(v) for v in re.search(
            r"Spacing:\s*([\d.]+)\s*x\s*([\d.]+)", part).groups())
        width = last_number(part, r"Footing width:\s*([\d,.]+)")
        footing = None
        if width is not None:
            footing = {
                "width": width,
                "thickness": last_number(part, r"Thickness:\s*([\d,.]+)"),
                "num_bars": last_number(part, r"Number of bars \(each way\):\s*([\d,.]+)"),
                "cost": last_number(part, r"Total cost:\s*\$?([\d,.]+)"),
            }
        wind = parse_wind_blocks(part, sx, sy)
        failed = []
        if footing is None:
            failed.append("no footing design")
        for check in wind:
            for label, ok in (("uplift", check["uplift_ok"]),
                              ("soil bearing", check["bearing_ok"])):
                if not ok:
                    failed.append(f"{label} ({check['direction']})")
        attempts.append({
            "spacing_x": sx, "spacing_y": sy,
            "column_width_in": last_number(part, r"Column width:\s*([\d,.]+)"),
            "footing": footing, "wind": wind,
            "passes": footing is not None and bool(wind) and not failed,
            "failed": failed, "building_width_ft": building_width,
        })
    return attempts


def parse_printed_output(text, figure):
    """Build the results dict from the program's printed text.

    Parameters:
        text (str): everything main.main() printed
        figure: the contour plot (matplotlib Figure) or None

    Returns:
        dict in the shape described at the top of this file, or None if the
        text says no design was found or the expected lines are missing.
    """
    if "No candidate design passes" in text or "Unsuccessful" in text:
        return None

    spacing = re.findall(r"Spacing:\s*([\d.]+)\s*x\s*([\d.]+)", text)
    if not spacing:
        raise ValueError("Could not find the column 'Spacing:' line in the "
                         "program output. See the program log below.")
    sx, sy = (float(v) for v in spacing[-1])

    width = last_number(text, r"Footing width:\s*([\d,.]+)")
    wind = parse_wind_blocks(text, sx, sy)
    elevations = parse_elevations(text)
    needed = {"footing width": width, "wind blocks": wind or None,
              "elevations": elevations}
    missing = [k for k, v in needed.items() if v is None]
    if missing:
        raise ValueError("Could not find in the program output: "
                         + ", ".join(missing) + ". See the program log below.")

    return {
        "passes": all(c["uplift_ok"] and c["bearing_ok"] for c in wind),
        "cut_fill": {
            "figure": figure,
            "shift_ft": last_number(text, r"Selected shift \(ft\):\s*(-?[\d.]+)"),
            "elevations": elevations,
            "cut_yd3": last_number(text, r"Total cut \(yd\^3\):\s*(-?[\d,.]+)"),
            "fill_yd3": last_number(text, r"Total fill \(yd\^3\):\s*(-?[\d,.]+)"),
            "cost": last_number(text, r"Total earthwork cost \(\$\):\s*(-?[\d,.]+)"),
        },
        "column": {
            "spacing_x": sx, "spacing_y": sy,
            "width_in": last_number(text, r"Column width:\s*([\d,.]+)"),
            "ratio": last_number(text, r"Reinforcement ratio:\s*([\d.]+)") / 100,
            "dead_lb": last_number(text, r"Dead load per column:\s*([\d,.]+)"),
            "live_lb": last_number(text, r"Live load per column:\s*([\d,.]+)"),
        },
        "footing": {
            "width": width,
            "thickness": last_number(text, r"Thickness:\s*([\d,.]+)"),
            "area": (width / 12) ** 2,
            "steel_area": last_number(text, r"steel area \(per direction\):\s*([\d,.]+)"),
            "num_bars": last_number(text, r"Number of bars \(each way\):\s*([\d,.]+)"),
            "cost": last_number(text, r"Total cost:\s*\$?([\d,.]+)"),
        },
        "wind": wind,
    }


def run_design(workbook, footprint_area, stories, story_height):
    """Run the integrated design program and return its results.

    Parameters:
        workbook: uploaded elevation workbook (file object)
        footprint_area (float): area of one floor (ft^2)
        stories (int): number of stories
        story_height (float): height of one story (ft)

    Returns:
        dict of results (see the module docstring), or None if no feasible
        design was found.
    """
    if USE_DEMO_DATA:
        return demo_result()

    # Imported here so the page still opens if main.py has an error;
    # the error is then shown on the page instead of a blank screen.
    import main as design_program

    import cut_fill

    plt.close("all")  # so only this run's figures are collected
    buffer = io.StringIO()
    # main.py calls cut/fill inside its retry loop, so it would run (and draw
    # another colorbar onto the same figure) once per attempt. Cut/fill does
    # not depend on the column grid, so run it once and reuse the answer.
    original_cut_fill = cut_fill.cut_fill_design
    cache = {}

    def cut_fill_once(*args, **kwargs):
        """Run the real cut/fill the first time; return that result after."""
        if "result" not in cache:
            cache["result"] = original_cut_fill(*args, **kwargs)
        return cache["result"]

    cut_fill.cut_fill_design = cut_fill_once
    try:
        with contextlib.redirect_stdout(buffer):
            try:
                result = design_program.main(workbook, footprint_area,
                                             stories, story_height)
            finally:
                # Keep the log even if main crashes, so it can be shown
                st.session_state["log"] = buffer.getvalue()
    finally:
        cut_fill.cut_fill_design = original_cut_fill  # always put it back

    if result is None and PARSE_PRINTED_OUTPUT:
        figures = [plt.figure(n) for n in plt.get_fignums()]
        result = parse_printed_output(buffer.getvalue(),
                                      figures[0] if figures else None)
    if isinstance(result, dict) and "attempts" not in result:
        # Rebuild the list of tried grids from the log (see parse_attempts)
        result["attempts"] = parse_attempts(buffer.getvalue(),
                                            float(np.sqrt(footprint_area)))
    return result


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------
def pass_fail(ok):
    """Return a short pass/fail label for a check result."""
    return "✅ Pass" if ok else "❌ Fail"


def show_cut_fill(cut_fill):
    """Display the contour plot, elevations, volumes, and earthwork cost."""
    st.subheader("Cut and fill")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Selected shift", f"{cut_fill['shift_ft']:+.3f} ft")
    col2.metric("Total cut", f"{cut_fill['cut_yd3']:,.2f} yd³")
    col3.metric("Total fill", f"{cut_fill['fill_yd3']:,.2f} yd³")
    col4.metric("Earthwork cost", f"${cut_fill['cost']:,.2f}")

    if cut_fill.get("figure") is not None:
        st.pyplot(cut_fill["figure"])
    else:
        st.info("No contour plot was returned by the cut/fill design.")

    st.markdown("**Selected proposed elevations (ft)**: rows and columns "
                f"are site distance in ft ({GRID_SPACING_FT} ft grid)")
    grid = np.asarray(cut_fill["elevations"])
    labels_y = [f"{i * GRID_SPACING_FT} ft" for i in range(grid.shape[0])]
    labels_x = [f"{j * GRID_SPACING_FT} ft" for j in range(grid.shape[1])]
    st.dataframe(pd.DataFrame(grid, index=labels_y, columns=labels_x).round(2))


def show_column(column):
    """Display the selected column spacing, width, and reinforcement ratio."""
    st.subheader("Column design")
    col1, col2, col3 = st.columns(3)
    col1.metric("Column spacing",
                f"{column['spacing_x']:.2f} × {column['spacing_y']:.2f} ft")
    col2.metric("Column width", f"{column['width_in']:.2f} in")
    col3.metric("Reinforcement ratio", f"{column['ratio'] * 100:.1f} %")
    if "dead_lb" in column and "live_lb" in column:
        st.write(f"Dead load per column: **{column['dead_lb']:,.0f} lb** · "
                 f"Live load per column: **{column['live_lb']:,.0f} lb**")


def show_footing(footing):
    """Display footing size, reinforcement per direction, and cost."""
    st.subheader("Footing design")
    col1, col2, col3 = st.columns(3)
    col1.metric("Footing width",
                f"{footing['width']:.0f} in ({footing['width'] / 12:.2f} ft)")
    col2.metric("Footing thickness", f"{footing['thickness']:.0f} in")
    col3.metric("Footing area", f"{footing['area']:.2f} ft²")
    col4, col5, col6 = st.columns(3)
    col4.metric("Steel area (per direction)", f"{footing['steel_area']:.2f} in²")
    col5.metric("Bars (per direction)", f"{footing['num_bars']:.0f} #7 bars")
    col6.metric("Total footing cost", f"${footing['cost']:,.2f}")
    st.caption("Reinforcement is placed in both directions; the steel area "
               "and bar count shown are for one direction.")


def show_wind(wind_checks):
    """Display overturning moment, couple, and uplift/bearing results."""
    st.subheader("Wind resisting system")
    st.caption("**Uplift**: the windward column's tension from overturning "
               "must not exceed its reduced dead load. "
               "**Soil bearing**: the leeward footing's pressure (gravity + "
               "wind compression) must not exceed the allowable soil bearing.")
    for check in wind_checks:
        st.markdown(f"**Wind direction {check['direction']}** "
                    f"(tributary width {check['spacing_ft']:.2f} ft)")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Overturning moment", f"{check['moment_kipft']:,.2f} kip·ft")
        col2.metric("Tension/compression couple", f"{check['couple_kips']:,.2f} kips")
        col3.metric("Uplift", pass_fail(check["uplift_ok"]))
        col4.metric("Soil bearing", pass_fail(check["bearing_ok"]))


def sketch_layout(attempt):
    """Return a small figure of the column grid over the building footprint."""
    width = attempt["building_width_ft"]
    fig, ax = plt.subplots(figsize=(2.6, 2.6))
    ax.add_patch(plt.Rectangle((0, 0), width, width, fill=False, lw=1.5))
    xs = np.arange(0, width + 1e-9, attempt["spacing_x"])
    ys = np.arange(0, width + 1e-9, attempt["spacing_y"])
    gx, gy = np.meshgrid(xs, ys)
    ax.plot(gx, gy, "s", color="tab:blue", ms=4)
    ax.set_xlim(-0.05 * width, 1.05 * width)
    ax.set_ylim(-0.05 * width, 1.05 * width)
    ax.set_aspect("equal")
    ax.set_xlabel("x (ft)", fontsize=8)
    ax.set_ylabel("y (ft)", fontsize=8)
    ax.tick_params(labelsize=7)
    fig.tight_layout()
    return fig


def show_attempts(attempts):
    """Display one card per column grid the program tried, in order."""
    st.subheader("All attempts")
    st.caption("The program tries column grids from largest to smallest "
               "tributary area and stops at the first one whose column, "
               "footing, and wind checks all pass. Squares in each sketch "
               "are columns on the building footprint.")
    if not attempts:
        st.info("No attempts were recorded.")
        return
    per_row = 3
    for start in range(0, len(attempts), per_row):
        cols = st.columns(per_row)
        for offset, attempt in enumerate(attempts[start:start + per_row]):
            number = start + offset + 1
            with cols[offset].container(border=True):
                st.markdown(f"**Attempt {number}: "
                            f"{attempt['spacing_x']:.1f} × "
                            f"{attempt['spacing_y']:.1f} ft**")
                if attempt["passes"]:
                    st.success("✅ Passes: selected design")
                else:
                    st.error("❌ Failed: " + ", ".join(attempt["failed"]))
                fig = sketch_layout(attempt)
                st.pyplot(fig)
                plt.close(fig)
                if attempt["column_width_in"] is not None:
                    st.write(f"Column: {attempt['column_width_in']:.2f} in")
                footing = attempt["footing"]
                if footing is not None:
                    st.write(f"Footing: {footing['width']:.0f} in wide, "
                             f"{footing['thickness']:.0f} in thick, "
                             f"{footing['num_bars']:.0f} bars/direction, "
                             f"${footing['cost']:,.2f}")
                for check in attempt["wind"]:
                    st.write(f"Wind {check['direction']}: "
                             f"uplift {pass_fail(check['uplift_ok'])}, "
                             f"bearing {pass_fail(check['bearing_ok'])}")


def show_results(result):
    """Display the overall verdict and one tab per design role."""
    if result is None:
        st.error("No feasible design was found: no column spacing passed the "
                 "column, footing, and wind checks together. Try a different "
                 "footprint, story count, or story height.")
        return

    if result["passes"]:
        st.success("✅ The integrated design passes all required checks.")
    else:
        failed = [f"{name} ({check['direction']} direction)"
                  for check in result["wind"]
                  for name, ok in (("uplift", check["uplift_ok"]),
                                   ("soil bearing", check["bearing_ok"]))
                  if not ok]
        st.error("❌ The integrated design does NOT pass all required checks. "
                 + (f"Failed: {', '.join(failed)}." if failed else ""))

    attempts = result.get("attempts")
    names = ["Cut/Fill", "Columns", "Footing", "Wind"]
    if attempts is not None:
        names.append("All attempts")
    tabs = st.tabs(names)
    with tabs[0]:
        show_cut_fill(result["cut_fill"])
    with tabs[1]:
        show_column(result["column"])
    with tabs[2]:
        show_footing(result["footing"])
    with tabs[3]:
        show_wind(result["wind"])
    if attempts is not None:
        with tabs[4]:
            show_attempts(attempts)


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------
def show_log():
    """Show everything the design program printed, if anything."""
    if st.session_state.get("log"):
        with st.expander("Program log (everything the design program printed)"):
            st.code(st.session_state["log"])


def clear_result():
    """Remove any earlier results so old numbers are not shown by mistake."""
    st.session_state.pop("result", None)
    st.session_state.pop("has_result", None)


def main():
    """Build the page: inputs in the sidebar, results in tabs."""
    st.set_page_config(page_title="Building Design", layout="wide")
    st.title("Building Design")
    st.write("Upload a site elevation workbook and enter the building inputs, "
             "then run the design.")

    if USE_DEMO_DATA:
        st.warning("Demo mode: results below are sample numbers, not "
                   "calculations from your inputs. Set USE_DEMO_DATA = False "
                   "in app.py to use the real design program.")

    with st.sidebar:
        st.header("Inputs")
        
        st.markdown("**Elevation workbook**")
        workbook = st.file_uploader(
            "Upload a different workbook",type=["xls", "xlsx"],
            help="Add an excel file containing sheets labeled 'Original elevations' and 'Proposed Elevations' .")
        st.markdown("""
            <style>
            .st-key-elevation_upload [data-testid="stFileUploaderDropzone"] {
                display: flex;
                flex-direction: column;
                align-items: flex-start;
                gap: 12px;
            }

            .st-key-elevation_upload
            [data-testid="stFileUploaderDropzone"]::before {
                content: "Upload a different workbook";
            }

            .st-key-elevation_upload
            [data-testid="stFileUploaderDropzoneInstructions"] {
                display: none;
            }

            .st-key-elevation_upload
            [data-testid="stFileUploaderDropzone"]::after {
                content: "Optional · XLS or XLSX";
                font-size: 0.85rem;
                opacity: 0.7;
            }
            </style>
        """, unsafe_allow_html=True)
        
        if workbook is None:
            default_path = Path(__file__).parent / "cut_fill_data.xls"
            workbook = BytesIO(default_path.read_bytes())
            st.info(
                "📄 Using: **cut_fill_data.xls**\n\n"
                "Example workbook included — ready to run")
            
        footprint_area = st.number_input(
            "Building footprint area (ft²)", min_value=0.0, value=22500.0,
            step=100.0, help="Area of ONE floor, not the total of all floors.")
        stories = st.number_input("Number of stories", min_value=1, value=5, step=1)
        story_height = st.number_input("Story height (ft)", min_value=0.0,
                                       value=13.0, step=0.5)
        run = st.button("Run design", type="primary")

    if run:
        errors = validate_numbers(footprint_area, stories, story_height)
        errors += validate_workbook(workbook)
        if errors:
            for message in errors:
                st.error(message)
            clear_result()
            return
        with st.spinner("Running the design..."):
            try:
                result = run_design(workbook, footprint_area, int(stories),
                                    story_height)
            except Exception as err:
                st.error(f"The design program stopped with an error: {err}")
                clear_result()
                show_log()
                return
        # Keep the result so it stays on screen when the page reruns
        st.session_state["result"] = result
        st.session_state["has_result"] = True

    if st.session_state.get("has_result"):
        show_results(st.session_state.get("result"))
    else:
        st.info("Enter the inputs in the sidebar and click **Run design**.")

    show_log()


# Streamlit runs this file as "__main__"
if __name__ == "__main__":
    main()
