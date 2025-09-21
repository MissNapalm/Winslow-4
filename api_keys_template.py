# Fast Winslow Assistant - GPT API Configuration
# 
# Get your API key from: https://platform.openai.com/api-keys
# Billing: https://platform.openai.com/account/billing/overview

# REQUIRED: Your OpenAI API key
OPENAI_API_KEY = "sk-your-openai-api-key-here"

# Optional: Organization ID (if you have one)
OPENAI_ORG_ID = ""

# Model preferences (can change during runtime)
DEFAULT_MODEL = "gpt-3.5-turbo"  # Fastest, cheapest
QUALITY_MODEL = "gpt-4"          # Slower, better quality

# Performance settings
MAX_TOKENS = 150        # Response length limit
TEMPERATURE = 0.3       # Creativity (0.0 = deterministic, 1.0 = creative)
TIMEOUT_SECONDS = 8     # API timeout

# Cost tracking (optional)
TRACK_COSTS = True
DAILY_BUDGET_USD = 5.00  # Alert if exceeded