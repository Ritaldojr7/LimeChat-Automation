from google.oauth2.service_account import Credentials
import gspread


def get_gsheet_client(creds_path="data/credentials.json"):
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
    return gspread.authorize(creds)


def write_result_to_sheet(
    ws,
    test_id,
    actual,
    deviation,
    dev_type,
    polarity,
    intensity,
    effect,
    score,
    screenshot_path
):
    

    headers = ws.row_values(1)
    header_to_col = {h: i + 1 for i, h in enumerate(headers)}
    REQUIRED = [
        "TEST CASE ID",
        "BOT OUTPUT ACTUAL",
        "DEVIATION DIFFERENCE",
        "TYPE OF DEVIATION",
        "POLARITY OF DEVIATION",
        "INTENSITY OF DEVIATION",
        "EFFECT OF DEVIATION",
        "PERFORMANCE SCORE",
        "Screenshot"
    ]
    test_col_index = header_to_col["TEST CASE ID"]
    ids = ws.col_values(test_col_index)

    target_row = None
    for r, val in enumerate(ids, start=1):
        if str(val).strip() == str(test_id).strip():
            target_row = r
            break

    if target_row is None:
        raise Exception(f"Test ID {test_id} not found in sheet")
    write_map = {
        "BOT OUTPUT ACTUAL": actual,
        "DEVIATION DIFFERENCE": deviation,
        "TYPE OF DEVIATION": dev_type,
        "POLARITY OF DEVIATION": polarity,
        "INTENSITY OF DEVIATION": intensity,
        "EFFECT OF DEVIATION": effect,
        "PERFORMANCE SCORE": score,
        "Screenshot": screenshot_path
    }
    for col_header, value in write_map.items():
        if col_header in header_to_col:
            col_index = header_to_col[col_header]
            ws.update_cell(target_row, col_index, str(value))
