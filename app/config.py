from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    TRACKMAN_HOST: str           # e.g. "trackman.yourorg.com"
    TRACKMAN_PORT: int = 22      # default SFTP port
    TRACKMAN_USER: str
    TRACKMAN_PASSWORD: str
    TRACKMAN_REMOTE_DIR: str = "/data"  # root directory on the server

    class Config:
        env_file = ".env"


settings = Settings()
