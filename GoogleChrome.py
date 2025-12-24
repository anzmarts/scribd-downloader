# Use Google Chrome - Headless Mode với thanh tiến trình

from selenium.webdriver.common.by import By
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import base64
from tqdm import tqdm
import tkinter as tk
from tkinter import filedialog
import os
from datetime import datetime


# ANSI Color Codes
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    GRAY = '\033[90m'


# Hàm in thông báo với format chuyên nghiệp
def print_header(text):
    """In header với format đẹp"""
    width = 60
    print(f"\n{Colors.CYAN}{'=' * width}{Colors.RESET}")
    print(f"{Colors.CYAN}{Colors.BOLD}{text.center(width)}{Colors.RESET}")
    print(f"{Colors.CYAN}{'=' * width}{Colors.RESET}\n")


def print_success(text):
    """In thông báo thành công"""
    print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")


def print_info(text):
    """In thông báo thông tin"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.RESET}")


def print_warning(text):
    """In thông báo cảnh báo"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.RESET}")


def print_error(text):
    """In thông báo lỗi"""
    print(f"{Colors.RED}✗ {text}{Colors.RESET}")


def print_step(step_num, total_steps, description):
    """In bước xử lý"""
    print(f"\n{Colors.MAGENTA}[{step_num}/{total_steps}]{Colors.RESET} {Colors.BOLD}{description}{Colors.RESET}")


def print_separator():
    """In đường phân cách"""
    print(f"{Colors.GRAY}{'-' * 60}{Colors.RESET}")


# Convert link
def convert_scribd_link(url):
    import re
    match = re.search(r'https://www\.scribd\.com/document/(\d+)/', url)
    if match:
        doc_id = match.group(1)
        return f'https://www.scribd.com/embeds/{doc_id}/content'
    else:
        return "Invalid Scribd URL"


# Hàm tự động chấp nhận cookie - Tối ưu tốc độ
def accept_cookies(driver, wait_time=5):
    """Tự động tìm và click nút Accept All Cookies - Phiên bản tối ưu"""
    print_info("Đang kiểm tra cookie banner...")
    
    try:
        # Thử JavaScript trước (nhanh nhất)
        cookie_clicked = driver.execute_script("""
            var buttons = document.querySelectorAll('button, a, [role="button"]');
            for (var i = 0; i < buttons.length; i++) {
                var text = buttons[i].textContent.toLowerCase();
                if (text.includes('accept all') || 
                    text.includes('accept cookies') || 
                    text.includes('i accept') ||
                    (text.includes('accept') && text.includes('all'))) {
                    if (buttons[i].offsetParent !== null) {
                        buttons[i].click();
                        return true;
                    }
                }
            }
            return false;
        """)
        
        if cookie_clicked:
            time.sleep(0.3)  # Giảm từ 1s xuống 0.3s
            print_success("Đã chấp nhận cookie thành công")
            return True
        
        # Fallback: Tìm bằng selector với timeout ngắn
        try:
            wait = WebDriverWait(driver, 1)  # Chỉ chờ 1 giây
            selectors = [
                "button[id*='accept']",
                "button[class*='accept']",
                "a[id*='accept']",
                "[data-testid*='accept']"
            ]
            
            for selector in selectors:
                try:
                    element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    driver.execute_script("arguments[0].click();", element)
                    time.sleep(0.3)
                    print_success("Đã chấp nhận cookie thành công")
                    return True
                except:
                    continue
        except:
            pass
        
        print_warning("Không tìm thấy cookie banner hoặc đã được chấp nhận trước đó")
        return False
            
    except Exception as e:
        print_warning(f"Không thể xử lý cookie banner: {str(e)}")
        return False


# Hàm chọn vị trí lưu file PDF
def choose_save_location():
    root = tk.Tk()
    root.withdraw()  # Ẩn cửa sổ chính
    
    file_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        title="Chọn vị trí lưu file PDF"
    )
    
    root.destroy()
    return file_path


