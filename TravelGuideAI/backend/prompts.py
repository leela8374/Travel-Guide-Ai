def itinerary_prompt(destination, days, interests, budget):
    return f"""
    Create a {days}-day personalized travel itinerary for {destination}.

    User preferences:
    - Interests: {', '.join(interests)}
    - Budget: {budget}

    Include:
    - Day-wise plan (Morning, Afternoon, Evening)
    - Food recommendations
    - Must-visit attractions
    - Local travel tips

    Format the output clearly with headings.
    """
