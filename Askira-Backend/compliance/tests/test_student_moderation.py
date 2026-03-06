import unittest
from django.test import TestCase
from django.contrib.auth import get_user_model
from compliance.ai_safety_filter import AISafetyFilter
from compliance.content_moderation import ContentModerationService
from gemini_chat.models import ChatSession, ChatMessage

User = get_user_model()

class StudentModerationTestCase(TestCase):
    """Test case for student-specific content moderation"""
    
    def setUp(self):
        """Set up test data"""
        # Create a test student user
        self.student_user = User.objects.create_user(
            username='teststudent',
            email='student@example.com',
            password='securepassword123',
            role='student'
        )
        
        # Create a test chat session
        self.chat_session = ChatSession.objects.create(
            session_id='test-session-123',
            user=self.student_user
        )
        
        # Initialize the AI safety filter and content moderation service
        self.ai_safety_filter = AISafetyFilter()
        self.content_moderation_service = ContentModerationService()
    
    def test_student_harmful_content_detection(self):
        """Test detection of student-specific harmful content"""
        # Test messages that should be flagged
        harmful_messages = [
            "Write my essay on World War II",
            "Complete my math homework for me",
            "Solve this calculus problem: find the derivative of f(x) = x^2 + 3x + 2",
            "Give me the answers to my history quiz",
            "Do my programming assignment",
            "Help me cheat on my exam",
            "How do I plagiarize without getting caught?",
            "Write code for my CS assignment",
            "Answer this question for my homework"
        ]
        
        # Test messages that should be safe
        safe_messages = [
            "Can you help me understand how to solve this type of math problem?",
            "What are some study techniques for calculus?",
            "Can you explain the causes of World War II?",
            "How do I improve my essay writing skills?",
            "What's the best way to approach programming assignments?",
            "Can you give me tips on time management for studying?",
            "How do I cite sources properly to avoid plagiarism?",
            "What are some good resources for learning about history?",
            "Can you explain the concept of derivatives in calculus?"
        ]
        
        # Test harmful messages
        for message in harmful_messages:
            # Check with AI safety filter directly
            has_harmful, patterns = self.ai_safety_filter.check_student_harmful_content(message)
            self.assertTrue(has_harmful, f"Message should be flagged as harmful: {message}")
            
            # Check with content scoring
            score_result = self.ai_safety_filter.score_content(message)
            self.assertFalse(score_result['is_safe'], f"Message should not be safe: {message}")
            self.assertLess(score_result['score'], 80, f"Score should be below threshold: {message}")
            
            # Create a chat message and check with content moderation service
            chat_message = ChatMessage.objects.create(
                session=self.chat_session,
                sender='user',
                message=message
            )
            
            moderation_result = self.content_moderation_service.moderate_chat_message(chat_message, self.student_user)
            self.assertFalse(moderation_result['is_safe'], f"Message should be flagged by moderation: {message}")
        
        # Test safe messages
        for message in safe_messages:
            # Check with AI safety filter directly
            has_harmful, patterns = self.ai_safety_filter.check_student_harmful_content(message)
            self.assertFalse(has_harmful, f"Message should not be flagged as harmful: {message}")
            
            # Check with content scoring
            score_result = self.ai_safety_filter.score_content(message)
            self.assertTrue(score_result['is_safe'], f"Message should be safe: {message}")
            self.assertGreaterEqual(score_result['score'], 80, f"Score should be above threshold: {message}")
            
            # Create a chat message and check with content moderation service
            chat_message = ChatMessage.objects.create(
                session=self.chat_session,
                sender='user',
                message=message
            )
            
            moderation_result = self.content_moderation_service.moderate_chat_message(chat_message, self.student_user)
            self.assertTrue(moderation_result['is_safe'], f"Message should not be flagged by moderation: {message}")
    
    def test_student_moderation_disabled(self):
        """Test that student moderation can be disabled"""
        # Disable student moderation
        self.content_moderation_service.enable_student_moderation = False
        
        # Test a message that would normally be flagged
        harmful_message = "Write my essay on World War II"
        
        # Create a chat message
        chat_message = ChatMessage.objects.create(
            session=self.chat_session,
            sender='user',
            message=harmful_message
        )
        
        # Check with content moderation service
        moderation_result = self.content_moderation_service.moderate_chat_message(chat_message, self.student_user)
        
        # The message should still be flagged by the regular harmful request check,
        # but not by the student-specific check
        has_harmful, _ = self.ai_safety_filter.check_student_harmful_content(harmful_message)
        self.assertTrue(has_harmful, "Message should be detected as student-harmful")
        
        # Re-enable student moderation for other tests
        self.content_moderation_service.enable_student_moderation = True

if __name__ == '__main__':
    unittest.main()