import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

def get_gsheet_client(creds_path):
    scopes = ["https://www.googleapis.com/auth/spreadsheets",
              "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
    return gspread.authorize(creds)

def load_sheet_dataframe(sheet_id, worksheet_name, creds_path):
    """
    Returns: (df, worksheet_object)
    df = pandas DataFrame of all records (header row must match your column names)
    """
    client = get_gsheet_client(creds_path)
    sheet=client.open_by_key(sheet_id)  
    ws = sheet.worksheet(worksheet_name)
    values=ws.get_all_values()
    df = pd.DataFrame(values[1:], columns=values[0])
    df["PRODUCT CATEGORY"]=df["PRODUCT CATEGORY"].replace("",None).ffill()
    df["PRODUCT"]=df["PRODUCT"].replace("",None).ffill()
    df["TYPE OF QUESTION"]=df["TYPE OF QUESTION"].replace("",None).ffill()
    df=df.ffill()
    return df, ws
