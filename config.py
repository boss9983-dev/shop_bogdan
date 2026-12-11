import os

class Config:
    def __init__(self):
        self.bot_token = os.getenv("BOT_TOKEN", "")
        self.admin_id = int(os.getenv("ADMIN_ID", "0"))
        self.db_path = os.getenv("DB_PATH", "bogdan_store.db")
        self.shop_name = os.getenv("SHOP_NAME", "Bogdan Store")
        self.shop_contact = os.getenv("SHOP_CONTACT", "@maksim_irkutsk1")
        self.payment_card = os.getenv("PAYMENT_CARD", "2202 2030 2020 4884")
        self.payment_name = os.getenv("PAYMENT_NAME", "Максим Максимович М")
        self.backup_channel_id = int(os.getenv("BACKUP_CHANNEL_ID", "-1006091151904"))
        self.backup_interval_min = int(os.getenv("BACKUP_INTERVAL_MIN", "10"))
        self.port = int(os.getenv("PORT", "10000"))

CONFIG = Config()