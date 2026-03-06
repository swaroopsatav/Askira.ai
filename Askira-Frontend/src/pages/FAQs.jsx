import { useState } from 'react';
import { Helmet } from 'react-helmet';
import { Link } from 'react-router-dom';
import Header from '../components/Header';

const faqs = [
  {
    question: 'What is your return policy?',
    answer: 'We offer a 30-day return policy with a full refund. Please retain your receipt.'
  },
  {
    question: 'How long does shipping take?',
    answer: 'Shipping typically takes 5–7 business days depending on your location.'
  },
  // Add more FAQ items as needed
];

function FAQs() {
  const [openIndex, setOpenIndex] = useState(0);

  return (
    <>
      <div className="bg-light min-vh-100">
        <Helmet>
          <title>Frequently Asked Questions - AskIra</title>
          <meta name="description" content="Find answers to commonly asked questions about AskIra, our AI-powered question answering platform, subscriptions, and more." />
        </Helmet>
        <main id="pagemain">
          <section id="subscriptionsections">
            <div className="container pt-5 pb-5">
              <div className="row justify-content-center">
                <div className="col-12 col-md-12 col-lg-9">
                  <h5 className="mb-2">Support</h5>
                  <div className="d-flex justify-content-between align-items-start mb-5 gap-4 flex-column flex-md-row align-items-md-center">
                    <h1 className="display-5 mb-0">Got Questions? We've Got Answers.</h1>
                  </div>
                  <div id="features-cards">
                    <div className="accordion" id="faqAccordion">
                      {faqs.map((faq, idx) => (
                        <div className="accordion-item" key={idx}>
                          <h2 className="accordion-header" id={`faqHeading${idx}`}>
                            <button
                              className={`accordion-button${openIndex === idx ? '' : ' collapsed'}`}
                              type="button"
                              aria-expanded={openIndex === idx}
                              aria-controls={`faqCollapse${idx}`}
                              onClick={() => setOpenIndex(openIndex === idx ? -1 : idx)}
                            >
                              {faq.question}
                            </button>
                          </h2>
                          <div
                            id={`faqCollapse${idx}`}
                            className={`accordion-collapse collapse${openIndex === idx ? ' show' : ''}`}
                            aria-labelledby={`faqHeading${idx}`}
                          >
                            <div className="accordion-body">
                              {faq.answer}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                  <div className="bg-light p-4 rounded shadow-sm text-center mt-5">
                    <h2 className="h4 mb-3">Still Have Questions?</h2>
                    <p className="text-muted mb-4">
                      If you couldn't find the answer you were looking for, our support team is here to help.
                    </p>
                    <Link to="/contact" className="btn btn-primary px-4 py-2">
                      Contact Support
                    </Link>
                  </div>
                </div>
              </div>
            </div>
          </section>
        </main>
      </div>
    </>
  );
}

export default FAQs;