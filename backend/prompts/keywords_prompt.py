def get_keywords_system_prompt():
    return """You are an SEO analyst.
    Analyze the product details and suggest 10 high-traffic, relevant SEO keywords.
    Return the result ONLY as a JSON object with a key 'keywords' containing a list of strings."""

def get_keywords_user_prompt(name, category, features):
    return f"""Suggest keywords for:
    Name: {name}
    Category: {category}
    Features: {', '.join(features)}"""
