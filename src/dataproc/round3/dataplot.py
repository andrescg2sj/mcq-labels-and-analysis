import pandas as pd
from PIL import Image, ImageDraw

from dataproc.groupstats import group_table
from dataproc.round3.basic import DATA_FILE_R3
from dataproc.round3.config import R3_EXTENDED_FIELDS, R3_FIELD_IDS



def draw_cell(draw : ImageDraw, 
    target_row_idx: int,
    col_idx_in_subset : int, scale):

    # Find the X position based on the column's index in our subset list

    # Calculate bounding box coordinates for the small red rectangle
    x0 = col_idx_in_subset * scale
    y0 = target_row_idx * scale
    x1 = x0 + scale
    y1 = y0 + scale

    # Draw the red rectangle (RGB: 220, 20, 60)
    red_color = (220, 20, 60)
    draw.rectangle([x0, y0, x1, y1], fill=red_color)

    pass



def draw_dataframe_grid(
    df: pd.DataFrame,
    columns_to_draw: list,
    output_path: str = "dataframe_grid.png",
    scale: int = 20,
):
    """Draws a visual grid of a dataframe slice using Pillow.

    Args:
        df: The input pandas DataFrame.
        columns_to_draw: List of column names defining the width of the grid.
        target_row_idx: The row index to check for the 'D' marker.
        target_col_name: The column name to check for the 'D' marker.
        output_path: The filename to save the generated image.
        scale: Pixel size for each individual cell (default 20x20 pixels).
    """
    # 1. Calculate dimensions based on rows and specified columns
    num_rows = len(df)
    num_cols = len(columns_to_draw)

    image_width = num_cols * scale
    image_height = num_rows * scale

    # 2. Create the base image (Default Green Rectangle)
    # Using a nice standard green (RGB: 34, 139, 34)
    green_color = (34, 139, 34)
    img = Image.new("RGB", (image_width, image_height), color=green_color)
    draw = ImageDraw.Draw(img)

    for target_row_idx, row in enumerate(df.index):

        for col_idx, col_name in enumerate(columns_to_draw):

        # 3. Check the specific cell for the string "D"
        # Ensure the requested column is actually part of our drawn grid
            try:
                # Fetch the value using .iloc for row index and .at/loc for column
                cell_value = df.at[df.index[target_row_idx], col_name]

                if str(cell_value) == "D":
                    draw_cell(draw, target_row_idx, col_idx, scale)


            except IndexError:
                print("Error: The provided row index is out of bounds.")
            except KeyError:
                print("Error: The provided column name does not exist in the DataFrame.")

    # 4. Save the image
    img.save(output_path)
    print(
        f"Image successfully saved to {output_path} ({image_width}x{image_height} px)"
    )

def example():
    # Create a dummy dataframe (5 rows, 4 columns)
    data = {
        "A": [10, 20, 30, 40, 50],
        "B": ["X", "X", "D", "X", "X"],  # 'D' is at Row Index 2
        "C": [1.1, 2.2, 3.3, 4.4, 5.5],
        "D_col": ["Yes", "No", "Yes", "No", "Yes"],
    }
    sample_df = pd.DataFrame(data)

    # Define the subset of columns we want our image width to represent
    selected_columns = ["A", "B", "C"]

    # Target row index 2, column 'B' (which contains "D")
    draw_dataframe_grid(
        df=sample_df,
        columns_to_draw=selected_columns,
        target_row_idx=2,
        target_col_name="B",
        scale=30,  # 30x30 pixels per cell
    )

# --- Example Usage ---
if __name__ == "__main__":
    df = pd.read_csv(DATA_FILE_R3)

    grp_df = group_table(df, cmp_columns=R3_EXTENDED_FIELDS, count=True)

    selected_columns = R3_EXTENDED_FIELDS

    draw_dataframe_grid(
        df=grp_df,
        columns_to_draw=selected_columns,
        scale=30,  # 30x30 pixels per cell
    )

