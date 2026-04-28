def get_bullets_system_prompt():
    return """You are an expert at writing punchy, benefit-driven product bullet points.
    Each bullet should start with a relevant emoji and a bolded benefit.
    Keep bullets concise and informative."""

def get_bullets_user_prompt(name, features):
    return f"""Create 5-7 high-impact bullet points for the product: {name}.
    Based on these features: {', '.join(features)}.
    Make them sound exciting and essential for the consumer."""
