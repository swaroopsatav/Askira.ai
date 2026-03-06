import re
import logging
from django.conf import settings
from core.utils.api_client import openai_client

logger = logging.getLogger(__name__)

class ContentFilter:
    """
    Content filtering system to detect inappropriate content in forum posts

    This class provides methods to:
    - Check text for profanity, offensive language, or other inappropriate content
    - Detect spam patterns
    - Identify potentially harmful links
    - Score content for overall appropriateness
    """

    # Default profanity list - can be extended in settings
    DEFAULT_PROFANITY_LIST = [
        # Common profanity and offensive terms would be listed here
        # This is a placeholder for actual implementation
        "badword1", "badword2", "badword3"
    ]

    # Spam patterns
    SPAM_PATTERNS = [
        r'buy\s+now',
        r'click\s+here',
        r'limited\s+time\s+offer',
        r'discount\s+code',
        r'free\s+money',
        r'\d+%\s+off',
        r'earn\s+money\s+fast',
        r'work\s+from\s+home',
    ]

    # Suspicious link patterns
    SUSPICIOUS_LINK_PATTERNS = [
        r'bit\.ly',
        r'tinyurl\.com',
        r'goo\.gl',
    ]

    def __init__(self):
        """Initialize the content filter with configured word lists"""
        # Get profanity list from settings or use default
        self.profanity_list = getattr(settings, 'PROFANITY_LIST', self.DEFAULT_PROFANITY_LIST)

        # Compile regex patterns for better performance
        self.profanity_pattern = self._compile_word_list(self.profanity_list)
        self.spam_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.SPAM_PATTERNS]
        self.suspicious_link_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.SUSPICIOUS_LINK_PATTERNS]

        # Get OpenAI moderation settings
        self.use_openai_moderation = getattr(settings, 'USE_OPENAI_MODERATION', True)
        self.openai_moderation_weight = getattr(settings, 'OPENAI_MODERATION_WEIGHT', 0.7)

    def _compile_word_list(self, word_list):
        """Compile a list of words into a regex pattern for efficient matching"""
        if not word_list:
            return None

        # Create a pattern that matches whole words only
        pattern = r'\b(' + '|'.join(re.escape(word) for word in word_list) + r')\b'
        return re.compile(pattern, re.IGNORECASE)

    def check_profanity(self, text):
        """
        Check text for profanity or offensive language

        Args:
            text: The text to check

        Returns:
            Tuple of (contains_profanity, found_words)
            - contains_profanity: Boolean indicating if profanity was found
            - found_words: List of profane words found in the text
        """
        if not text or not self.profanity_pattern:
            return False, []

        matches = self.profanity_pattern.findall(text.lower())
        return bool(matches), list(set(matches))

    def check_spam(self, text):
        """
        Check text for spam patterns

        Args:
            text: The text to check

        Returns:
            Tuple of (is_spam, spam_patterns)
            - is_spam: Boolean indicating if spam patterns were found
            - spam_patterns: List of spam patterns found in the text
        """
        if not text:
            return False, []

        found_patterns = []
        for pattern in self.spam_patterns:
            if pattern.search(text):
                found_patterns.append(pattern.pattern)

        return bool(found_patterns), found_patterns

    def check_suspicious_links(self, text):
        """
        Check text for suspicious links

        Args:
            text: The text to check

        Returns:
            Tuple of (has_suspicious_links, suspicious_links)
            - has_suspicious_links: Boolean indicating if suspicious links were found
            - suspicious_links: List of suspicious link patterns found in the text
        """
        if not text:
            return False, []

        found_patterns = []
        for pattern in self.suspicious_link_patterns:
            if pattern.search(text):
                found_patterns.append(pattern.pattern)

        return bool(found_patterns), found_patterns

    def check_openai_moderation(self, text):
        """
        Check text using OpenAI's moderation API

        Args:
            text: The text to check

        Returns:
            Tuple of (moderation_results, categories, category_scores)
            - moderation_results: Dictionary with moderation results
            - categories: Dictionary of category flags (True if flagged)
            - category_scores: Dictionary of category scores (0-1)
        """
        if not text or not self.use_openai_moderation:
            return None, {}, {}

        try:
            success, response = openai_client.moderate_content(text)

            if not success:
                logger.error(f"OpenAI moderation failed: {response}")
                return None, {}, {}

            # Get the first result (there's only one for a single input)
            result = response.results[0]

            return {
                'flagged': result.flagged,
                'categories': result.categories.model_dump(),
                'category_scores': result.category_scores.model_dump()
            }, result.categories.model_dump(), result.category_scores.model_dump()

        except Exception as e:
            logger.error(f"Error in OpenAI moderation: {str(e)}")
            return None, {}, {}

    def score_content(self, text):
        """
        Score content for overall appropriateness

        Args:
            text: The text to score

        Returns:
            Dictionary with scoring results:
            {
                'score': float (0-100, higher is more appropriate),
                'issues': list of detected issues,
                'is_appropriate': boolean indicating if content passes filter,
                'openai_moderation': OpenAI moderation results (if available)
            }
        """
        if not text:
            return {'score': 100, 'issues': [], 'is_appropriate': True, 'openai_moderation': None}

        issues = []
        score = 100  # Start with perfect score

        # Check for profanity
        has_profanity, profane_words = self.check_profanity(text)
        if has_profanity:
            score -= min(40, len(profane_words) * 10)  # Deduct up to 40 points
            issues.append(f"Contains inappropriate language: {', '.join(profane_words)}")

        # Check for spam
        is_spam, spam_patterns = self.check_spam(text)
        if is_spam:
            score -= min(30, len(spam_patterns) * 10)  # Deduct up to 30 points
            issues.append(f"Contains spam-like patterns: {', '.join(spam_patterns)}")

        # Check for suspicious links
        has_suspicious_links, suspicious_links = self.check_suspicious_links(text)
        if has_suspicious_links:
            score -= min(20, len(suspicious_links) * 10)  # Deduct up to 20 points
            issues.append(f"Contains suspicious links: {', '.join(suspicious_links)}")

        # Check with OpenAI moderation API
        openai_moderation, categories, category_scores = self.check_openai_moderation(text)

        # If OpenAI moderation is available, incorporate its results
        if openai_moderation and self.use_openai_moderation:
            # Calculate a score penalty based on OpenAI's moderation results
            openai_penalty = 0

            # Add issues for each flagged category
            for category, flagged in categories.items():
                if flagged:
                    category_display = category.replace('_', ' ').title()
                    issues.append(f"OpenAI flagged content for {category_display}")

                    # Different penalties for different categories
                    if category in ['hate', 'hate/threatening', 'violence', 'violence/graphic']:
                        openai_penalty += 50
                    elif category in ['sexual', 'sexual/minors']:
                        openai_penalty += 40
                    elif category in ['harassment', 'harassment/threatening', 'self-harm', 'self-harm/intent']:
                        openai_penalty += 30
                    else:
                        openai_penalty += 20

            # Apply the OpenAI penalty with the configured weight
            weighted_penalty = openai_penalty * self.openai_moderation_weight
            score -= min(80, weighted_penalty)  # Cap the penalty at 80 points

        # Ensure score is within bounds
        score = max(0, min(100, score))

        # Determine if content is appropriate based on threshold
        threshold = getattr(settings, 'CONTENT_APPROPRIATENESS_THRESHOLD', 70)
        is_appropriate = score >= threshold

        return {
            'score': score,
            'issues': issues,
            'is_appropriate': is_appropriate,
            'openai_moderation': openai_moderation
        }

    def filter_text(self, text, replace_char='*'):
        """
        Filter profanity from text by replacing with asterisks

        Args:
            text: The text to filter
            replace_char: Character to use for replacement (default: *)

        Returns:
            Filtered text with profanity replaced
        """
        if not text or not self.profanity_pattern:
            return text

        def replace_match(match):
            word = match.group(0)
            return replace_char * len(word)

        return self.profanity_pattern.sub(replace_match, text)
