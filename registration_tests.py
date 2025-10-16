from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import time
import random

# Test Data for valid input
FIRST_NAME = "tinatin"
LAST_NAME = "tinatin"
# Generate a unique email address each run
unique_number = random.randint(10000, 99999)
EMAIL = f"tinatin.example{unique_number}@gmail.com"
PASSWORD = "Testing123!"

chrome_options = Options()
# chrome_options.add_argument("--headless")  # Uncomment to run headless

driver = webdriver.Chrome(options=chrome_options)

try:
    # Step 1: Open the website
    driver.get("https://invu.ge/")
    time.sleep(2)

    # Step 2: Click on the “Sign Up” button
    sign_up_button = driver.find_element(By.XPATH, "//a[@href='/register']")
    sign_up_button.click()
    time.sleep(2)

    # Step 3: Fill in all required fields with valid data
    name_field = driver.find_element(By.XPATH, "//input[@name='firstName']")
    last_name_field = driver.find_element(By.XPATH, "//input[@name='lastName']")
    email_field = driver.find_element(By.XPATH, "//input[@name='email']")
    password_field = driver.find_element(By.XPATH, "//input[@name='password']")
    confirm_password_field = driver.find_element(By.XPATH, "//input[@name='confirmPassword']")

    name_field.send_keys(FIRST_NAME)
    last_name_field.send_keys(LAST_NAME)
    email_field.send_keys(EMAIL)
    password_field.send_keys(PASSWORD)
    confirm_password_field.send_keys(PASSWORD)

    # Step 4: Click on the “Create Account” button
    create_account_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Create Account') or contains(text(), 'რეგისტრაცია')]")
    create_account_button.click()
    time.sleep(5)

    # Expected Result: Check if redirected to dashboard/homepage
    assert "dashboard" in driver.current_url or "home" in driver.current_url.lower()
    print(f"Test Passed: Registration completed successfully with email {EMAIL}.")

except Exception as e:
    print(f"Test Failed: {e}")

finally:
    driver.quit()
