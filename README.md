# Ebook Auto-Scanner

A Python tool to automate screenshotting ebook pages. Designed to work with persistent browser sessions requiring manual login.

## Prerequisites

- **Python 3.8+**
- **pip** (Python package manager)

## Installation

1. Open a terminal in this folder.
2. Install the required Python packages:
   ```powershell
   pip install -r requirements.txt
   ```
3. Install the Playwright browsers:
   ```powershell
   playwright install
   ```

## Usage

1. Run the scanner script:
   ```powershell
   python scanner.py
   ```
2. A browser window will open.
3. **Manually log in** to your university portal/ebook provider.
4. **Navigate** to the specific ebook and open the first page you want to capture.
5. Return to the terminal and press **ENTER**.
6. The script will ask for the "Next Page" button selector. 
   - You can try pressing ENTER to use the default guess.
   - Or, inspect the page (Right Click -> Inspect) to find the specific CSS class or ID of the arrow button (e.g., `#next-button` or `.arrow-right`).
7. Enter the number of pages to scan.
8. The script will save screenshots to the `screenshots/` folder.

## Troubleshooting

- **Next button not clicking?** 
  - The CSS selector might be wrong. Use the browser's Developer Tools (F12) to find the correct selector for the "Next" button.
- **Screenshots are blank/loading?**
  - Increase the sleep time in `scanner.py` (look for `time.sleep(2)`) to give the page more time to render.
