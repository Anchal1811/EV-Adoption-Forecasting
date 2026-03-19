from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_report(year: int, value: float):
    prompt = f"""
    Generate a clean EV adoption forecast summary:
    Year: {year}
    Projected EV Count: {value}
    """

    # Using the 2026 Responses API
    response = client.responses.create(
        model="gpt-4o-mini",
        # Use 'input' instead of 'messages' for the Responses API
        input=[
            {"role": "user", "content": prompt}
        ]
    )

    # Simplified extraction in 2026 SDK
    return response.output_text