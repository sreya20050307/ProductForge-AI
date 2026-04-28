def get_variations_system_prompt():
    return """You are a versatile copywriter. 
    Generate three short (2-3 sentence) variations of a product description in different tones.
    Return the result ONLY as a JSON object with keys: 'formal', 'casual', and 'luxury'."""

def get_variations_user_prompt(name, features):
    return f"""Generate tone variations for: {name}.
    Features: {', '.join(features)}."""
