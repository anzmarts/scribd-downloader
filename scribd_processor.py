"""
Scribd Processor Module
Xử lý logic tải và chuyển đổi Scribd documents thành PDF
"""

from selenium.webdriver.common.by import By
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import base64
import re
import os
from datetime import datetime
import threading


class ScribdProcessor:
    """Class xử lý Scribd documents"""
    
    def __init__(self):
        self.status = {
            'is_processing': False,
            'current_step': None,
            'progress': 0,
            'total_steps': 5
        }
        self.lock = threading.Lock()
    
    def get_status(self):
        """Lấy trạng thái hiện tại"""
        with self.lock:
            return self.status.copy()
    
    def update_status(self, step=None, progress=None, message=None):
        """Cập nhật trạng thái"""
        with self.lock:
            if step is not None:
                self.status['current_step'] = step
            if progress is not None:
                self.status['progress'] = progress
            if message is not None:
                self.status['message'] = message
    
    def convert_scribd_link(self, url):
        """Chuyển đổi Scribd URL thành embed URL"""
        match = re.search(r'https://www\.scribd\.com/document/(\d+)/', url)
        if match:
            doc_id = match.group(1)
            return f'https://www.scribd.com/embeds/{doc_id}/content'
        else:
            return None
    
    def accept_cookies(self, driver):
        """Tự động chấp nhận cookie - Tối ưu tốc độ"""
        try:
            # Thử JavaScript trước (nhanh hơn)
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
                return True
            
            # Fallback: Tìm bằng selector (nhanh hơn với timeout ngắn)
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
                        return True
                    except:
                        continue
            except:
                pass
            
            return False
        except Exception:
            return False
    
    def setup_chrome_driver(self):
        """Thiết lập Chrome WebDriver - Hỗ trợ cả local và server (Render, Heroku, etc.)"""
        options = Options()
        
        # Options cơ bản
        options.add_argument('--headless')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')  # Quan trọng cho server
        options.add_argument('--disable-dev-shm-usage')  # Quan trọng cho server
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--disable-blink-features=AutomationControlled')
        
        # Options cho server/cloud (Render, Heroku, Railway, etc.)
        options.add_argument('--disable-software-rasterizer')
        options.add_argument('--disable-setuid-sandbox')
        options.add_argument('--disable-web-security')
        options.add_argument('--disable-features=IsolateOrigins,site-per-process')
        options.add_argument('--disable-site-isolation-trials')
        options.add_argument('--single-process')  # Quan trọng cho server có ít RAM
        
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
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Tìm Chrome binary trên server
        # Render thường có Chrome ở các đường dẫn này
        chrome_binary_paths = [
            '/usr/bin/google-chrome',
            '/usr/bin/google-chrome-stable',
            '/usr/bin/chromium',
            '/usr/bin/chromium-browser',
            '/usr/bin/chromium-chromedriver',
            '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',  # Mac
            'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',  # Windows
            'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',  # Windows 32-bit
        ]
        
        # Kiểm tra environment variable trước
        chrome_binary = os.environ.get('GOOGLE_CHROME_BIN') or os.environ.get('CHROME_BIN')
        
        # Nếu không có trong env, tìm trong các đường dẫn phổ biến
        if not chrome_binary:
            for path in chrome_binary_paths:
                if os.path.exists(path):
                    chrome_binary = path
                    break
        
        # Set binary location nếu tìm thấy
        if chrome_binary:
            options.binary_location = chrome_binary
        
        # Tìm ChromeDriver
        chromedriver_paths = [
            '/usr/bin/chromedriver',
            '/usr/local/bin/chromedriver',
            '/usr/lib/chromium-browser/chromedriver',
            os.environ.get('CHROMEDRIVER_PATH'),
        ]
        
        chromedriver_path = None
        for path in chromedriver_paths:
            if path and os.path.exists(path):
                chromedriver_path = path
                break
        
        # Khởi tạo driver
        try:
            if chromedriver_path:
                # Sử dụng ChromeDriver tìm thấy
                service = Service(chromedriver_path)
                driver = webdriver.Chrome(service=service, options=options)
            else:
                # Thử dùng ChromeDriver trong PATH hoặc tự động tải
                try:
                    # Thử với service rỗng (dùng ChromeDriver trong PATH)
                    service = Service()
                    driver = webdriver.Chrome(service=service, options=options)
                except Exception:
                    # Fallback: không dùng service (Selenium sẽ tự tìm)
                    driver = webdriver.Chrome(options=options)
            
            return driver
            
        except Exception as e:
            error_msg = f"Không thể khởi động Chrome: {str(e)}"
            if chrome_binary:
                error_msg += f"\nChrome binary: {chrome_binary}"
            if chromedriver_path:
                error_msg += f"\nChromeDriver: {chromedriver_path}"
            error_msg += "\n\nĐảm bảo Chrome và ChromeDriver đã được cài đặt trên server."
            raise Exception(error_msg)
    
    def process_scribd_url(self, url):
        """Xử lý URL Scribd và trả về PDF"""
        try:
            with self.lock:
                self.status['is_processing'] = True
                self.status['progress'] = 0
            
            # Step 1: Convert URL
            self.update_status(step=1, progress=10, message="Đang chuyển đổi URL...")
            converted_url = self.convert_scribd_link(url)
            if not converted_url:
                return {'success': False, 'error': 'URL không hợp lệ'}
            
            # Step 2: Setup Chrome
            self.update_status(step=2, progress=20, message="Đang khởi động Chrome...")
            driver = self.setup_chrome_driver()
            
            try:
                # Step 3: Load page
                self.update_status(step=3, progress=30, message="Đang tải trang web...")
                driver.get(converted_url)
                
                # Chờ trang tải với timeout ngắn hơn
                try:
                    WebDriverWait(driver, 5).until(
                        lambda d: d.execute_script('return document.readyState') == 'complete'
                    )
                except:
                    time.sleep(1)  # Fallback nếu WebDriverWait timeout
                
                # Accept cookies
                self.accept_cookies(driver)
                
                # Step 4: Scroll pages - Tối ưu tốc độ
                self.update_status(step=4, progress=40, message="Đang cuộn trang để tải nội dung...")
                
                # Tìm tất cả pages một lần
                page_elements = driver.find_elements("css selector", "[class*='page']")
                
                if page_elements:
                    total_pages = len(page_elements)
                    # Scroll nhanh bằng JavaScript - scroll tất cả pages cùng lúc
                    driver.execute_script("""
                        // Scroll nhanh tất cả pages
                        var pages = document.querySelectorAll('[class*="page"]');
                        var scrollPromises = [];
                        
                        pages.forEach(function(page, index) {
                            // Scroll đến từng page nhưng không chờ
                            page.scrollIntoView({behavior: 'auto', block: 'start'});
                        });
                        
                        // Scroll đến cuối để đảm bảo tất cả được tải
                        window.scrollTo(0, document.body.scrollHeight);
                    """)
                    
                    # Chờ ngắn để pages load
                    time.sleep(1)
                    
                    # Scroll lại một lần nữa để đảm bảo
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(0.5)
                    
                    # Scroll về đầu và scroll lại từ từ (nếu cần)
                    driver.execute_script("window.scrollTo(0, 0);")
                    time.sleep(0.3)
                    
                    # Scroll nhanh qua các pages quan trọng (đầu, giữa, cuối)
                    if total_pages > 10:
                        # Chỉ scroll các pages quan trọng
                        important_indices = [0, total_pages // 4, total_pages // 2, 
                                            total_pages * 3 // 4, total_pages - 1]
                        for idx in important_indices:
                            if idx < len(page_elements):
                                driver.execute_script("arguments[0].scrollIntoView({behavior: 'auto'});", 
                                                     page_elements[idx])
                                time.sleep(0.1)
                    else:
                        # Nếu ít pages thì scroll tất cả
                        for page in page_elements:
                            driver.execute_script("arguments[0].scrollIntoView({behavior: 'auto'});", page)
                            time.sleep(0.05)  # Giảm từ 0.3s xuống 0.05s
                    
                    # Scroll đến cuối một lần nữa
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(0.5)
                else:
                    # Không tìm thấy pages riêng lẻ, scroll toàn bộ
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(1)
                
                # Chờ ngắn để đảm bảo content đã load
                time.sleep(0.5)
                
                # Step 5: Clean UI - Tối ưu tốc độ
                self.update_status(step=5, progress=60, message="Đang làm sạch giao diện...")
                
                # Xóa tất cả trong một lần JavaScript (nhanh hơn)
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
                
                # Step 6: Generate PDF
                self.update_status(step=6, progress=80, message="Đang tạo PDF...")
                print_options = {
                    'landscape': False,
                    'displayHeaderFooter': False,
                    'printBackground': True,
                    'preferCSSPageSize': True,
                }
                
                result = driver.execute_cdp_cmd('Page.printToPDF', print_options)
                pdf_data = base64.b64decode(result['data'])
                pdf_size = len(pdf_data) / 1024  # KB
                
                # Generate filename
                doc_id = re.search(r'/(\d+)/', converted_url)
                filename = f'scribd_document_{doc_id.group(1) if doc_id else datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
                
                self.update_status(step=7, progress=100, message="Hoàn thành!")
                
                return {
                    'success': True,
                    'pdf_data': base64.b64encode(pdf_data).decode('utf-8'),
                    'filename': filename,
                    'size': round(pdf_size, 2)
                }
                
            finally:
                driver.quit()
                with self.lock:
                    self.status['is_processing'] = False
                    self.status['progress'] = 0
                    self.status['current_step'] = None
                    
        except Exception as e:
            with self.lock:
                self.status['is_processing'] = False
            return {'success': False, 'error': str(e)}

