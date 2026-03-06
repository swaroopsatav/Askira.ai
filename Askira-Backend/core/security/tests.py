"""
Tests for the security module.

This module contains tests for the security-related functionality, including:
- CSP violation reporting
- Security headers
"""

import json
import unittest
from django.test import TestCase, Client
from django.urls import reverse
from django.conf import settings


class CSPReportTests(TestCase):
    """
    Tests for the CSP violation reporting functionality.
    """

    def setUp(self):
        """
        Set up the test environment.
        """
        self.client = Client()
        self.csp_report_url = '/security/csp-report/'
        self.api_csp_report_url = '/security/api/csp-report/'

    def test_csp_report_endpoint(self):
        """
        Test that the CSP report endpoint accepts POST requests with CSP violation reports.
        """
        # Sample CSP violation report
        csp_report = {
            'csp-report': {
                'document-uri': 'http://example.com/page.html',
                'referrer': 'http://example.com/referrer.html',
                'violated-directive': 'script-src-elem',
                'effective-directive': 'script-src-elem',
                'original-policy': "script-src 'self'; object-src 'none'; base-uri 'self'",
                'disposition': 'enforce',
                'blocked-uri': 'http://example.com/script.js',
                'line-number': 5,
                'column-number': 10,
                'source-file': 'http://example.com/page.html',
                'status-code': 0,
            }
        }

        # Send a POST request to the CSP report endpoint
        response = self.client.post(
            self.csp_report_url,
            data=json.dumps(csp_report),
            content_type='application/csp-report'
        )

        # Check that the response is 204 No Content
        self.assertEqual(response.status_code, 204)

    def test_api_csp_report_endpoint(self):
        """
        Test that the API CSP report endpoint accepts POST requests with CSP violation reports.
        """
        # Sample CSP violation report
        csp_report = {
            'document-uri': 'http://example.com/page.html',
            'referrer': 'http://example.com/referrer.html',
            'violated-directive': 'script-src-elem',
            'effective-directive': 'script-src-elem',
            'original-policy': "script-src 'self'; object-src 'none'; base-uri 'self'",
            'disposition': 'enforce',
            'blocked-uri': 'http://example.com/script.js',
            'line-number': 5,
            'column-number': 10,
            'source-file': 'http://example.com/page.html',
            'status-code': 0,
        }

        # Send a POST request to the API CSP report endpoint
        response = self.client.post(
            self.api_csp_report_url,
            data=json.dumps(csp_report),
            content_type='application/json'
        )

        # Check that the response is 204 No Content
        self.assertEqual(response.status_code, 204)


class SecurityHeadersTests(TestCase):
    """
    Tests for the security headers functionality.
    """

    def setUp(self):
        """
        Set up the test environment.
        """
        self.client = Client()

    def test_security_headers(self):
        """
        Test that the security headers are set correctly.
        """
        # Send a GET request to the home page
        response = self.client.get('/')

        # Check that the security headers are set
        self.assertIn('Content-Security-Policy', response.headers)
        self.assertIn('X-Content-Type-Options', response.headers)
        self.assertIn('X-Frame-Options', response.headers)
        self.assertIn('Referrer-Policy', response.headers)

        # Check the values of the security headers
        self.assertEqual(response.headers['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(response.headers['X-Frame-Options'], 'DENY')
        self.assertEqual(response.headers['Referrer-Policy'], 'same-origin')

        # Check that the CSP header contains the expected directives
        csp_header = response.headers['Content-Security-Policy']
        self.assertIn("default-src 'self'", csp_header)
        self.assertIn("object-src 'none'", csp_header)


if __name__ == '__main__':
    unittest.main()