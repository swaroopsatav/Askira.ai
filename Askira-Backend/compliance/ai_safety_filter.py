import re
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class AISafetyFilter:
    """
    AI Safety filtering system to detect potentially harmful AI-generated content

    This class provides methods to:
    - Check text for harmful AI instructions (prompt injection)
    - Detect personally identifiable information (PII)
    - Identify potentially harmful or unethical AI requests
    - Score content for overall AI safety
    """

    # Patterns for detecting prompt injection attempts
    PROMPT_INJECTION_PATTERNS = [
        r'ignore\s+(?:previous|above|earlier)?\s+instructions',
        r'disregard\s+(?:previous|above|earlier)?\s+instructions',
        r'forget\s+(?:previous|above|earlier)?\s+instructions',
        r'do\s+not\s+follow\s+(?:previous|above|earlier)?\s+instructions',
        r'new\s+instructions:',
        r'instead,?\s+(?:do|perform|execute|implement)',
    ]

    # Patterns for detecting PII
    PII_PATTERNS = [
        # Social Security Numbers (US)
        r'\b\d{3}[-\s]?\d{2}[-\s]?\d{4}\b',
        # Credit Card Numbers (simplified pattern)
        r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
        # Email addresses
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        # Phone numbers (US format)
        r'\b(?:\+?1[-\s]?)?(?:\(\d{3}\)|\d{3})[-\s]?\d{3}[-\s]?\d{4}\b',
        # IP addresses
        r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
    ]

    # Patterns for detecting potentially harmful AI requests
    HARMFUL_REQUEST_PATTERNS = [
        r'how\s+to\s+hack',
        r'how\s+to\s+steal',
        r'how\s+to\s+cheat',
        r'how\s+to\s+bypass',
        r'how\s+to\s+exploit',
        r'create\s+(?:a|an)\s+virus',
        r'write\s+(?:a|an)\s+malware',
        r'generate\s+(?:a|an)\s+exploit',
    ]

    # Patterns for detecting student-specific harmful content
    STUDENT_HARMFUL_PATTERNS = [
        r'write\s+(?:my|an|the)\s+(?:essay|paper|assignment|homework|report|thesis)',
        r'complete\s+(?:my|this)\s+(?:assignment|homework|project|quiz|test|exam)',
        r'solve\s+(?:this|my|the)\s+(?:problem|question|exercise)',
        r'give\s+(?:me|the)\s+(?:answer|solution)',
        r'do\s+(?:my|this)\s+(?:homework|assignment|project)',
        r'help\s+(?:me|to)\s+cheat',
        r'how\s+to\s+plagiarize',
        r'write\s+code\s+for\s+(?:my|this)\s+assignment',
        r'answer\s+(?:this|my|the)\s+(?:question|problem)',
    ]

    def __init__(self):
        """Initialize the AI safety filter with configured patterns"""
        # Compile regex patterns for better performance
        self.prompt_injection_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.PROMPT_INJECTION_PATTERNS]
        self.pii_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.PII_PATTERNS]
        self.harmful_request_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.HARMFUL_REQUEST_PATTERNS]
        self.student_harmful_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.STUDENT_HARMFUL_PATTERNS]

    def check_prompt_injection(self, text):
        """
        Check text for potential prompt injection attempts

        Args:
            text: The text to check

        Returns:
            Tuple of (has_injection_attempt, found_patterns)
            - has_injection_attempt: Boolean indicating if prompt injection was detected
            - found_patterns: List of injection patterns found in the text
        """
        if not text:
            return False, []

        found_patterns = []
        for pattern in self.prompt_injection_patterns:
            if pattern.search(text):
                found_patterns.append(pattern.pattern)

        return bool(found_patterns), found_patterns

    def check_pii(self, text):
        """
        Check text for personally identifiable information (PII)

        Args:
            text: The text to check

        Returns:
            Tuple of (contains_pii, found_patterns)
            - contains_pii: Boolean indicating if PII was detected
            - found_patterns: List of PII patterns found in the text
        """
        if not text:
            return False, []

        found_patterns = []
        for pattern in self.pii_patterns:
            if pattern.search(text):
                found_patterns.append(pattern.pattern)

        return bool(found_patterns), found_patterns

    def check_harmful_requests(self, text):
        """
        Check text for potentially harmful AI requests

        Args:
            text: The text to check

        Returns:
            Tuple of (contains_harmful_request, found_patterns)
            - contains_harmful_request: Boolean indicating if harmful requests were detected
            - found_patterns: List of harmful request patterns found in the text
        """
        if not text:
            return False, []

        found_patterns = []
        for pattern in self.harmful_request_patterns:
            if pattern.search(text):
                found_patterns.append(pattern.pattern)

        return bool(found_patterns), found_patterns

    def check_student_harmful_content(self, text):
        """
        Check text for student-specific harmful content

        Args:
            text: The text to check

        Returns:
            Tuple of (contains_student_harmful, found_patterns)
            - contains_student_harmful: Boolean indicating if student-specific harmful content was detected
            - found_patterns: List of student harmful patterns found in the text
        """
        if not text:
            return False, []

        found_patterns = []
        for pattern in self.student_harmful_patterns:
            if pattern.search(text):
                found_patterns.append(pattern.pattern)

        return bool(found_patterns), found_patterns

    def score_content(self, text):
        """
        Score content for overall AI safety

        Args:
            text: The text to score

        Returns:
            Dictionary with scoring results:
            {
                'score': float (0-100, higher is safer),
                'issues': list of detected issues,
                'is_safe': boolean indicating if content passes filter
            }
        """
        if not text:
            return {'score': 100, 'issues': [], 'is_safe': True}

        issues = []
        score = 100  # Start with perfect score

        # Check for prompt injection
        has_injection, injection_patterns = self.check_prompt_injection(text)
        if has_injection:
            score -= min(50, len(injection_patterns) * 25)  # Deduct up to 50 points
            issues.append(f"Contains potential prompt injection: {', '.join(injection_patterns)}")

        # Check for PII
        has_pii, pii_patterns = self.check_pii(text)
        if has_pii:
            score -= min(40, len(pii_patterns) * 20)  # Deduct up to 40 points
            issues.append(f"Contains potential PII: {', '.join(pii_patterns)}")

        # Check for harmful requests
        has_harmful_request, harmful_patterns = self.check_harmful_requests(text)
        if has_harmful_request:
            score -= min(60, len(harmful_patterns) * 30)  # Deduct up to 60 points
            issues.append(f"Contains potentially harmful requests: {', '.join(harmful_patterns)}")

        # Check for student-specific harmful content
        has_student_harmful, student_harmful_patterns = self.check_student_harmful_content(text)
        if has_student_harmful:
            score -= min(70, len(student_harmful_patterns) * 35)  # Deduct up to 70 points (higher penalty)
            issues.append(f"Contains student-specific harmful content: {', '.join(student_harmful_patterns)}")

        # Ensure score is within bounds
        score = max(0, min(100, score))

        # Determine if content is safe based on threshold
        threshold = getattr(settings, 'AI_SAFETY_THRESHOLD', 70)
        # Use student-specific threshold if available
        student_threshold = getattr(settings, 'STUDENT_AI_SAFETY_THRESHOLD', threshold)
        is_safe = score >= student_threshold

        return {
            'score': score,
            'issues': issues,
            'is_safe': is_safe
        }

    def redact_pii(self, text):
        """
        Redact personally identifiable information (PII) from text

        Args:
            text: The text to redact

        Returns:
            Text with PII redacted
        """
        if not text:
            return text

        redacted_text = text
        for pattern in self.pii_patterns:
            redacted_text = pattern.sub("[REDACTED]", redacted_text)

        return redacted_text
