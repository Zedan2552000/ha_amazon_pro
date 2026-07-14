import logging
from datetime import timedelta
import voluptuous as vol

from homeassistant.components.sensor import SensorEntity
from homeassistant.const import CONF_FILE_PATH
import homeassistant.helpers.config_validation as cv
from homeassistant.util import Throttle

from .api import AmazonAPI
from .const import DOMAIN, SENSOR_PREFIX

_LOGGER = logging.getLogger(__name__)

MIN_TIME_BETWEEN_UPDATES = timedelta(minutes=15) # Don't hit Amazon too often

PLATFORM_SCHEMA = cv.PLATFORM_SCHEMA.extend({
    vol.Required(CONF_FILE_PATH): cv.string,
})

def setup_platform(hass, config, add_entities, discovery_info=None):
    cookie_path = config.get(CONF_FILE_PATH)
    api = AmazonAPI(cookie_path)
    
    data = AmazonData(api)
    data.update()

    sensors = []
    sensors.append(AmazonMasterSensor(data))
    sensors.append(AmazonCartSensor(data))
    sensors.append(AmazonOrdersSensor(data))
    
    add_entities(sensors, True)

class AmazonData:
    def __init__(self, api):
        self.api = api
        self.data = {}

    @Throttle(MIN_TIME_BETWEEN_UPDATES)
    def update(self):
        self.data = self.api.fetch_data()

class AmazonMasterSensor(SensorEntity):
    def __init__(self, amazon_data):
        self.amazon_data = amazon_data
        self._attr_name = f"{SENSOR_PREFIX} Master"
        self._attr_icon = "mdi:amazon"
        self._attr_unique_id = "amazon_pro_master_sensor"

    @property
    def state(self):
        return "Connected" if self.amazon_data.data.get('connected') else "Disconnected"

    @property
    def extra_state_attributes(self):
        return self.amazon_data.data

    def update(self):
        self.amazon_data.update()

class AmazonCartSensor(SensorEntity):
    def __init__(self, amazon_data):
        self.amazon_data = amazon_data
        self._attr_name = f"{SENSOR_PREFIX} Cart Count"
        self._attr_icon = "mdi:cart"
        self._attr_unique_id = "amazon_pro_cart_count"

    @property
    def state(self):
        return self.amazon_data.data.get('cart_count', 0)

    def update(self):
        self.amazon_data.update()

class AmazonOrdersSensor(SensorEntity):
    def __init__(self, amazon_data):
        self.amazon_data = amazon_data
        self._attr_name = f"{SENSOR_PREFIX} Recent Orders"
        self._attr_icon = "mdi:package-variant"
        self._attr_unique_id = "amazon_pro_recent_orders"

    @property
    def state(self):
        return self.amazon_data.data.get('recent_orders', 0)

    @property
    def extra_state_attributes(self):
        return {
            "latest_status": self.amazon_data.data.get('latest_order_status', 'Unknown')
        }

    def update(self):
        self.amazon_data.update()
