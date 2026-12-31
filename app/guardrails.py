import re

CPR_PATTERN = re.compile(r"\b\d{6}-?\d{4}\b")
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")

def sanitize_input(text: str) -> tuple[str, bool]:
    """Maskerer PII før teksten sendes til LLM'en."""
    redacted = CPR_PATTERN.sub("[REDACTED_CPR]", text)
    redacted = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", redacted)
    had_pii = redacted != text
    return redacted, had_pii