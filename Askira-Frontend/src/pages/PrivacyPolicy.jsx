import React from 'react';
import { Link } from 'react-router-dom';

function PrivacyPolicy() {
  return (
    <div className="container mx-auto py-8 px-4 max-w-4xl">
      <h1 className="text-3xl font-bold mb-6">Privacy Policy</h1>
      <div className="bg-white p-6 rounded shadow-md">
        <h2 className="text-xl font-semibold mb-4">1. Introduction</h2>
        <p className="mb-4">
          This Privacy Policy explains how Askira ("we", "our", or "us") collects, uses, shares, and protects your personal information when you use our platform and services. We are committed to protecting your privacy and ensuring that your personal information is handled in a safe and responsible manner in compliance with applicable data protection laws, including the General Data Protection Regulation (GDPR).
        </p>
        <h2 className="text-xl font-semibold mb-4">2. Data Controller</h2>
        <p className="mb-4">
          Askira is the data controller responsible for your personal information. If you have any questions about this Privacy Policy or our data practices, please contact our Data Protection Officer at <a href="mailto:dpo@askira.com" className="text-blue-500 underline">dpo@askira.com</a>.
        </p>
        <h2 className="text-xl font-semibold mb-4">3. Information We Collect</h2>
        <h3 className="font-semibold mt-4 mb-2">3.1 Information You Provide to Us</h3>
        <ul className="list-disc pl-8 mb-4">
          <li>Create an account (username, email, password)</li>
          <li>Complete your profile (name, bio, profile picture)</li>
          <li>Use our services (chat messages, forum posts, progress data)</li>
          <li>Contact our support team</li>
          <li>Participate in surveys or promotions</li>
        </ul>
        <h3 className="font-semibold mt-4 mb-2">3.2 Information We Collect Automatically</h3>
        <ul className="list-disc pl-8 mb-4">
          <li>Log data (IP address, browser type, pages visited, time spent)</li>
          <li>Device information (device type, operating system)</li>
          <li>Usage data (features used, interactions with content)</li>
          <li>Cookies and similar technologies (see our Cookie Policy for details)</li>
        </ul>
        <h3 className="font-semibold mt-4 mb-2">3.3 Information from Third Parties</h3>
        <ul className="list-disc pl-8 mb-4">
          <li>Social media platforms (when you use social login)</li>
          <li>Payment processors (for subscription management)</li>
          <li>Analytics providers</li>
          <li>Marketing partners</li>
        </ul>
        <h2 className="text-xl font-semibold mb-4">4. How We Use Your Information</h2>
        <h3 className="font-semibold mt-4 mb-2">4.1 Providing and Improving Our Services</h3>
        <ul className="list-disc pl-8 mb-4">
          <li>To create and maintain your account</li>
          <li>To provide the features and functionality you request</li>
          <li>To personalize your experience</li>
          <li>To improve and develop new features</li>
          <li>To ensure technical functionality and security</li>
        </ul>
        <h3 className="font-semibold mt-4 mb-2">4.2 Communications</h3>
        <ul className="list-disc pl-8 mb-4">
          <li>To respond to your inquiries and support requests</li>
          <li>To send important notices and updates</li>
          <li>To provide information about new features or services</li>
          <li>To send marketing communications (with your consent)</li>
        </ul>
        <h3 className="font-semibold mt-4 mb-2">4.3 Research and Analytics</h3>
        <ul className="list-disc pl-8 mb-4">
          <li>To analyze usage patterns and trends</li>
          <li>To monitor and improve performance</li>
          <li>To develop new products and services</li>
          <li>To generate aggregated, non-identifying analytics</li>
        </ul>
        <h3 className="font-semibold mt-4 mb-2">4.4 Legal and Security</h3>
        <ul className="list-disc pl-8 mb-4">
          <li>To protect our rights, property, or safety</li>
          <li>To detect and prevent fraud and abuse</li>
          <li>To comply with legal obligations</li>
          <li>To enforce our terms of service</li>
        </ul>
        <h2 className="text-xl font-semibold mb-4">5. Legal Basis for Processing</h2>
        <ul className="list-disc pl-8 mb-4">
          <li><b>Performance of a Contract</b>: To provide our services as agreed in our Terms of Service</li>
          <li><b>Legitimate Interests</b>: For our legitimate business interests, such as improving our services, ensuring security, and preventing fraud</li>
          <li><b>Consent</b>: For specific purposes where we ask for your consent, such as marketing communications</li>
          <li><b>Legal Obligation</b>: To comply with legal requirements</li>
        </ul>
        <h2 className="text-xl font-semibold mb-4">6. Data Sharing and Disclosure</h2>
        <h3 className="font-semibold mt-4 mb-2">6.1 Service Providers</h3>
        <p className="mb-4">We share information with third-party service providers who help us operate our platform, such as cloud hosting, payment processors, analytics, customer support, and marketing tools. These providers are contractually obligated to use your information only to provide services to us and in accordance with applicable data protection laws.</p>
        <h3 className="font-semibold mt-4 mb-2">6.2 Legal Requirements</h3>
        <p className="mb-4">We may disclose your information if required by law, regulation, legal process, or governmental request.</p>
        <h3 className="font-semibold mt-4 mb-2">6.3 Business Transfers</h3>
        <p className="mb-4">If we are involved in a merger, acquisition, or sale of all or a portion of our assets, your information may be transferred as part of that transaction.</p>
        <h3 className="font-semibold mt-4 mb-2">6.4 With Your Consent</h3>
        <p className="mb-4">We may share your information with third parties when you have given us your consent to do so.</p>
        <h2 className="text-xl font-semibold mb-4">7. Data Retention</h2>
        <p className="mb-4">We retain your personal information for as long as necessary to provide our services, comply with legal obligations, resolve disputes, and enforce our agreements. Specific retention periods for different types of data are outlined in our Data Retention Policy, which includes:</p>
        <ul className="list-disc pl-8 mb-4">
          <li><b>Account information</b>: 7 years after account closure</li>
          <li><b>Profile information</b>: 1 year after account closure</li>
          <li><b>Authentication data</b>: 90 days after account closure</li>
          <li><b>Chat messages</b>: 2 years</li>
          <li><b>Forum posts</b>: 5 years</li>
          <li><b>Progress data</b>: 3 years after last activity</li>
          <li><b>Activity logs</b>: 2 years</li>
        </ul>
        <p className="mb-4">You can request deletion of your data at any time (see Your Rights section below).</p>
        <h2 className="text-xl font-semibold mb-4">8. Data Security</h2>
        <ul className="list-disc pl-8 mb-4">
          <li>Encryption of sensitive data at rest and in transit</li>
          <li>Regular security assessments and penetration testing</li>
          <li>Access controls and authentication mechanisms</li>
          <li>Security monitoring and incident response procedures</li>
          <li>Regular security training for staff</li>
        </ul>
        <p className="mb-4">While we strive to protect your information, no security system is impenetrable, and we cannot guarantee the absolute security of your data.</p>
        <h2 className="text-xl font-semibold mb-4">9. International Data Transfers</h2>
        <p className="mb-4">We may transfer your information to countries outside the European Economic Area (EEA) or your country of residence. When we do, we ensure appropriate safeguards are in place to protect your information and comply with applicable data protection laws, such as Standard Contractual Clauses, adequacy decisions, Privacy Shield certification, or binding corporate rules.</p>
        <h2 className="text-xl font-semibold mb-4">10. Your Rights</h2>
        <h3 className="font-semibold mt-4 mb-2">10.1 GDPR Rights (for EEA residents)</h3>
        <ul className="list-disc pl-8 mb-4">
          <li><b>Right to Access</b>: Request a copy of your personal information</li>
          <li><b>Right to Rectification</b>: Correct inaccurate or incomplete information</li>
          <li><b>Right to Erasure</b>: Request deletion of your personal information</li>
          <li><b>Right to Restriction</b>: Request restriction of processing of your information</li>
          <li><b>Right to Data Portability</b>: Receive your information in a structured, commonly used format</li>
          <li><b>Right to Object</b>: Object to processing based on legitimate interests or for direct marketing</li>
          <li><b>Right to Withdraw Consent</b>: Withdraw consent where processing is based on consent</li>
          <li><b>Right to Lodge a Complaint</b>: File a complaint with a supervisory authority</li>
        </ul>
        <h3 className="font-semibold mt-4 mb-2">10.2 How to Exercise Your Rights</h3>
        <p className="mb-4">You can exercise your rights by using the privacy settings in your account, contacting our Data Protection Officer at <a href="mailto:dpo@askira.com" className="text-blue-500 underline">dpo@askira.com</a>, or submitting a request through our platform's privacy request form. We will respond to your request within 30 days. We may need to verify your identity before fulfilling your request.</p>
        <h2 className="text-xl font-semibold mb-4">11. Children's Privacy</h2>
        <p className="mb-4">Our services are not directed to children under the age of 16. We do not knowingly collect personal information from children under 16. If you believe we have collected information from a child under 16, please contact us immediately.</p>
        <h2 className="text-xl font-semibold mb-4">12. Cookies and Tracking Technologies</h2>
        <p className="mb-4">We use cookies and similar technologies to collect information about your usage patterns, preferences, and device information. For more information about our use of cookies and how to manage them, please see our Cookie Policy.</p>
        <h2 className="text-xl font-semibold mb-4">13. Changes to This Privacy Policy</h2>
        <p className="mb-4">We may update this Privacy Policy from time to time to reflect changes in our practices or legal requirements. We will notify you of any material changes by posting the updated policy on our platform and, where appropriate, by email or other means.</p>
        <h2 className="text-xl font-semibold mb-4">14. Contact Us</h2>
        <p className="mb-4">If you have any questions, concerns, or requests regarding this Privacy Policy or our data practices, please contact our Data Protection Officer:<br />
        Email: <a href="mailto:dpo@askira.com" className="text-blue-500 underline">dpo@askira.com</a><br />
        Address: [Your Company Address]<br />
        Phone: [Your Company Phone Number]</p>
        <h2 className="text-xl font-semibold mb-4">15. Data Breach Notification</h2>
        <p className="mb-4">In the event of a personal data breach that is likely to result in a risk to your rights and freedoms, we will notify the relevant supervisory authority within 72 hours of becoming aware of the breach, where feasible. If the breach is likely to result in a high risk to your rights and freedoms, we will also notify you without undue delay.</p>
        <h2 className="text-xl font-semibold mb-4">16. Effective Date</h2>
        <p className="mb-4">This Privacy Policy is effective as of [Date]. Last updated: [Date].</p>
        <div className="mt-8">
          <Link to="/register" className="text-blue-500 hover:underline">
            Back to Registration
          </Link>
        </div>
      </div>
    </div>
  );
}

export default PrivacyPolicy;