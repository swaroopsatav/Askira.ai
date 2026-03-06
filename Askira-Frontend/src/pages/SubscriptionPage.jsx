import React, { useState, useEffect, useRef } from 'react';
import { Helmet } from 'react-helmet-async';
import '../assets/askira.css';
import subscriptionAPI from '../services/subscriptionAPI';

const SubscriptionPage = () => {
  const [plans, setPlans] = useState([]);
  const [currentSubscription, setCurrentSubscription] = useState(null);
  const [billingYearly, setBillingYearly] = useState(false);
  const [activePlan, setActivePlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [offcanvasOpen, setOffcanvasOpen] = useState(false);
  const offcanvasRef = useRef();
  const [checkoutPlan, setCheckoutPlan] = useState(null);
  const [showCheckout, setShowCheckout] = useState(false);
  const [message, setMessage] = useState(null);
  const [subscriptionValid, setSubscriptionValid] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        const [plansRes, subRes] = await Promise.all([
          subscriptionAPI.getPlans(),
          subscriptionAPI.getCurrentSubscription(),
        ]);
        let plansArr = [];
        if (Array.isArray(plansRes.data)) {
          plansArr = plansRes.data;
        } else if (Array.isArray(plansRes.data?.data)) {
          plansArr = plansRes.data.data;
        } else if (Array.isArray(plansRes.data?.results)) {
          plansArr = plansRes.data.results;
        }
        setPlans(plansArr);
        setCurrentSubscription(subRes.data);
        setActivePlan(subRes.data?.plan?.id || null);
      } catch (err) {
        setError('Failed to load subscription data.');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  // Validate subscription after login
  useEffect(() => {
    fetch('/api/v1/subscriptions/current/', { credentials: 'include' })
      .then(res => {
        if (res.status === 404) {
          setSubscriptionValid(false);
          return null;
        }
        return res.json();
      })
      .then(data => {
        if (data && data.status !== 404) {
          setSubscriptionValid(true);
          setCurrentSubscription(data);
        } else {
          setSubscriptionValid(false);
        }
      });
  }, []);

  // Header scroll effect
  useEffect(() => {
    const onScroll = () => {
      const header = document.querySelector('#masthead');
      if (header) {
        if (window.scrollY > 150) {
          header.classList.add('scrolled');
        } else {
          header.classList.remove('scrolled');
        }
      }
    };
    window.addEventListener('scroll', onScroll);
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  // Offcanvas open/close
  const openOffcanvas = () => setOffcanvasOpen(true);
  const closeOffcanvas = () => setOffcanvasOpen(false);

  // Plan card click
  const handlePlanClick = (planId) => {
    setActivePlan(planId);
  };

  // Billing switch
  const handleBillingSwitch = () => {
    setBillingYearly((prev) => !prev);
  };

  // Helper to get price for current billing cycle
  const getPlanPrice = (plan) => {
    if (billingYearly) {
      // Apply 30% discount for yearly on all plans
      const discounted = Number(plan.price) * 0.7;
      return { original: Number(plan.price), discounted: Math.round(discounted * 100) / 100 };
    }
    // Monthly: show normal price
    return { original: Number(plan.price), discounted: Number(plan.price) };
  };

  const getPriceLabel = (plan) => {
    if (billingYearly && plan.billing_cycle === 'yearly') return 'Per Year';
    if (!billingYearly && plan.billing_cycle === 'monthly') return 'Per Month';
    if (plan.billing_cycle === 'yearly') return 'Per Year';
    return 'Per Month';
  };

  // Helper to get user-friendly feature names
  const featureDisplayNames = {
    chat_access: 'AI Chat Access',
    daily_chat_limit: 'Daily AI Chats',
    unlimited_chats: 'Unlimited AI Chats',
    weekly_challenge: 'Weekly Challenge',
    journaling_prompts: 'Journaling Prompts',
    progress_tracking: 'Progress Tracking',
    email_support: 'Email Support',
    personalized_weekly_plans: 'Personalized Weekly Plans',
    custom_focus_training: 'Custom Focus Training',
    early_access: 'Early Access to New Features',
    digital_certificate: 'Digital Certificate of Progress',
  };

  // Helper to get features (array of {name, enabled})
  const getFeatures = (plan) => {
    if (Array.isArray(plan.features)) return plan.features;
    if (typeof plan.features === 'object' && plan.features !== null) {
      return Object.entries(plan.features).map(([name, enabled]) => ({ name, enabled }));
    }
    return [];
  };

  // Helper to determine upgrade/downgrade
  const getPlanAction = (plan) => {
    if (!currentSubscription || !currentSubscription.plan) return null;
    const currentPrice = currentSubscription.plan.price;
    if (plan.id === currentSubscription.plan.id) return 'current';
    if (plan.price > currentPrice) return 'upgrade';
    if (plan.price < currentPrice) return 'downgrade';
    return null;
  };

  const handleCheckout = (plan) => {
    setCheckoutPlan(plan);
    fetch('/api/v1/subscriptions/checkout/session/', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({plan_id: plan.id}),
      credentials: 'include'
    })
    .then(res => res.json())
    .then(data => {
      const stripe = window.Stripe(data.publicKey);
      stripe.redirectToCheckout({ sessionId: data.sessionId });
    });
  };

  const handleStripeCheckout = async (plan) => {
    setLoading(true);
    setError('');
    try {
      const response = await subscriptionAPI.createCheckout(plan);
      const sessionUrl = response.data.url;
      window.location.href = sessionUrl; // Stripe hosted payment page
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to initiate payment.');
    } finally {
      setLoading(false);
    }
  };

  const handlePlanChange = (plan) => {
    if (!currentSubscription || !currentSubscription.id) return;
    fetch(`/api/v1/subscriptions/${currentSubscription.id}/change_plan/`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({plan_id: plan.id}),
      credentials: 'include'
    })
    .then(res => res.json())
    .then(data => {
      if (data.message) {
        setMessage(data.message);
        setCurrentSubscription({ ...currentSubscription, plan });
      } else {
        setMessage(data.error || 'Failed to change plan.');
      }
      setTimeout(() => setMessage(null), 4000);
    })
    .catch(() => {
      setMessage('Failed to change plan.');
      setTimeout(() => setMessage(null), 4000);
    });
  };

  if (loading) {
    return <div className="container pt-5 pb-5 text-center">Loading...</div>;
  }
  if (error) {
    return <div className="container pt-5 pb-5 text-danger text-center">{error}</div>;
  }

  return (
    <>
      <main id="pagemain">
        {!subscriptionValid && (
          <div className="alert alert-warning text-center mb-4">
            You do not have an active subscription. Please choose a plan to access premium features.
          </div>
        )}
        <section id="subscriptionsections" className="bg-grad" style={{background: 'url(/static/img/bg.png) center bottom no-repeat', backgroundSize: 'contain', position: 'relative', minHeight: '100vh', paddingTop: '90px'}}>
          <div className="container pt-5 pb-5">
            <div className="row justify-content-center">
              <div className="col-12 col-md-12 col-lg-9">
                <h5 className="page-titles mb-">Subscription Plans</h5>
                <div className="d-flex justify-content-between align-items-start mb-0 mb-md-5 gap-4 flex-column flex-md-row align-items-md-center">
                  <h1 className="font-45 mb-0">Upgrade Your Plan</h1>
                  <div className="btn-group mb-3" role="group" aria-label="Billing Toggle">
                    <button
                      type="button"
                      className={`btn ${!billingYearly ? 'btn-gradient' : 'btn-outline-primary'}`}
                      onClick={() => setBillingYearly(false)}
                    >
                      Monthly
                    </button>
                    <button
                      type="button"
                      className={`btn ${billingYearly ? 'btn-gradient' : 'btn-outline-primary'}`}
                      onClick={() => setBillingYearly(true)}
                    >
                      Yearly <span className="savetext">(save 30%)</span>
                    </button>
                  </div>
                </div>
                <ul className="plans-main mt-5 pt-0 pt-md-0">
                  {plans.map((plan, idx) => {
                    const isActive = activePlan === plan.id;
                    const isCurrent = currentSubscription?.plan?.id === plan.id;
                    const features = getFeatures(plan);
                    // SVGs for plan headers (use different SVGs for each plan, or fallback)
                    const planSVGs = [
                      <svg width="54" height="54" viewBox="0 0 54 54" fill="none" xmlns="http://www.w3.org/2000/svg" key="svg1"><path d="M52.4883 1.29202C51.9078 0.715638 51.1797 0.310443 50.3839 0.120967C49.5881 -0.0685079 48.7555 -0.0349292 47.9775 0.218013L3.08402 15.1927C2.25142 15.4566 1.51568 15.9612 0.969717 16.6429C0.423758 17.3247 0.0920729 18.1529 0.0165525 19.023C-0.0589678 19.8931 0.125064 20.7661 0.545406 21.5317C0.965748 22.2973 1.60354 22.9212 2.37824 23.3245L21.0046 32.5303L30.2104 51.218C30.5804 51.9495 31.1466 52.5636 31.8456 52.9917C32.5447 53.4198 33.3491 53.6451 34.1688 53.6422H34.4757C35.3536 53.5775 36.1918 53.2503 36.8813 52.7031C37.5708 52.1558 38.0798 51.4139 38.3421 50.5736L53.5317 5.80285C53.8029 5.02935 53.8488 4.19473 53.6641 3.39614C53.4794 2.59756 53.0716 1.86786 52.4883 1.29202ZM4.98654 19.4274L44.1724 6.3552L22.4161 28.1115L4.98654 19.4274ZM34.3836 48.7938L25.6688 31.3642L47.4252 9.6079L34.3836 48.7938Z" fill=""/></svg>,
                      <svg width="61" height="61" viewBox="0 0 61 61" fill="none" xmlns="http://www.w3.org/2000/svg" key="svg2"><path d="M48.3835 53.3588L42.7423 27.6598L53.7113 16.6907C58.4124 11.9897 59.9794 5.72165 58.4124 2.58763C55.2783 1.02062 49.0103 2.58763 44.3093 7.28866L33.3402 18.2577L7.64124 12.6165C6.07423 12.3031 4.82062 12.9299 4.19381 14.1835L3.25361 15.7505C2.6268 17.3175 2.94021 18.8845 4.19381 19.8247L20.8041 30.7938L14.5361 40.1959H5.13402L2 43.3299L11.4021 49.5979L17.6701 59L20.8041 55.866V46.4639L30.2062 40.1959L41.1753 56.8062C42.1155 58.0598 43.6825 58.3732 45.2495 57.7464L46.8165 57.1196C48.0701 56.1794 48.6969 54.9258 48.3835 53.3588Z" stroke="" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/></svg>,
                      <svg width="84" height="92" viewBox="0 0 84 92" fill="none" xmlns="http://www.w3.org/2000/svg" key="svg3"><path d="M26.1845 51.4552L34.8524 60.4361L54.1279 50.7702C56.8363 49.4127 59.1748 47.4183 60.9427 44.9582C62.7106 42.4981 63.8551 39.6456 64.278 36.6458L66.1084 23.6472C66.1483 23.3654 66.1233 23.0783 66.0355 22.8076C65.9478 22.5369 65.7994 22.2897 65.6018 22.085C65.4041 21.8802 65.1624 21.7232 64.895 21.6258C64.6276 21.5285 64.3415 21.4934 64.0585 21.5232L51.0032 22.8916C47.9902 23.2079 45.099 24.2505 42.5777 25.9301C40.0564 27.6097 37.9804 29.876 36.5278 32.5345L26.1845 51.4552ZM26.1845 51.4552L15.1932 49.0535C15.1932 49.0535 19.8401 35.8952 33.0375 38.3361M19.4489 57.9561C14.9584 62.2901 17.0472 68.9475 17.0472 68.9475C17.0472 68.9475 23.6263 71.2709 28.1167 66.937M49.1402 55.0202C51.1116 68.2959 37.7968 72.4733 37.7968 72.4733L35.7863 61.4038" stroke="" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/><path d="M43.9918 42.9449C42.8423 41.754 42.2131 40.1552 42.2424 38.5003C42.2718 36.8454 42.9573 35.27 44.1482 34.1206C45.3392 32.9711 46.9379 32.3419 48.5928 32.3712C50.2477 32.4006 51.8232 33.0861 52.9726 34.277C54.122 35.468 54.7513 37.0667 54.7219 38.7216C54.6926 40.3765 54.007 41.952 52.8161 43.1014C51.6252 44.2508 50.0264 44.8801 48.3715 44.8507C46.7166 44.8214 45.1412 44.1358 43.9918 42.9449Z" stroke="" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/></svg>
                    ];
                    // Highlight Ultimate Genie Pass (yearly) as Best Value
                    const isBestValue = plan.slug === 'ultimate-genie-pass' && plan.billing_cycle === 'yearly';
                    // Determine upgrade/downgrade
                    const planAction = getPlanAction(plan);
                    return (
                      <li key={plan.id} className={`${isActive ? 'active' : ''} ${isBestValue ? 'best-value' : ''}`} onClick={() => handlePlanClick(plan.id)} style={isBestValue ? {border: '2px solid #ffb400', boxShadow: '0 0 24px 0 #ffe9b3'} : {}}>
                        {isBestValue && (
                          <div className="best-value-badge" style={{position: 'absolute', top: '-18px', right: '-18px', background: '#ffb400', color: '#fff', padding: '6px 18px', borderRadius: '24px', fontWeight: 'bold', fontSize: '1rem', zIndex: 2, boxShadow: '0 2px 8px #ffe9b3'}}>Best Value</div>
                        )}
                        <div className="plan-headers">
                          {planSVGs[idx % planSVGs.length]}
                          <h2 className="mb-0">{plan.name}</h2>
                        </div>
                        <div className="plan-body">
                          <div className="plans-titles text-center">
                            <h3>
                              {billingYearly ? (
                                <>
                                  <span style={{textDecoration: 'line-through', color: '#888', fontSize: '1rem', marginRight: 8}}>
                                    ${getPlanPrice(plan).original}
                                  </span>
                                  <span className="text-success" style={{fontWeight: 700, fontSize: '2rem'}}>
                                    ${getPlanPrice(plan).discounted}
                                  </span>
                                </>
                              ) : (
                                <span style={{fontWeight: 700, fontSize: '2rem'}}>
                                  {getPlanPrice(plan).discounted === 0 ? 'Free' : `$${getPlanPrice(plan).discounted}`}
                                </span>
                              )}
                            </h3>
                            <p className="mb-0 price-period">{getPriceLabel(plan)}</p>
                          </div>
                          <ol>
                            {features.map((feature, i) => (
                              <li key={feature.name}>
                                {feature.enabled ? (
                                  <img src="/static/img/green-icon.png" className="green-icon" alt="yes" />
                                ) : (
                                  <img src="/static/img/red-icon.png" alt="no" />
                                )}
                                {featureDisplayNames[feature.name] || feature.name}
                              </li>
                            ))}
                          </ol>
                        </div>
                        <div className="plan-footer">
                          {plan.price > 0 ? (
                            isCurrent ? (
                              <button className="btn btn-gradient mw-100 w-100" disabled>Your Current Plan</button>
                            ) : planAction === 'upgrade' ? (
                              <button className="btn btn-success mw-100 w-100" onClick={() => handlePlanChange(plan)}>Upgrade</button>
                            ) : planAction === 'downgrade' ? (
                              <button className="btn btn-warning mw-100 w-100" onClick={() => handlePlanChange(plan)}>Downgrade</button>
                            ) : (
                              <button className="btn btn-gradient mw-100 w-100 mb-2" onClick={() => handleStripeCheckout(plan)}>
                                Pay with Card (Stripe)
                              </button>
                            )
                          ) : (
                            isCurrent ? (
                              <button className="btn btn-gradient mw-100 w-100" disabled>Your Current Plan</button>
                            ) : planAction === 'upgrade' ? (
                              <button className="btn btn-success mw-100 w-100" onClick={() => handlePlanChange(plan)}>Upgrade</button>
                            ) : planAction === 'downgrade' ? (
                              <button className="btn btn-warning mw-100 w-100" onClick={() => handlePlanChange(plan)}>Downgrade</button>
                            ) : (
                              <button className="btn btn-gradient mw-100 w-100 mb-2" onClick={() => handleCheckout(plan)}>
                                Choose Plan
                              </button>
                            )
                          )}
                        </div>
                      </li>
                    );
                  })}
                </ul>
                {message && (
                  <div className="alert alert-info mt-4 text-center">{message}</div>
                )}
              </div>
            </div>
          </div>
        </section>
      </main>
    </>
  );
};

export default SubscriptionPage;
