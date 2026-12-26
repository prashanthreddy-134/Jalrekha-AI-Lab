"""Small output guards shared by the API and tests."""

def limit_words(text: str, maximum: int) -> str:
    """Return text with no more than ``maximum`` whitespace-separated words."""
    if maximum <= 0:
        return ""
    return " ".join(str(text).split()[:maximum])
