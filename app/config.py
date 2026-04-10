from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()


class Settings(BaseModel):
    app_name: str = os.getenv("APP_NAME", "Trading Simulator")
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./trading_simulator.db")
    alpha_vantage_api_key: str = os.getenv("ALPHA_VANTAGE_API_KEY", "")
    use_mock_data: bool = os.getenv("USE_MOCK_DATA", "true").lower() == "true"


settings = Settings()
