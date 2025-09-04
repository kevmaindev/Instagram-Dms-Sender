import os
import random
import sys
from playwright.sync_api import Playwright,sync_playwright
import json
from dotenv import load_dotenv

load_dotenv()

insta_username =os.getenv('Insta_Username')
insta_password = os.getenv('Insta_Password')

storage_dir = 'StorageCookies'
os.makedirs(storage_dir,exist_ok=True)
storage = os.path.join(storage_dir,f'{insta_username}.json')

dms_file = 'messages.txt'  # a txt file with messages line by line
usernames_file = 'usernames.txt'  # a txt file with usernames line by line
sent_dms_file = 'sent_dms.json'


def abort_requests(route, request):    
    if request.resource_type == "image" or any(ext in request.url.lower() for ext in [".png", ".jpg", ".jpeg"]):
        route.abort()
        return
    if request.resource_type == "media" or any(ext in request.url.lower() for ext in [".mp4", ".webm", ".avi"]):
        route.abort()
        return
    
    route.continue_()

def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False,slow_mo=1000)
    if os.path.isfile(storage):
        print('logging in with session')
        print('\n')
        context = browser.new_context(storage_state=storage,locale="en-GB",color_scheme='dark')
                                      
        page = context.new_page()
        page.route("**/*", abort_requests)
        page.goto("https://www.instagram.com/")
        page.wait_for_timeout(5000)
        print('logged in with session')
        print('\n')
    else:
        context = browser.new_context(locale="en-GB",color_scheme='dark')
                                      
        page = context.new_page()
        page.wait_for_timeout(5000)
        page.route("**/*", abort_requests)
        page.goto("https://www.instagram.com/")
        page.wait_for_timeout(1000)
        page.locator("input[name='username']").click()
        page.keyboard.type(insta_username)
        page.wait_for_timeout(1000)
        page.locator("input[name='password']").click()
        page.keyboard.type(insta_password)
        page.wait_for_timeout(1000)
        page.get_by_role("button", name="Log in", exact=True).click()
        page.wait_for_timeout(5000)
        save_button = page.get_by_role("button", name="Save",exact=True)
        if save_button.is_visible():
            save_button.click()
        page.wait_for_timeout(5000)
        print('logged in')
        print('\n')
        page.context.storage_state(path=storage)
        print('Saved your login state details')
        print('\n')

    try:
        with open(usernames_file, 'r', encoding='utf-8') as f:
            usernames = [line.strip() for line in f.readlines() if line.strip()]
    except FileNotFoundError:
        print(f"Error: {usernames_file} not found!")
        return
    
    try:
        with open(dms_file, 'r', encoding='utf-8') as f:
            dm_messages = [line.strip() for line in f.readlines() if line.strip()]
    except FileNotFoundError:
        print(f"Error: {dms_file} not found!")
        return
    
    if not dm_messages:
        print("Error: No DM messages found!")
        return
    

    sent_dms = []
    if os.path.exists(sent_dms_file):
        try:
            with open(sent_dms_file, 'r', encoding='utf-8') as f:
                sent_dms = json.load(f)
        except json.JSONDecodeError:
            sent_dms = []
    
    remaining_users = usernames.copy()
    
    for username in usernames[:]:  # Iterate over copy to safely remove during iteration
        if username not in remaining_users:
            continue
            
        username_url = f"https://www.instagram.com/{username}"
        page.goto(username_url)
        page.wait_for_timeout(2000)
        
        try:
            span_text = page.locator('//span[@dir="auto"]').first
            if span_text.is_visible() and "isn't available" in span_text.inner_text():
                print(f"{username} page isn't available.")
                remaining_users.remove(username)
                print(f'Removed {username} from the dms list\n')
                continue
        except:
            pass
        
        page.wait_for_timeout(5000)
        try:
            follow = page.locator("header").get_by_role("button", name="Follow", exact=True)
            if follow.is_visible():
                follow.click()
                page.wait_for_timeout(8000)
                if page.locator("//div[@dir='auto']").first.inner_text() == "Following":
                    print(f'Followed {username} user \n')
                else:
                    print(f'Failed to follow {username}')
            elif page.locator("//div[@dir='auto']").first.inner_text() == "Following":
                print(f'Following {username} user already!!\n')
        except:
            print(f"Could not follow {username}")
        
        page.wait_for_timeout(10000)
        print(f'DMing {username}')
        
        try:
            message_dm = page.locator("div").get_by_role("button", name="Message", exact=True)
            if message_dm.is_visible():
                message_dm.click()
                page.wait_for_timeout(10000)
                
                not_now = page.locator("//button[text()='Not Now']")
                if not_now.is_visible():
                    not_now.click()
                elif not not_now.is_visible() and not page.locator("//div[@role='textbox']").is_visible():
                    remaining_users.remove(username)
                    print(f'Removed {username} from the dms list\n')
                    continue
            else:
                options_btn = page.get_by_role("button", name="Options", exact=True)
                if options_btn.is_visible():
                    options_btn.click()
                    page.wait_for_timeout(10000)
                    
                    message_dm2 = page.locator("//button[text()='Send message']")
                    if message_dm2.is_visible():
                        message_dm2.click()
                        page.wait_for_timeout(10000)
                        
                        not_now = page.locator("//button[text()='Not Now']")
                        if not_now.is_visible():
                            not_now.click()
        except:
            print(f"Could not access DM for {username}")
            remaining_users.remove(username)
            continue
        
        page.wait_for_timeout(5000)
        
        try:
            dm_message = random.choice(dm_messages)
            textbox = page.locator("//div[@role='textbox']")
            if textbox.is_visible():
                textbox.fill(dm_message)
                page.wait_for_timeout(5000)
                
                send_button = page.get_by_role("button", name='Send', exact=True)
                if send_button.is_visible():
                    send_button.click(delay=100)
                    sent_dm_data = {
                        "username": username,
                        "message": dm_message,
                        "timestamp": page.evaluate("() => new Date().toISOString()")
                    }
                    sent_dms.append(sent_dm_data)
                    with open(sent_dms_file, 'w', encoding='utf-8') as f:
                        json.dump(sent_dms, f, indent=2, ensure_ascii=False)
                    remaining_users.remove(username)
                    with open(usernames_file, 'w', encoding='utf-8') as f:
                        f.write('\n'.join(remaining_users))
                    
                    print(f'{username} message dm sent: "{dm_message}"\n')
                else:
                    print(f"Send button not found for {username}")
                    remaining_users.remove(username)
                    continue
            else:
                print(f"Textbox not found for {username}")
                remaining_users.remove(username)
                continue
                
        except Exception as e:
            print(f"Error sending DM to {username}: {e}")
            continue
        
        page.wait_for_timeout(random.randint(15000, 25000))
    
    page.wait_for_timeout(3000)
    
    # ---------------------
    context.close()
    browser.close()

with sync_playwright() as playwright:
    try:
      run(playwright)
    except Exception as e:
        print(f'Error occured : {e}')
    except KeyboardInterrupt :
       print("\nOperation cancelled by user")
       sys.exit(1)