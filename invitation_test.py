from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException
import time

EMAIL = "chachiashvilit@gmail.com"
PASSWORD = "Testing123!"

chrome_options = Options()
chrome_options.add_argument("start-maximized")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)
chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

driver = webdriver.Chrome(options=chrome_options)
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
wait = WebDriverWait(driver, 20)

def safe_click(el, retries=3):
    for i in range(retries):
        try:
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            time.sleep(0.5)
            try:
                driver.execute_script("arguments[0].click();", el)
                return True
            except:
                el.click()
                return True
        except Exception as e:
            print(f"⚠️ Click attempt {i+1} failed: {e}")
            time.sleep(1)
    raise Exception("Could not click element after retries")

def smart_input(element, value, retries=3):
    """React/Vue ველებისთვის სპეციალური input ფუნქცია"""
    for attempt in range(retries):
        try:
            print(f"  📝 Attempt {attempt+1}: Filling '{value}'...")
            
            element.click()
            time.sleep(0.3)
            element.clear()
            time.sleep(0.3)
            element.send_keys(Keys.CONTROL + "a")
            time.sleep(0.2)
            element.send_keys(Keys.DELETE)
            time.sleep(0.3)
            
            for char in value:
                element.send_keys(char)
                time.sleep(0.05)
            
            element.send_keys(Keys.TAB)
            time.sleep(0.5)
            
            entered_value = element.get_attribute('value')
            if entered_value == value:
                print(f"  ✅ Successfully entered: '{value}'")
                return True
            else:
                print(f"  ⚠️ Value mismatch. Expected: '{value}', Got: '{entered_value}'")
                
                driver.execute_script(f"""
                    arguments[0].value = '{value}';
                    arguments[0].dispatchEvent(new Event('input', {{ bubbles: true }}));
                    arguments[0].dispatchEvent(new Event('change', {{ bubbles: true }}));
                    arguments[0].dispatchEvent(new Event('blur', {{ bubbles: true }}));
                """, element)
                time.sleep(0.5)
                
                entered_value = element.get_attribute('value')
                if entered_value == value:
                    print(f"  ✅ JS method worked: '{value}'")
                    return True
                    
        except Exception as e:
            print(f"  ❌ Attempt {attempt+1} failed: {e}")
            time.sleep(1)
    
    raise Exception(f"Could not enter value '{value}' after {retries} attempts")

def wait_and_find(xpath, timeout=20, clickable=False, optional=False):
    """ელემენტის მოძებნა - optional=True თუ არ არის სავალდებულო"""
    try:
        if clickable:
            return WebDriverWait(driver, timeout).until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
        else:
            return WebDriverWait(driver, timeout).until(
                EC.presence_of_element_located((By.XPATH, xpath))
            )
    except TimeoutException:
        if optional:
            print(f"⚠️ Optional element not found (skipping): {xpath}")
            return None
        else:
            print(f"❌ Required element not found: {xpath}")
            print(f"Current URL: {driver.current_url}")
            driver.save_screenshot(f"error_{int(time.time())}.png")
            raise

def find_all_inputs():
    """პოულობს და აჩვენებს ყველა input/textarea ველს გვერდზე"""
    print("\n🔍 All input fields on page:")
    inputs = driver.find_elements(By.XPATH, "//input | //textarea")
    for i, inp in enumerate(inputs):
        inp_type = inp.get_attribute('type')
        inp_name = inp.get_attribute('name')
        inp_id = inp.get_attribute('id')
        inp_placeholder = inp.get_attribute('placeholder')
        inp_class = inp.get_attribute('class')
        print(f"  [{i}] Tag: {inp.tag_name}, Type: {inp_type}, Name: {inp_name}, ID: {inp_id}")
        print(f"      Placeholder: {inp_placeholder}")
        print(f"      Class: {inp_class[:50]}..." if inp_class and len(inp_class) > 50 else f"      Class: {inp_class}")
    print()

def find_and_click_create_button():
    """სხვადასხვა გზით ცდილობს "მოსაწვევის შექმნა" ღილაკის დაჭერას"""
    
    print("🔍 Searching for 'მოსაწვევის შექმნა' button...")
    time.sleep(2)
    
    xpaths = [
        "//button[contains(.,'მოსაწვევის შექმნა')]",
        "//button[contains(.,'შექმნა')]",
        "//button[@type='submit']",
        "//button[contains(@class,'bg-gradient')]",
        "//button[contains(@class,'submit')]",
        "//*[contains(text(),'მოსაწვევის შექმნა')]",
        "//form//button[last()]",
        "//button[contains(@class,'bg-indigo') or contains(@class,'bg-blue')]",
    ]
    
    for xpath in xpaths:
        try:
            buttons = driver.find_elements(By.XPATH, xpath)
            print(f"  Found {len(buttons)} button(s) with xpath: {xpath}")
            
            for btn in buttons:
                try:
                    is_displayed = btn.is_displayed()
                    is_enabled = btn.is_enabled()
                    disabled_attr = btn.get_attribute('disabled')
                    btn_text = btn.text
                    
                    print(f"  Button: '{btn_text}', Displayed: {is_displayed}, Enabled: {is_enabled}, Disabled: {disabled_attr}")
                    
                    if is_displayed and is_enabled and not disabled_attr:
                        print(f"  ✅ Found valid button, attempting click...")
                        
                        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
                        time.sleep(1)
                        
                        try:
                            btn.click()
                            print("  ✅ Regular click succeeded")
                            return True
                        except ElementClickInterceptedException:
                            print("  ⚠️ Regular click intercepted, trying JS click...")
                            driver.execute_script("arguments[0].click();", btn)
                            print("  ✅ JS click succeeded")
                            return True
                        except Exception as e:
                            print(f"  ⚠️ Click failed: {e}, trying force click...")
                            driver.execute_script("""
                                arguments[0].disabled = false;
                                arguments[0].click();
                            """, btn)
                            print("  ✅ Force JS click succeeded")
                            return True
                            
                except Exception as e:
                    print(f"  ⚠️ Button check failed: {e}")
                    continue
                    
        except Exception as e:
            print(f"  ⚠️ XPath search failed: {e}")
            continue
    
    print("  ❌ Could not find or click any valid button")
    return False