# Hiển thị banner
print_header("SCRIBD DOWNLOADER - PDF EXPORTER")
print_info(f"Thời gian bắt đầu: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print_separator()

# Input Scribd link
print(f"\n{Colors.BOLD}Nhập liên kết Scribd:{Colors.RESET}")
input_url = input(f"{Colors.CYAN}→ {Colors.RESET}").strip()

if not input_url:
    print_error("Liên kết không được để trống!")
    exit(1)

converted_url = convert_scribd_link(input_url)
if converted_url == "Invalid Scribd URL":
    print_error("URL không hợp lệ! Vui lòng kiểm tra lại.")
    exit(1)

print_success(f"Đã chuyển đổi URL thành công")
print_info(f"Embed URL: {Colors.GRAY}{converted_url}{Colors.RESET}")
print_separator()

# Set up Chrome options - Chạy ngầm (headless) - Tối ưu tốc độ
print_step(1, 5, "Khởi tạo Chrome WebDriver")
print_info("Đang cấu hình Chrome (Headless Mode - Tối ưu tốc độ)...")

options = Options()
options.add_argument('--headless')
options.add_argument('--disable-gpu')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--window-size=1920,1080')
options.add_argument('--disable-blink-features=AutomationControlled')

# Tối ưu tốc độ tải trang
options.add_argument('--disable-plugins')
options.add_argument('--disable-extensions')
options.add_argument('--disable-background-networking')
options.add_argument('--disable-background-timer-throttling')
options.add_argument('--disable-renderer-backgrounding')
options.add_argument('--disable-backgrounding-occluded-windows')
options.add_argument('--disable-ipc-flooding-protection')

# Prefs để tối ưu
prefs = {
    'profile.managed_default_content_settings.images': 2,  # Tắt hình ảnh để tải nhanh hơn
    'profile.default_content_setting_values.notifications': 2,
    'profile.default_content_settings.popups': 0,
}
options.add_experimental_option('prefs', prefs)

# Initialize the WebDriver với headless mode
print_info("Đang khởi động Chrome WebDriver...")
driver = webdriver.Chrome(options=options)
print_success("Chrome WebDriver đã sẵn sàng")

try:
    # Open the webpage
    print_step(2, 5, "Tải và xử lý nội dung trang web")
    print_info("Đang kết nối đến Scribd...")
    driver.get(converted_url)
    
    # Wait for the page to load - Tối ưu với WebDriverWait
    print_info("Đang chờ trang web tải hoàn tất...")
    try:
        WebDriverWait(driver, 5).until(
            lambda d: d.execute_script('return document.readyState') == 'complete'
        )
    except:
        time.sleep(1)  # Fallback
    print_success("Đã tải trang web thành công")
    
    # Accept cookies
    accept_cookies(driver)
    
    """ STEP 01: SCROLL - Tối ưu tốc độ """
    print_info("Đang quét và cuộn trang để tải toàn bộ nội dung...")
    page_elements = driver.find_elements("css selector", "[class*='page']")
    
    # Thanh tiến trình cho việc cuộn trang
    if page_elements:
        total_pages = len(page_elements)
        print_info(f"Tìm thấy {total_pages} trang, đang cuộn nhanh...")
        
        # Scroll nhanh bằng JavaScript - scroll tất cả cùng lúc
        driver.execute_script("""
            // Scroll nhanh tất cả pages
            var pages = document.querySelectorAll('[class*="page"]');
            pages.forEach(function(page) {
                page.scrollIntoView({behavior: 'auto', block: 'start'});
            });
            window.scrollTo(0, document.body.scrollHeight);
        """)
        time.sleep(1)
        
        # Scroll lại một lần nữa
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(0.5)
        
        # Nếu nhiều pages, chỉ scroll các pages quan trọng
        if total_pages > 10:
            important_indices = [0, total_pages // 4, total_pages // 2, 
                                total_pages * 3 // 4, total_pages - 1]
            with tqdm(total=len(important_indices), desc=f"{Colors.CYAN}Cuộn trang quan trọng{Colors.RESET}", 
                      unit="trang", bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]') as pbar:
                for idx in important_indices:
                    if idx < len(page_elements):
                        driver.execute_script("arguments[0].scrollIntoView({behavior: 'auto'});", 
                                             page_elements[idx])
                        time.sleep(0.1)  # Giảm từ 0.5s xuống 0.1s
                        pbar.update(1)
        else:
            # Nếu ít pages thì scroll tất cả nhưng nhanh hơn
            with tqdm(total=len(page_elements), desc=f"{Colors.CYAN}Cuộn trang{Colors.RESET}", 
                      unit="trang", bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]') as pbar:
                for page in page_elements:
                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'auto'});", page)
                    time.sleep(0.05)  # Giảm từ 0.5s xuống 0.05s
                    pbar.update(1)
        
        # Scroll đến cuối một lần nữa
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(0.5)
        print_success(f"Đã cuộn qua {total_pages} trang")
    else:
        print_warning("Không tìm thấy các trang riêng lẻ, đang cuộn toàn bộ trang...")
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)  # Giảm từ 2s xuống 1s
        print_success("Đã cuộn đến cuối trang")
    
    time.sleep(0.5)  # Giảm từ 2s xuống 0.5s
    
    """ STEP 02: DELETE DIVS - CLASS - Tối ưu tốc độ """
    print_step(3, 5, "Làm sạch giao diện")
    print_info("Đang xóa các phần tử UI không cần thiết...")
    
    # Xóa tất cả trong một lần JavaScript (nhanh hơn nhiều)
    driver.execute_script("""
        // Xóa toolbars
        var toolbarTop = document.querySelector('.toolbar_top');
        if (toolbarTop) toolbarTop.parentNode.removeChild(toolbarTop);
        var toolbarBottom = document.querySelector('.toolbar_bottom');
        if (toolbarBottom) toolbarBottom.parentNode.removeChild(toolbarBottom);
        
        // Xóa containers
        var containers = document.querySelectorAll('.document_scroller');
        containers.forEach(function(container) {
            container.setAttribute('class', '');
        });
        
        // Xóa các overlay và popup khác
        var overlays = document.querySelectorAll('[class*="overlay"], [class*="modal"], [class*="popup"]');
        overlays.forEach(function(overlay) {
            if (overlay.style) overlay.style.display = 'none';
        });
    """)
    
    print_success("Đã làm sạch giao diện thành công")
    
    """ STEP 03: TẠO PDF """
    print_step(4, 5, "Tạo file PDF")
    print_info("Đang render nội dung thành PDF...")
    
    # Sử dụng Chrome DevTools Protocol để in ra PDF
    print_options = {
        'landscape': False,
        'displayHeaderFooter': False,
        'printBackground': True,
        'preferCSSPageSize': True,
    }
    
    # Tạo PDF bằng CDP
    result = driver.execute_cdp_cmd('Page.printToPDF', print_options)
    pdf_data = base64.b64decode(result['data'])
    pdf_size = len(pdf_data) / 1024  # Size in KB
    
    print_success(f"Đã tạo PDF thành công ({pdf_size:.2f} KB)")
    
    """ STEP 04: LƯU FILE PDF """
    print_step(5, 5, "Lưu file PDF")
    print_separator()
    print_info("Đang mở hộp thoại chọn vị trí lưu file...")
    save_path = choose_save_location()
    
    if save_path:
        print_info(f"Đang lưu file PDF...")
        with open(save_path, 'wb') as f:
            f.write(pdf_data)
        
        file_name = os.path.basename(save_path)
        print_separator()
        print_success(f"Đã lưu file PDF thành công!")
        print_info(f"Tên file: {Colors.BOLD}{file_name}{Colors.RESET}")
        print_info(f"Đường dẫn: {Colors.GRAY}{save_path}{Colors.RESET}")
        print_info(f"Kích thước: {Colors.BOLD}{pdf_size:.2f} KB{Colors.RESET}")
    else:
        print_warning("Người dùng đã hủy việc lưu file")
    
except Exception as e:
    print_separator()
    print_error(f"Đã xảy ra lỗi: {str(e)}")
    import traceback
    print(f"{Colors.GRAY}{traceback.format_exc()}{Colors.RESET}")
    
finally:
    # Đóng trình duyệt
    print_separator()
    print_info("Đang đóng Chrome WebDriver...")
    driver.quit()
    print_success("Đã đóng Chrome WebDriver")
    
    # Footer
    print_separator()
    print_info(f"Thời gian kết thúc: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print_header("HOÀN TẤT")  