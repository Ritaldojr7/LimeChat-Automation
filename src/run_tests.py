import time
import yaml
import pandas as pd
from datetime import datetime
from pathlib import Path
import traceback

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from src.sheet_reader import load_sheet_dataframe
from src.filters import filter_products
from src.bot_actions import (
    ask_question_and_get_manual_reply,
    complete_pre_chat_form,
    wait_for_bot_greeting
)
from src.comparer import compare_answers
from src.result_writer import write_result_to_sheet
from src.utils import take_screenshot
with open("config.yaml", "r") as f:
    cfg = yaml.safe_load(f)

SHEET_ID = cfg["google_sheet"]["sheet_id"]
WORKSHEET_NAME = cfg["google_sheet"]["worksheet_name"]
CREDENTIALS_PATH = cfg["google_credentials_path"]
FILTER_BY_PRODUCT = cfg.get("filter_by_product", "ALL")
BOT_URL = cfg["bot_url"]
REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(exist_ok=True)


def create_driver():
    """Create a local Chrome webdriver (not headless so you can manually press ENTER)."""
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-notifications")
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.set_page_load_timeout(60)
    return driver


def run():
    print("Loading sheet...")
    df, ws = load_sheet_dataframe(SHEET_ID, WORKSHEET_NAME, creds_path=CREDENTIALS_PATH)
    df = filter_products(df, FILTER_BY_PRODUCT)
    print(f"Found {len(df)} test(s) after filtering.\n")

    if df.empty:
        print("No tests to run. Exiting.")
        return

    driver = create_driver()
    try:
        driver.get(BOT_URL)
        print("Opened bot URL.")
        try:
            complete_pre_chat_form(driver)
        except Exception as e:
            print("complete_pre_chat_form raised:", e)
        try:
            wait_for_bot_greeting(driver)
        except Exception as e:
            print("wait_for_bot_greeting raised:", e)

        report_rows = []

        for idx, row in df.iterrows():
            test_id = row.get("TEST CASE ID", "")
            question = row.get("QUESTION TO BOT", "")
            expected = row.get("GROUND TRUTH EXPECTED", "")

            print(f"\n--- Running Test ID: {test_id} ---")
            print(f"Question: {question}")

            actual = "NO RESPONSE"
            screenshot_path = ""
            dev = ""
            dev_type = ""
            polarity = ""
            intensity = ""
            effect = ""
            score = 0
            status = "FAIL"

            try:
                
                actual = ask_question_and_get_manual_reply(driver, question)

                
                screenshot_path = take_screenshot(driver, test_id)

                
                dev, dev_type, polarity, intensity, effect, score = compare_answers(expected, actual)

                
                try:
                    write_result_to_sheet(
                        ws=ws,
                        test_id=test_id,
                        actual=actual,
                        deviation=dev,
                        dev_type=dev_type,
                        polarity=polarity,
                        intensity=intensity,
                        effect=effect,
                        score=score,
                        screenshot_path=screenshot_path
                    )
                except Exception as e:
                    print("Error writing result to sheet:", e)

                status = "PASS" if score >= 8 else "FAIL"
                print(f"Wrote results for Test ID {test_id} (Status: {status}, Score: {score})")

            except Exception as e:
                
                print(f"ERROR in Test ID {test_id}: {e}")
                print(traceback.format_exc())

                
                try:
                    screenshot_path = take_screenshot(driver, f"{test_id}_error")
                except Exception:
                    pass

                
                if isinstance(e, Exception) and str(e):
                    actual = f"ERROR: {str(e)}"

                status = "ERROR"

            
            report_rows.append([
                test_id, question, actual, expected, dev, dev_type, polarity,
                intensity, effect, score, status, screenshot_path
            ])

           
            time.sleep(0.2)

        
        df_report = pd.DataFrame(report_rows, columns=[
            "Test ID", "Question", "Actual", "Expected", "Deviation",
            "Deviation Type", "Polarity", "Intensity", "Effect",
            "Score", "Status", "Screenshot"
        ])

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_name = f"report_{timestamp}.csv"
        output_path = REPORTS_DIR.joinpath(output_name)
        df_report.to_csv(output_path, index=False)

        print("\nLocal report saved to:", str(output_path))
        print("Done.")

    finally:
        print("Closing browser...")
        try:
            driver.quit()
        except Exception:
            pass


if __name__ == "__main__":
    run()
