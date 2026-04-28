def get_analysis_system_prompt():
    return """You are a content quality auditor.
    Analyze the product description and provide scores (0-100) and brief feedback for:
    1. Readability
    2. SEO Strength
    3. Tone Consistency
    
    Return ONLY a JSON object with keys: 'readability_score', 'readability_feedback', 'seo_score', 'seo_feedback', 'tone_score', 'tone_feedback'."""

def get_analysis_user_prompt(description, keywords, target_tone):
    return f"""Analyze this description:
    Content: {description}
    Target Keywords: {', '.join(keywords)}
    Target Tone: {target_tone}"""

def get_refine_system_prompt():
    return """You are a helpful copy-editor. 
    Refine the existing product description based on the user's specific request.
    Maintain the SEO focus and product details while applying the requested changes."""

def get_refine_user_prompt(original_content, request):
    return f"""Original Content: {original_content}
    User Request: {request}
    
    Provide the updated description now."""
