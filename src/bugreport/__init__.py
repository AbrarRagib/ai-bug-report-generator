"""AI-powered bug report generator."""
from .generator import BugReportGenerator
from .llm import LLMClient
from .models import BugReport, Severity

__version__ = "1.0.0"
__all__ = ["BugReportGenerator", "LLMClient", "BugReport", "Severity"]
