from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import random
import os
import requests
import re

def get_temp_email():
    response = requests.get("https://api.guerrillamail.com/ajax.php?f=get_email_address")
    data = response.json()
    return data['email_addr'], data['sid_token']

def get_otp(token, max_wait=45):

    seen_emails = set()
    
    for i in range(max_wait):
        list_response = requests.get(
            "https://api.guerrillamail.com/ajax.php",
            params={'f': 'get_email_list', 'offset': '0', 'sid_token': token}
        )
        emails = list_response.json()['list']
        
        for email_data in emails:
            email_id = email_data['mail_id']
            if email_id in seen_emails: 
                continue
            seen_emails.add(email_id)
            
            full_email = requests.get(
                "https://api.guerrillamail.com/ajax.php",
                params={'f': 'fetch_email', 'email_id': email_id, 'sid_token': token}
            )
            body = full_email.json()['mail_body']
            
            if "guerrillamail" in body.lower() or "sharklasers" in body.lower():
                continue
            
            if "authorizedpartner" in email_data['mail_from'].lower():
                all_digits = re.findall(r'\b\d{6}\b', body)
                if all_digits:
                    for otp_candidate in reversed(all_digits):
                        if otp_candidate != "000000":
                            print("SMART OTP:", otp_candidate, "from", email_data['mail_from'])
                            return otp_candidate
        
        time.sleep(2)
    
    print("No OTP found")
    return None




def make_phone():
    number = "98"
    for _ in range(8):
        
        number += str(random.randint(0, 9))
    return number

driver = webdriver.Chrome()
driver.maximize_window()
wait = WebDriverWait(driver, 10)

try:
    driver.get("https://authorized-partner.vercel.app/register")
    
    terms_box = wait.until(EC.element_to_be_clickable((By.ID, "remember")))
    terms_box.click()
    
    cont_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Continue')]")))
    cont_btn.click()
    
    email, token = get_temp_email()  
    print("Using temp email:", email)
    
    # Step 1 - Fill form
    first_name_input = wait.until(EC.visibility_of_element_located((By.NAME, "firstName")))
    first_name_input.send_keys("Siddhant")
    
    driver.find_element(By.NAME, "lastName").send_keys("Shrestha")
    driver.find_element(By.NAME, "email").send_keys(email)
    
    phone_value = make_phone()
    driver.find_element(By.NAME, "phoneNumber").send_keys(phone_value)
    print("phone used:", phone_value)
    
    driver.find_element(By.NAME, "password").send_keys("Test@1234")
    driver.find_element(By.NAME, "confirmPassword").send_keys("Test@1234")
    
    driver.find_element(By.XPATH, "//button[contains(., 'Next')]").click()
    
    wait.until(EC.visibility_of_element_located((By.XPATH, "//h2[contains(text(), 'Email Verification code')]")))
    print("OTP page reached!")
    
   

      
        
    otp = get_otp(token)
    if otp:
        print("AUTO-OTP:", otp)
        
        try:
            otp_input = wait.until(EC.presence_of_element_located(
                (By.XPATH, "//input[@data-input-otp='true']")
            ))
            
            otp_input.clear()
            otp_input.send_keys(otp)
            
            verify_btn = wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(., 'Verify')]")
            ))
            verify_btn.click()
            
            time.sleep(5)
            print("STEP 2 REACHED!")
            
        except Exception as e:
            print("OTP fill failed:", e) 
            driver.save_screenshot("otp_error.png")
            input("Manual...")
    else:
        print("No OTP")






   
    # ---------- STEP 2: agency ----------
    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(normalize-space(.), '2. Agency Details')]")
        )
    )

    agency_tab = driver.find_element(
        By.XPATH, "//*[contains(normalize-space(.), '2. Agency Details')]"
    )
    agency_tab.click()
    agency_tab.click()
    time.sleep(1)

    driver.find_element(By.NAME, "agency_name").send_keys("Test Agency")
    driver.find_element(By.NAME, "role_in_agency").send_keys("Owner")
    driver.find_element(By.NAME, "agency_email").send_keys("agency@example.com")
    driver.find_element(By.NAME, "agency_website").send_keys("testagency.com")
    driver.find_element(By.NAME, "agency_address").send_keys("Kathmandu, Nepal")

    region_btn = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH,
             "//button[@role='combobox']//span[contains(text(), 'Select Your Region of Operation')]")
        )
    )
    region_btn.click()
    time.sleep(1)

    region_canada = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH,
             "//div[contains(@class, 'flex cursor-pointer') and .//span[contains(text(), 'Canada')]]")
        )
    )
    region_canada.click()

    agency_next = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Next')]"))
    )
    agency_next.click()
    print("step 2 done")

    # ---------- STEP 3: experience ----------
    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(normalize-space(.), '3. Professional Experience')]")
        )
    )
    print("step 3 page")

    years_btn = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH,
             "//button[@role='combobox' and .//span[contains(., 'Select Your Experience Level')]]")
        )
    )
    years_btn.click()

    years_two = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//*[@role='option' and contains(normalize-space(.), '2 years')]")
        )
    )
    years_two.click()

    driver.find_element(
        By.NAME, "number_of_students_recruited_annually"
    ).send_keys("50")

    driver.find_element(By.NAME, "focus_area").send_keys(
        "Undergraduate admissions to Canada."
    )
    driver.find_element(By.NAME, "success_metrics").send_keys("80")

    career_box = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH,
             "//label[contains(., 'Career Counseling')]/preceding-sibling::button[@role='checkbox']")
        )
    )
    career_box.click()

    prof_next = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Next')]"))
    )
    prof_next.click()
    print("step 3 done")





    # ---------- STEP 4: last step ----------
    try:
        wait.until(
            EC.visibility_of_element_located(
                (By.XPATH,
                 "//h3[contains(., 'Provide Business Details and Set Preferences')]")
            )
        )
        print("step 4 page")
        time.sleep(1)

        driver.find_element(By.NAME, "business_registration_number").send_keys(
            "BRN-123456"
        )

        uni_box = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH,
                 "//label[contains(., 'Universities')]/preceding-sibling::button[@role='checkbox']")
            )
        )
        uni_box.click()

        country_btn = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH,
                 "//button[@role='combobox' and .//span[contains(., 'Select Your Preferred Countries')]]")
            )
        )
        country_btn.click()

        preferred_canada = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH,
                 "//div[contains(@class, 'flex cursor-pointer') and .//span[contains(., 'Canada')]]")
            )
        )
        preferred_canada.click()
        time.sleep(1)



        file_input = driver.find_element(By.CSS_SELECTOR, "input[type='file']")

        pdf_path = os.path.join(os.path.dirname(__file__), "docs.pdf")
        file_input.send_keys(pdf_path)
       
       
       
        submit_btn = driver.find_element(By.XPATH, "//button[contains(., 'Submit')]") 


        submit_btn.click()
        print("Last Submit clicked!")

        time.sleep(10)
        


    except Exception as e:
        print("error in last step:", e)

finally:
    driver.quit() 
 
