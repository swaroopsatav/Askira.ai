import React from 'react';
import { Link } from 'react-router-dom';

function CookiePolicy() {
  return (
    <div className="container mx-auto py-8 px-4 max-w-4xl">
      <h1 className="text-3xl font-bold mb-6">Cookie Policy</h1>
      
      <div className="bg-white p-6 rounded shadow-md">
        <h2 className="text-xl font-semibold mb-4">1. What Are Cookies?</h2>
        <p className="mb-4">Cookies are small text files stored on your device by your browser. They help us remember your preferences, keep you logged in, and analyze how you use our site.</p>
        <h2 className="text-xl font-semibold mb-4">2. How We Use Cookies</h2>
        <ul className="list-disc pl-8 mb-4">
          <li>Authentication: To keep you logged in and secure your session.</li>
          <li>Preferences: To remember your language, theme, and other settings.</li>
          <li>Analytics: To understand how users interact with our site and improve our services.</li>
        </ul>
        <h2 className="text-xl font-semibold mb-4">3. Managing Cookies</h2>
        <p className="mb-4">You can control and delete cookies through your browser settings. However, disabling cookies may affect your experience on Askira.ai.</p>
        <h2 className="text-xl font-semibold mb-4">4. Third-Party Cookies</h2>
        <p className="mb-4">We may use third-party services (like Google Analytics) that set their own cookies. These are governed by their respective privacy policies.</p>
        <h2 className="text-xl font-semibold mb-4">5. Changes to This Policy</h2>
        <p className="mb-4">We may update this Cookie Policy from time to time. Please review it periodically for changes.</p>
        <h2 className="text-xl font-semibold mb-4">6. Contact Us</h2>
        <p className="mb-4">If you have questions about our use of cookies, contact us at privacy@askira.com.</p>

        <div className="mt-8">
          <Link to="/" className="text-blue-500 hover:underline">
            Back to Home
          </Link>
        </div>
      </div>
    </div>
  );
}

export default CookiePolicy;