import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import './Navbar.css';

const Navbar = () => {
  const [offcanvasOpen, setOffcanvasOpen] = useState(false);

  const handleToggle = () => setOffcanvasOpen(!offcanvasOpen);
  const handleClose = () => setOffcanvasOpen(false);

  return (
    <header id="masthead" className="fixed-top">
      <nav className="navbar navbar-expand-lg bg-body-tertiary pt-0 pb-0 border border-start-0 border-end-0 border-top-0">
        <div className="container">
          <button
            className="nav-btn d-flex d-md-flex d-lg-none btn btn-link p-0 border-0 bg-transparent"
            onClick={handleToggle}
            aria-label="Open menu"
            style={{ boxShadow: 'none' }}
          >
            <img src="/img/nav-btn.png" alt="Menu" />
          </button>

          <Link className="navbar-brand pt-3 pb-3 m-0" to="/">
            <img src="/img/brand.png" alt="Brand" />
          </Link>

          <Link to="/login" className="d-flex d-md-flex d-lg-none">
            <img src="/img/signin.png" alt="Sign In" />
          </Link>

          <div className="collapse navbar-collapse" id="navbarNavDropdown">
            <ul className="navbar-nav ms-auto">
              <li className="nav-item">
                <Link className="nav-link" to="/register">Try For Free</Link>
              </li>
              <li className="nav-item">
                <a className="nav-link" href="features">Features</a>
              </li>
              <li className="nav-item">
                <a className="nav-link" href="plans">Subscription Plans</a>
              </li>
              <li className="nav-item">
                <a className="nav-link" href="community">Community</a>
              </li>
              <li className="nav-item">
                <a className="nav-link" href="support">Support</a>
              </li>
            </ul>
          </div>
          <Link to="/login" className="btn btn-gradient d-none d-md-none d-lg-flex">Sign In</Link>
        </div>
      </nav>
      {/* Offcanvas menu */}
      <div
        className={`offcanvas offcanvas-start${offcanvasOpen ? ' show' : ''}`}
        tabIndex="-1"
        id="offcanvasMenu"
        style={{ visibility: offcanvasOpen ? 'visible' : 'hidden' }}
      >
        <div className="offcanvas-header">
          <Link className="navbar-brand" to="/" onClick={handleClose}>
            <img src="/img/brand.png" alt="Brand" />
          </Link>
          <button type="button" className="btn-close text-reset" onClick={handleClose} aria-label="Close"></button>
        </div>
        <div className="offcanvas-body">
          <ul className="nav flex-column">
            <li className="nav-item">
              <Link className="nav-link" to="/register" onClick={handleClose}>Try For Free</Link>
            </li>
            <li className="nav-item">
              <a className="nav-link" href="features" onClick={handleClose}>Features</a>
            </li>
            <li className="nav-item">
              <a className="nav-link" href="plans" onClick={handleClose}>Subscription Plans</a>
            </li>
            <li className="nav-item">
              <a className="nav-link" href="community" onClick={handleClose}>Community</a>
            </li>
            <li className="nav-item">
              <a className="nav-link" href="support" onClick={handleClose}>Support</a>
            </li>
          </ul>
        </div>
        <div className="offcanvas-footer p-3">
          <Link to="/login" className="btn btn-gradient mw-100 w-100" onClick={handleClose}>Sign In</Link>
        </div>
      </div>
      {/* Overlay for offcanvas */}
      {offcanvasOpen && <div className="offcanvas-backdrop fade show" onClick={handleClose} />}
    </header>
  );
};

export default Navbar; 