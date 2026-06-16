from groq import Groq
import os

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask_ai(user_question, city_data):
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a helpful air quality expert."},
                {"role": "user", "content": user_question}
            ]
        )
        return response.choices[0].message.content

    except Exception as e:
        print("GROQ ERROR:", e)
        return f"ERROR: {str(e)}"