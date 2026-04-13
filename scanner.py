import os
import sys
import time
import shutil
import traceback

print("DEBUG: Script started...")

try:
    from playwright.sync_api import sync_playwright
    print("DEBUG: Playwright imported successfully.")
except Exception as e:
    print(f"CRITICAL ERROR: Could not import playwright: {e}")
    traceback.print_exc()
    sys.exit(1)

def run_scanner():
    print("--- Ebook Auto-Scanner (Remote Debug Mode) ---")
    
    # Create a temp user data dir for persistence (helps with auth redirections)
    user_data_dir = "user_data_tmp"
    
    try:
        # 1. Output setup
        output_dir = "screenshots"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"[+] Created output directory: {output_dir}")
        else:
            print(f"[+] Using existing output directory: {output_dir}")

        if not os.path.exists(user_data_dir):
            os.makedirs(user_data_dir)

        # CRITICAL: Initialize Playwright context
        with sync_playwright() as p:
            try:
                print("[+] Attempting to connect to existing browser on port 9222...")
                # Connect to the browser launched by launch_edge_debug.bat
                browser = p.chromium.connect_over_cdp("http://localhost:9222")
                print("[+] Connected to existing browser successfully!")
                
                # Get the default context from the connected browser
                if not browser.contexts:
                    print("[!] No contexts found in connected browser. Is a window open?")
                    return
                context = browser.contexts[0]
                
                print("\n" + "="*60)
                print("ACTION REQUIRED: MANUAL SETUP")
                print("1. Ensure the Ebook tab is OPEN in the debug browser.")
                print("2. Ensure the FIRST page you want to capture is visible.")
                print("="*60 + "\n")

                input(">>> Press ENTER here when you are ready to identify the tab... ")

                # 3b. Smart Tab Detection
                current_pages = context.pages
                print(f"\n[+] Detected {len(current_pages)} open tabs.")
                
                if not current_pages:
                     print("[!] No pages found. Please open a tab.")
                     return

                # Heuristic: the last opened tab is usually the one
                target_page = current_pages[-1]
                
                # Interactive confirmation
                while True:
                    try:
                        title = target_page.title()
                        url = target_page.url
                        print(f"\n[?] Selected Tab: '{title}'")
                        print(f"    URL: {url}")
                    except Exception as e:
                        print(f"[!] Could not read tab info: {e}")
                    
                    confirm = input("Is this the correct tab? (y/n) [default: y]: ").strip().lower()
                    if confirm == 'n':
                        print("[!] All Configured Tabs:")
                        for idx, p_obj in enumerate(current_pages):
                            try:
                                print(f"    [{idx}] {p_obj.title()}")
                            except: 
                                print(f"    [{idx}] <Error reading title>")
                        
                        try:
                            sel = int(input("Enter the index of the correct tab: "))
                            if 0 <= sel < len(current_pages):
                                target_page = current_pages[sel]
                            else:
                                print("Invalid index.")
                        except ValueError:
                            print("Invalid input.")
                    else:
                        break

                # Bring to front
                try:
                    target_page.bring_to_front()
                except:
                    pass

                # 4. Configuration Phase
                print("\n[?] Configuration:")
                selector_guess = "button[class*='next'], [aria-label='Next Page'], .next-button, #next, [data-testid='next-button']"
                
                user_selector = input(f"Enter CSS selector for 'Next Page' button (or press Enter for guess): ").strip()
                next_selector = user_selector if user_selector else selector_guess
                
                try:
                    total_pages = int(input("How many pages to scan? (default 50): "))
                except ValueError:
                    total_pages = 50

                try:
                    delay_setting = float(input("Seconds to wait per page? (default 4.0): "))
                except ValueError:
                    delay_setting = 4.0
                
                # Manual scroll target - critical for iframe/div based readers
                scroll_selector = input(f"Enter CSS selector for the SCROLLABLE area (or press Enter to scroll whole page): ").strip()

                print(f"\n[+] Starting scan on '{target_page.title()}' for {total_pages} pages...")
                print(f"[+] Looking for 'Next' button using: {next_selector}")
                print(f"[+] Wait time: {delay_setting}s per page")

                # 5. Scanning Loop
                for i in range(1, total_pages + 1):
                    filename = f"{output_dir}/page_{i:03d}.png"
                    
                    # Screenshot
                    try:
                        # 1. Hard wait for stability
                        try:
                            loading_loc = target_page.get_by_text("Loading...", exact=False)
                            if loading_loc.is_visible():
                                print("    [i] Detected 'Loading...' - waiting for it to vanish...")
                                loading_loc.wait_for(state="detached", timeout=10000)
                        except:
                            pass
                        
                        # 2. Configured wait
                        target_page.wait_for_timeout(delay_setting * 1000) 
                        
                        # 3. Scroll to trigger lazy loading
                        print("    [i] Scrolling...")
                        if scroll_selector:
                            # Scroll specific container
                            try:
                                loc = target_page.locator(scroll_selector).first
                                # Scroll down to trigger lazy loads
                                for _ in range(5):
                                    loc.evaluate("e => e.scrollTop += 500")
                                    target_page.wait_for_timeout(200)
                                # Scroll up
                                loc.evaluate("e => e.scrollTop = 0")
                                target_page.wait_for_timeout(500)
                            except Exception as e:
                                print(f"[!] SCROLL ERROR: {e}")
                        else:
                            # Scroll main window
                            for _ in range(5):
                                target_page.mouse.wheel(0, 500)
                                target_page.wait_for_timeout(200)
                            target_page.evaluate("window.scrollTo(0, 0)")
                            target_page.wait_for_timeout(500)
                        
                        # 3b. FORCE GIANT VIEWPORT (The "Big Stretch")
                        # This tricks flex-containers into showing everything without needing internal scroll
                        print("    [i] Expand viewport to capture full page...")
                        original_size = target_page.viewport_size
                        if not original_size: original_size = {"width": 1280, "height": 800}
                        
                        try:
                            # Set huge height
                            target_page.set_viewport_size({"width": original_size["width"], "height": 8000})
                            target_page.wait_for_timeout(500) # Wait for resize layout
                            
                            # Screenshot
                            target_page.screenshot(path=filename)
                            print(f"[{i}/{total_pages}] Saved {filename} (Giant Viewport)")
                            
                            # Restore size (optional, but good for next button clicking if it's fixed pos)
                            target_page.set_viewport_size(original_size)
                        except Exception as e:
                             print(f"[!] Viewport resize failed (might not be supported in this mode): {e}")
                             # Fallback
                             target_page.screenshot(path=filename, full_page=True)
                             print(f"[{i}/{total_pages}] Saved {filename} (Fallback)")

                    except Exception as e:
                        print(f"[!] Failed to save screenshot: {e}")

                    if i == total_pages:
                        print("[+] Reached page limit.")
                        break

                    # Navigation
                    try:
                        # Click logic
                        # Re-locate element each time to avoid stale handles
                        loc = target_page.locator(next_selector).first
                        if loc.count() > 0:
                            loc.click()
                        else:
                            print(f"[!] 'Next' button not found (selector: {next_selector}). Stopping.")
                            break
                    except Exception as e:
                        print(f"[!] Error navigating to next page: {e}")
                        break
                
                print("\n[+] Scan complete!")
                input("Press ENTER to disconnect...")
                
            except Exception as e:
                print(f"\n[!] An error occurred during the session: {e}")
                print("    Make sure 'launch_edge_debug.bat' is running and the browser is open.")
                traceback.print_exc()

    except Exception as e:
        print(f"\n[!] An error occurred initializing: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    try:
        run_scanner()
    except KeyboardInterrupt:
        print("\n[!] User interrupted script.")
    except Exception as e:
        print(f"\n[!] CRITICAL UNHANDLED ERROR: {e}")
        traceback.print_exc()
    finally:
        input("DEBUG: Press Enter to exit...")
