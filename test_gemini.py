
from app.ai.gemini_client import generate_response

try:
    result = generate_response(
        "Explain SEO in three simple sentences."
    )
    print("GEMINI WORKING!")
    print(result)

except Exception as e:
    print("GEMINI FAILED:")
    print(e)
