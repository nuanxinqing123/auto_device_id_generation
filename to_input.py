import pandas as pd
import json
import os
from openpyxl import Workbook
from openpyxl.styles import Alignment

def convert_to_input_format(json_file_path):
    # Determine output file path
    # e.g. HT-101Pro-DW_Dicos.json -> HT-101Pro-DW_Dicos_Import.xlsx
    base_name = os.path.splitext(os.path.basename(json_file_path))[0]
    directory = os.path.dirname(os.path.abspath(json_file_path))
    output_file_path = os.path.join(directory, f"{base_name}_Input.xlsx")

    # Read data
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Transform data
    # Target columns: DeviceID, DeviceName, DeviceSn, Description, Secret
    rows = []
    for item in data:
        row = {
            'DeviceID': item.get('设备标识', ''),
            'DeviceName': item.get('设备名称', ''),
            'DeviceSn': item.get('设备标识', ''),  # Serial Number removed/empty
            'Description': '', # Using ProductID as Description
            'Secret': ''
        }
        rows.append(row)

    df = pd.DataFrame(rows)

    # Define columns order explicitly
    columns = ['DeviceID', 'DeviceName', 'DeviceSn', 'Description', 'Secret']
    df = df[columns]

    # Write to Excel using openpyxl for formatting
    wb = Workbook()
    ws = wb.active
    ws.title = "Devices"

    # Set up the custom header
    # Row 1: Merged title "Device Base Info"
    ws.merge_cells('A1:D1')  # Matching the template structure (A1:D1 merged)
    # Note: E1 is left separate as per template analysis? 
    # Or maybe it covers all. If headers are A-E, A1:D1 covers A-D. E1 is standard.
    # We'll stick to A1:D1 as observed.
    
    cell_a1 = ws['A1']
    cell_a1.value = "Device Base Info"
    cell_a1.alignment = Alignment(horizontal='center', vertical='center')

    # Row 2: Column Headers
    for col_idx, col_name in enumerate(columns, start=1):
        ws.cell(row=2, column=col_idx, value=col_name)

    # Data Rows (starting from row 3)
    for r_idx, row_data in enumerate(df.values, start=3):
        for c_idx, value in enumerate(row_data, start=1):
            ws.cell(row=r_idx, column=c_idx, value=value)

    # Save
    wb.save(output_file_path)
    print(f"Generated: {output_file_path}")

def main():
    # List of files to process
    # Assuming the files are in the same directory
    target_prefixes = [
        "HT-101Pro-DW_Dicos",
        "HT-100Pro-DW_Dicos"
    ]
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    for prefix in target_prefixes:
        json_path = os.path.join(current_dir, f"{prefix}.json")
        if os.path.exists(json_path):
            convert_to_input_format(json_path)
        else:
            print(f"File not found: {json_path}")

if __name__ == '__main__':
    main()
