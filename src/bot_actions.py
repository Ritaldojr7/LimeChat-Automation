from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


def complete_pre_chat_form(driver, name="Test User", message="Hi"):
    try:
        print("Checking for pre-chat form...")

      
        name_box = WebDriverWait(driver, 4).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "input[placeholder='Full Name']")
            )
        )

        print("Pre-chat form found → filling...")
        name_box.clear()
        name_box.send_keys(name)

        msg_box = driver.find_element(By.CSS_SELECTOR, "textarea[placeholder='Message']")
        msg_box.clear()
        msg_box.send_keys(message)

        start_btn = driver.find_element(By.XPATH, "//button[contains(text(),'Start Conversation')]")
        start_btn.click()

        print("Pre-chat form submitted.")

    except Exception:
        print("No pre-chat form. Continuing...")

def wait_for_bot_greeting(driver):
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, "//*[contains(text(),'How can I help')]")
            )
        )
        print("Bot greeting detected.")
    except:
        print("Bot greeting NOT detected — continuing...")



def ask_question_and_get_manual_reply(driver, question):
    print(f"\nTyping (waiting for YOU to press Enter): {question}")

   
    input_box = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((
            By.CSS_SELECTOR,
            "input[placeholder='Type your message'], textarea[placeholder='Type your message']"
        ))
    )

    input_box.clear()
    input_box.send_keys(question)

    print("⏳ Waiting for YOU to press ENTER...")
    print("▶ Script resumes after detecting ANY new bot message.")

    
    BOT_MESSAGE_SELECTOR = ".lc-message--received, .lc-bot-message, .bot-message"

    
    prev_msgs = driver.find_elements(By.CSS_SELECTOR, BOT_MESSAGE_SELECTOR)
    prev_count = len(prev_msgs)

    timeout = time.time() + 40   
    new_msg = None

    while time.time() < timeout:
        time.sleep(0.25)   

        bot_msgs = driver.find_elements(By.CSS_SELECTOR, BOT_MESSAGE_SELECTOR)
        if len(bot_msgs) > prev_count:
            new_msg = bot_msgs[-1] 
            break

    if not new_msg:
        print("❌ ERROR: No bot response detected.")
        return "NO RESPONSE"

    response = new_msg.text.strip()
    print(f"✔ Bot replied: {response}")

    return response