try:
    print("🟢 Opening site...")
    driver.get("https://invu.ge/")
    time.sleep(2)
    
    print("🟢 Logging in...")
    login_btn = wait_and_find("//a[@href='/login' or contains(.,'შესვლა')]", clickable=True)
    safe_click(login_btn)
    time.sleep(2)
    
    email_input = wait_and_find("//input[@type='email']")
    smart_input(email_input, EMAIL)
    
    pwd_input = wait_and_find("//input[@type='password']")
    smart_input(pwd_input, PASSWORD)
    
    submit_btn = wait_and_find("//button[@type='submit' or contains(@class,'bg-indigo-600') or contains(.,'შესვლა')]", clickable=True)
    safe_click(submit_btn)
    
    print("🟢 Waiting for login redirect...")
    time.sleep(4)
    print(f"Current URL after login: {driver.current_url}")
    
    print("🟢 Clicking 'დაიწყეთ შექმნა'...")
    start_btn = wait_and_find("//a[contains(.,'დაიწყეთ შექმნა') or @href='/templates']", clickable=True)
    safe_click(start_btn)
    time.sleep(3)
    
    print("🟢 Selecting 'Simple Wedding' template...")
    template_btn = wait_and_find("//div[contains(text(),'Simple Wedding')] | //button[contains(.,'Simple Wedding')] | //*[contains(@class,'template')][contains(.,'Simple Wedding')]", clickable=True)
    safe_click(template_btn)
    
    print("🟢 Waiting for editor to load...")
    time.sleep(5)
    print(f"Current URL: {driver.current_url}")
    
    # Check for iframes
    iframes = driver.find_elements(By.TAG_NAME, "iframe")
    if iframes:
        print(f"⚠️ Found {len(iframes)} iframe(s), switching to first...")
        driver.switch_to.frame(iframes[0])
    
    # Debug: show all inputs
    find_all_inputs()
    
    # Fill fields - try to find them dynamically
    print("🟢 Filling form fields...")
    
    # Get all text inputs
    text_inputs = driver.find_elements(By.XPATH, "//input[@type='text' or not(@type)]")
    date_inputs = driver.find_elements(By.XPATH, "//input[@type='date']")
    textareas = driver.find_elements(By.XPATH, "//textarea")
    
    print(f"Found: {len(text_inputs)} text inputs, {len(date_inputs)} date inputs, {len(textareas)} textareas")
    
    # Title (first text input)
    if len(text_inputs) >= 1:
        print("🟢 Filling title...")
        smart_input(text_inputs[0], "Eva & Noa Wedding")
    
    # Date
    if len(date_inputs) >= 1:
        print("🟢 Filling date...")
        smart_input(date_inputs[0], "2025-07-20")
    
    # Location (second text input)
    if len(text_inputs) >= 2:
        print("🟢 Filling location...")
        smart_input(text_inputs[1], "Saguramo")
    
    # Message (textarea if exists)
    if len(textareas) >= 1:
        print("🟢 Filling message...")
        smart_input(textareas[0], "You are cordially invited to our wedding celebration!")
    else:
        print("⚠️ No textarea found - skipping message field")
    
    # Wait for validation
    print("🟢 Waiting for form validation...")
    time.sleep(3)
    
    # Try to click create button
    print("🟢 Attempting to click 'მოსაწვევის შექმნა'...")
    success = find_and_click_create_button()
    
    if success:
        print("✅ Button clicked successfully!")
        time.sleep(5)
        print(f"✅ Final URL: {driver.current_url}")
    else:
        print("❌ Could not click button. Taking screenshot...")
        driver.save_screenshot(f"button_not_clicked_{int(time.time())}.png")
        
        print("\n🔍 All buttons on page:")
        all_buttons = driver.find_elements(By.TAG_NAME, "button")
        for i, btn in enumerate(all_buttons):
            print(f"  Button {i}: text='{btn.text}', class='{btn.get_attribute('class')}', disabled={btn.get_attribute('disabled')}")
    
except Exception as e:
    print(f"❌ Error occurred: {e}")
    print(f"Current URL: {driver.current_url}")
    driver.save_screenshot(f"error_final_{int(time.time())}.png")
    
    with open(f"page_source_{int(time.time())}.html", "w", encoding="utf-8") as f:
        f.write(driver.page_source)
    print("💾 Page source saved for debugging")
    
finally:
    print("🟢 Keeping browser open for 15 seconds for observation...")
    time.sleep(15)
    driver.quit()