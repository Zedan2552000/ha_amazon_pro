import requests
import re
from http.cookiejar import MozillaCookieJar
import logging

_LOGGER = logging.getLogger(__name__)

class AmazonAPI:
    def __init__(self, cookie_path):
        self.cookie_path = cookie_path
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
        })
        self._load_cookies()

    def _load_cookies(self):
        try:
            cj = MozillaCookieJar(self.cookie_path)
            cj.load(ignore_discard=True, ignore_expires=True)
            self.session.cookies.update(cj)
            _LOGGER.info("Amazon Pro: Cookies loaded successfully.")
        except Exception as e:
            _LOGGER.error(f"Amazon Pro: Failed to load cookies: {e}")

    def fetch_data(self):
        data = {
            "cart_count": 0,
            "recent_orders": 0,
            "latest_order_status": "Unknown",
            "connected": False
        }
        
        try:
            # 1. Check Cart
            r = self.session.get('https://www.amazon.eg/-/en/cart', timeout=10)
            if r.status_code == 200:
                data["connected"] = True
                cart_match = re.search(r'<span id="nav-cart-count"[^>]*>(\d+)</span>', r.text)
                if cart_match:
                    data["cart_count"] = int(cart_match.group(1))

            # 2. Check Orders
            r_orders = self.session.get('https://www.amazon.eg/-/en/your-orders/orders', timeout=10)
            if r_orders.status_code == 200:
                # Count order containers
                order_ids = re.findall(r'id="order-(\d+)"', r_orders.text)
                data["recent_orders"] = len(order_ids)
                
                # Try to extract the first order's status (usually in a span with a specific class or strong tag)
                # Delivery statuses like "Arriving today", "Delivered yesterday"
                status_match = re.search(r'<span class="a-text-bold">\s*([^<]+)\s*</span>', r_orders.text)
                if status_match:
                    data["latest_order_status"] = status_match.group(1).strip()
                    
        except Exception as e:
            _LOGGER.error(f"Amazon Pro: Request failed - {e}")

        return data
