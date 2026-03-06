import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import Sidebar from './Sidebar';
import './Header.css';

function Header() {
  const { currentUser, logout } = useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    logout()
      .then(() => (window.location.href = '/login'))
      .catch(() => (window.location.href = '/login'));
  };

  useEffect(() => {
    // Handle scroll behavior for header
    const handleScroll = () => {
      const header = document.querySelector('#masthead');
      if (header) {
        if (window.scrollY > 150) {
          header.classList.add('scrolled');
        } else {
          header.classList.remove('scrolled');
        }
      }
    };

    window.addEventListener('scroll', handleScroll);

    // Cleanup event listener on component unmount
    return () => {
      window.removeEventListener('scroll', handleScroll);
    };
  }, []);

  console.log(currentUser);
  return (
    <>
      {/* Sidebar Overlay */}
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <header id="masthead" className="fixed-top">
        <nav className="navbar navbar-expand-lg bg-body-tertiary pt-0 pb-0 border border-start-0 border-end-0 border-top-0" aria-label="Main navigation">
          <div className="container">
            <button 
              onClick={() => setSidebarOpen(true)} 
              className="nav-btn d-flex d-md-flex d-lg-none btn btn-link p-0 border-0" 
              aria-label="Open sidebar menu"
              aria-expanded={sidebarOpen}
            >
              <img src="/img/nav-btn.png" alt="Navigation" />
            </button>

            <Link to="/" className="navbar-brand pt-3 pb-3 m-0" aria-label="Askira Home">
              <img src="/img/brand.png" alt="Askira" />
            </Link>

            <div className="d-none d-lg-block" id="navbarNavDropdown">
              <ul className="navbar-nav ms-auto">
                {!currentUser ? (
                  <>
                    <li className="nav-item">
                      <Link to="/register" className="nav-link">Try For Free</Link>
                    </li>
                    <li className="nav-item">
                      <Link to="/features" className="nav-link">Features</Link>
                    </li>
                    <li className="nav-item">
                      <Link to="/subscription" className="nav-link">Subscription Plans</Link>
                    </li>
                  </>
                ) : (
                  <>
                    <li className="nav-item">
                      <Link to="/" className="nav-link">Home</Link>
                    </li>
                    <li className="nav-item">
                      <Link to="/progress/dashboard" className="nav-link">Progress Tracking</Link>
                    </li>
                    <li className="nav-item">
                      <Link to="/subscription" className="nav-link">Manage Subscriptions</Link>
                    </li>
                    <li className="nav-item dropdown">
                      <a className="nav-link dropdown-toggle" href="#" id="aiChatDropdown" role="button" data-bs-toggle="dropdown" aria-expanded="false">
                        AI Chat Tool
                      </a>
                      <ul className="dropdown-menu" aria-labelledby="aiChatDropdown">
                        <li><Link to="/gemini-chat" className="dropdown-item">Gemini AI</Link></li>
                        <li><Link to="/ai-chat" className="dropdown-item">OpenAI</Link></li>
                      </ul>
                    </li>
                    <li className="nav-item">
                      <Link to="/forum" className="nav-link">Community</Link>
                    </li>
                    <li className="nav-item">
                      <Link to="/dashboard" className="nav-link">User Dashboard</Link>
                    </li>
                    {currentUser.role === 'student' && (
                      <li className="nav-item">
                        <Link to="/student" className="nav-link bg-light">Student Section</Link>
                      </li>
                    )}
                  </>
                )}
              </ul>
            </div>
            <div className="flex items-center space-x-4">
              {!currentUser ? (
                <Link to="/login" className="btn btn-gradient mw-100 w-100">Sign In</Link>
              ) : (
                <button onClick={handleLogout} className="btn btn-gradient mw-100 w-100">
                  Logout
                </button>
              )}
            </div>
          </div>
        </nav>

        {/* Offcanvas menu */}
        <div className={`offcanvas offcanvas-start${sidebarOpen ? ' show' : ''}`} tabIndex="-1" style={{visibility: sidebarOpen ? 'visible' : 'hidden'}}>
          <div className="offcanvas-header">
            <Link to="/" className="navbar-brand">
              <img src="/img/brand.png" alt="Askira" />
            </Link>
            <button 
              type="button" 
              className="btn-close text-reset" 
              onClick={() => setSidebarOpen(false)}
              aria-label="Close menu"
            ></button>
          </div>
          <div className="offcanvas-body">
            <ul className="nav flex-column">
              {!currentUser ? (
                <>
                  <li className="nav-item">
                    <Link to="/register" className="nav-link">Try For Free</Link>
                  </li>
                  <li className="nav-item">
                    <Link to="/features" className="nav-link">Features</Link>
                  </li>
                  <li className="nav-item">
                    <Link to="/subscription" className="nav-link">Subscription Plans</Link>
                  </li>
                </>
              ) : (
                <>
                  <li className="nav-item">
                    <Link to="/" className="nav-link">Home</Link>
                  </li>
                  <li className="nav-item">
                    <Link to="/progress/dashboard" className="nav-link">Progress Tracking</Link>
                  </li>
                  <li className="nav-item">
                    <Link to="/subscription" className="nav-link">Manage Subscriptions</Link>
                  </li>
                  <li className="nav-item dropdown">
                    <a className="nav-link dropdown-toggle" href="#" id="mobileAiChatDropdown" role="button" data-bs-toggle="dropdown" aria-expanded="false">
                      AI Chat Tool
                    </a>
                    <ul className="dropdown-menu" aria-labelledby="mobileAiChatDropdown">
                      <li><Link to="/gemini-chat" className="dropdown-item">Gemini AI</Link></li>
                      <li><Link to="/openai-chat" className="dropdown-item">OpenAI</Link></li>
                    </ul>
                  </li>
                  <li className="nav-item">
                    <Link to="/forum" className="nav-link">Community</Link>
                  </li>
                  <li className="nav-item">
                    <Link to="/dashboard" className="nav-link">User Dashboard</Link>
                  </li>
                  <li className="nav-item">
                    <Link to="/profile" className="nav-link">Profile</Link>
                  </li>
                  {currentUser.role === 'student' && (
                    <li className="nav-item">
                      <Link to="/student" className="nav-link bg-light">Student Section</Link>
                    </li>
                  )}
                </>
              )}
            </ul>
          </div>
          <div className="offcanvas-footer p-3">
            {!currentUser ? (
              <Link to="/login" className="btn btn-gradient mw-100 w-100">Sign In</Link>
            ) : (
              <button onClick={handleLogout} className="btn btn-gradient mw-100 w-100">
                Logout
              </button>
            )}
          </div>
        </div>
      </header>
    </>
  );
}

export default Header;
