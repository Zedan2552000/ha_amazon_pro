# Amazon Pro 📦🛒

A custom component for Home Assistant that extracts your Amazon.eg cart count and recent orders using session cookies. Designed for advanced automations (Hacks).

## Features
- Extracts Cart Count.
- Extracts recent orders count and latest order status.
- Dumps raw HTML/Data (if needed) to a master sensor.

## Installation
1. Install via HACS (Custom Repository).
2. Get your `amazon_cookies.txt`.
3. Add to `configuration.yaml`:
```yaml
sensor:
  - platform: amazon_pro
    file_path: /config/amazon_cookies.txt
```
