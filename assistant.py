import config

def get_ai_reply(user_message, history):
    if not config.groq_client:
        return "AI connection is not configured. Please add GROQ_API_KEY to your .env file."

    try:
        messages = []
        for msg in history:
            messages.append({"role": msg.get("role"), "content": msg.get("content")})
        messages.append({"role": "user", "content": user_message})

        response = config.groq_client.chat.completions.create(
            model=config.GROQ_MODEL,
            messages=messages,
            temperature=0.7,
        )

        return response.choices[0].message.content or "No response from Groq."

    except Exception as e:
        return f"Groq error: {str(e)}"