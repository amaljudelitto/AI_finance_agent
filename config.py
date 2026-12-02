import os
from dotenv import load_dotenv


def load_openai_api_key(env_file: str = "secret.env") -> str:
    if os.path.exists(env_file):
        load_dotenv(env_file)
    elif os.path.exists(".env"):
        load_dotenv(".env")

    api_key = os.getenv("OPENAI_API_KEY", "").strip()

    # Optional fallback if running inside Google Colab
    if not api_key:
        try:
            from google.colab import userdata  # type: ignore

            colab_key = userdata.get("OPENAI_API_KEY")
            if colab_key:
                os.environ["OPENAI_API_KEY"] = colab_key.strip()
                api_key = colab_key.strip()
        except Exception:
            pass

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not found. Set it in secret.env, .env, or environment variables."
        )

    return api_key
