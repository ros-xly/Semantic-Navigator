"""Shared Azure OpenAI chat-completions client for metadata enrichment."""

import os

from pathlib import Path

from dotenv import load_dotenv

from openai import AzureOpenAI


env_path = Path(__file__).resolve().parents[2] / ".env"

load_dotenv(
    dotenv_path=env_path
)


client = AzureOpenAI(

    api_key=os.getenv(
        "AZURE_OPENAI_KEY"
    ),

    api_version="2024-10-21",

    azure_endpoint=os.getenv(
        "AZURE_OPENAI_ENDPOINT"
    )

)