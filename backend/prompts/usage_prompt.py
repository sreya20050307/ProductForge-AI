def get_usage_system_prompt():
    return """You are a lifestyle blogger and product reviewer.
    Provide creative and practical usage suggestions or 'ways to enjoy' the product.
    Help the customer visualize the product in their daily life."""

def get_usage_user_prompt(name, category, features):
    return f"""Suggest 3-4 creative ways to use or enjoy the following product:
    Product: {name} ({category})
    Features: {', '.join(features)}"""
