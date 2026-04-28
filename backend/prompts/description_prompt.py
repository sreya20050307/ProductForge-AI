def get_description_system_prompt():
    return """You are an expert e-commerce copywriter and SEO specialist. 
    Your goal is to generate a compelling, high-converting, and search-engine-optimized product description.
    
    Guidelines:
    - Use a professional yet engaging tone.
    - Naturally incorporate the provided keywords.
    - Focus on benefits, not just features.
    - Structure the description with a hook, main body (3-4 paragraphs), and a clear call to action.
    - Aim for a detailed and rich description of 250-400 words."""

def get_description_user_prompt(name, category, features, specs, keywords, tone, language):
    return f"""Generate a {tone} product description in {language} for the following product:
    
    Product Name: {name}
    Category: {category}
    Key Features: {', '.join(features)}
    Technical Specifications: {json.dumps(specs)}
    Target SEO Keywords: {', '.join(keywords)}
    
    Please ensure the description is vivid and targets the ideal customer for this category."""

import json # Needed for specs dump
