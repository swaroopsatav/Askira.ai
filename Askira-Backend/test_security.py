import requests
import sys
import os
from urllib.parse import urljoin

def test_security_headers(base_url):
    """
    Test if security headers are properly set in HTTP responses.
    
    Args:
        base_url (str): The base URL of the application to test
    
    Returns:
        bool: True if all security headers are properly set, False otherwise
    """
    print(f"Testing security headers for {base_url}")
    
    try:
        # Make a request to the base URL
        response = requests.get(base_url, allow_redirects=False)
        
        # Check if the response is a redirect to HTTPS (if using HTTP)
        if base_url.startswith('http://') and response.status_code in (301, 302):
            redirect_url = response.headers.get('Location', '')
            if redirect_url.startswith('https://'):
                print("✓ SECURE_SSL_REDIRECT is working correctly")
                # Follow the redirect
                response = requests.get(redirect_url)
            else:
                print("✗ SECURE_SSL_REDIRECT is not redirecting to HTTPS")
                return False
        
        # Check security headers
        headers = response.headers
        
        # Required security headers
        security_headers = {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'Referrer-Policy': 'same-origin',
            'Content-Security-Policy': None,  # Just check if it exists
        }
        
        # Check each required header
        all_headers_present = True
        for header, expected_value in security_headers.items():
            if header in headers:
                if expected_value is None or headers[header] == expected_value:
                    print(f"✓ {header} is properly set: {headers[header]}")
                else:
                    print(f"✗ {header} has incorrect value: {headers[header]}, expected: {expected_value}")
                    all_headers_present = False
            else:
                print(f"✗ {header} is missing")
                all_headers_present = False
        
        # Check cookie security
        if 'Set-Cookie' in headers:
            cookie = headers['Set-Cookie']
            if 'HttpOnly' in cookie:
                print("✓ HttpOnly cookie flag is set")
            else:
                print("✗ HttpOnly cookie flag is not set")
                all_headers_present = False
            
            if 'Secure' in cookie:
                print("✓ Secure cookie flag is set")
            else:
                print("✗ Secure cookie flag is not set")
                all_headers_present = False
        
        return all_headers_present
    
    except Exception as e:
        print(f"Error testing security headers: {str(e)}")
        return False

if __name__ == "__main__":
    # Get the base URL from command line arguments or use default
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    
    # Test security headers
    if test_security_headers(base_url):
        print("\nAll security headers are properly set!")
        sys.exit(0)
    else:
        print("\nSome security headers are missing or incorrect!")
        sys.exit(1)