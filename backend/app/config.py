import os
from urllib.parse import quote_plus


class Config:
    PUBLIC_WEB_ORIGIN: str = os.getenv("PUBLIC_WEB_ORIGIN", "http://localhost:3000")
    STOP_ADMIN_TOKEN_SHA256: str = os.getenv(
        "STOP_ADMIN_TOKEN_SHA256",
        "2555aa62f10136b61d401e01a50c77aa55aa1790d7190fb24c5062c140c42833",
    )
    FLASK_DB_HOST: str = os.getenv("FLASK_DB_HOST", "localhost")
    FLASK_DB_PORT: str = os.getenv("FLASK_DB_PORT", "3306")
    FLASK_DB_NAME: str = os.getenv("FLASK_DB_NAME", "product")
    FLASK_DB_USER: str = os.getenv("FLASK_DB_USER", "root")
    FLASK_DB_PASSWORD: str = os.getenv("FLASK_DB_PASSWORD", "")

    SQLALCHEMY_DATABASE_URI: str = (
        f"mysql+pymysql://{FLASK_DB_USER}:{quote_plus(FLASK_DB_PASSWORD)}"
        f"@{FLASK_DB_HOST}:{FLASK_DB_PORT}/{FLASK_DB_NAME}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
