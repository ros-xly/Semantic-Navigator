import os

from dotenv import load_dotenv

from openai import OpenAI


load_dotenv()


client = OpenAI(
    api_key=os.getenv(
        "OPENAI_API_KEY"
    )
)


def test_connection():
    """Send a fixed prompt to the separately configured OpenAI API and return its text."""

    response = client.responses.create(
        model="gpt-5",
        input="Explain SalesAmount in one sentence."
    )

    return response.output_text