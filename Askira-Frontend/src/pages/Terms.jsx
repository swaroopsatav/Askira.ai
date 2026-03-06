import React from 'react';
import { Link } from 'react-router-dom';

function Terms() {
  return (
    <div className="container mx-auto py-8 px-4 max-w-4xl">
      <h1 className="text-3xl font-bold mb-6">Terms and Conditions</h1>

      <div className="bg-white p-6 rounded shadow-md">
        <h2 className="text-xl font-semibold mb-4">1. Introduction</h2>
        <p className="mb-4">
          Welcome to Askira. These Terms and Conditions govern your use of our website and services.
          By accessing or using Askira, you agree to be bound by these Terms. If you disagree with any part of the terms, 
          you may not access the service.
        </p>

        <h2 className="text-xl font-semibold mb-4">2. User Accounts</h2>
        <p className="mb-4">
          When you create an account with us, you must provide information that is accurate, complete, and current at all times.
          Failure to do so constitutes a breach of the Terms, which may result in immediate termination of your account.
        </p>
        <p className="mb-4">
          You are responsible for safeguarding the password that you use to access the service and for any activities or actions under your password.
          You agree not to disclose your password to any third party. You must notify us immediately upon becoming aware of any breach of security or unauthorized use of your account.
        </p>

        <h2 className="text-xl font-semibold mb-4">3. Intellectual Property</h2>
        <p className="mb-4">
          The service and its original content, features, and functionality are and will remain the exclusive property of Askira and its licensors.
          The service is protected by copyright, trademark, and other laws of both the United States and foreign countries.
          Our trademarks and trade dress may not be used in connection with any product or service without the prior written consent of Askira.
        </p>

        <h2 className="text-xl font-semibold mb-4">4. Links To Other Web Sites</h2>
        <p className="mb-4">
          Our service may contain links to third-party web sites or services that are not owned or controlled by Askira.
          Askira has no control over, and assumes no responsibility for, the content, privacy policies, or practices of any third-party web sites or services.
          You further acknowledge and agree that Askira shall not be responsible or liable, directly or indirectly, for any damage or loss caused or alleged to be caused by or in connection with use of or reliance on any such content, goods or services available on or through any such web sites or services.
        </p>

        <h2 className="text-xl font-semibold mb-4">5. Termination</h2>
        <p className="mb-4">
          We may terminate or suspend your account immediately, without prior notice or liability, for any reason whatsoever, including without limitation if you breach the Terms.
          Upon termination, your right to use the service will immediately cease. If you wish to terminate your account, you may simply discontinue using the service.
        </p>

        <h2 className="text-xl font-semibold mb-4">6. Limitation Of Liability</h2>
        <p className="mb-4">
          In no event shall Askira, nor its directors, employees, partners, agents, suppliers, or affiliates, be liable for any indirect, incidental, special, consequential or punitive damages, including without limitation, loss of profits, data, use, goodwill, or other intangible losses, resulting from your access to or use of or inability to access or use the service.
        </p>

        <h2 className="text-xl font-semibold mb-4">7. User Conduct</h2>
        <p className="mb-4">
          You agree not to use the service:
        </p>
        <ul className="list-disc pl-8 mb-4">
          <li>In any way that violates any applicable national or international law or regulation</li>
          <li>To transmit, or procure the sending of, any advertising or promotional material, including any "junk mail", "chain letter", "spam", or any other similar solicitation</li>
          <li>To impersonate or attempt to impersonate Askira, an Askira employee, another user, or any other person or entity</li>
          <li>To engage in any other conduct that restricts or inhibits anyone's use or enjoyment of the service, or which may harm Askira or users of the service</li>
        </ul>

        <h2 className="text-xl font-semibold mb-4">8. Dispute Resolution</h2>
        <p className="mb-4">
          Any disputes arising out of or related to these Terms or the service shall be resolved through binding arbitration in accordance with the rules of the American Arbitration Association. The arbitration shall be conducted in San Francisco, California, and the judgment of the arbitrator may be entered in any court having jurisdiction thereof.
        </p>

        <h2 className="text-xl font-semibold mb-4">9. Governing Law</h2>
        <p className="mb-4">
          These Terms shall be governed and construed in accordance with the laws of the State of California, United States, without regard to its conflict of law provisions.
        </p>

        <h2 className="text-xl font-semibold mb-4">10. Changes</h2>
        <p className="mb-4">
          We reserve the right, at our sole discretion, to modify or replace these Terms at any time. If a revision is material we will try to provide at least 30 days notice prior to any new terms taking effect.
          What constitutes a material change will be determined at our sole discretion.
        </p>

        <h2 className="text-xl font-semibold mb-4">11. Contact Us</h2>
        <p className="mb-4">
          If you have any questions about these Terms, please contact us at terms@askira.com.
        </p>

        <div className="mt-8">
          <Link to="/register" className="text-blue-500 hover:underline">
            Back to Registration
          </Link>
        </div>
      </div>
    </div>
  );
}

export default Terms;
