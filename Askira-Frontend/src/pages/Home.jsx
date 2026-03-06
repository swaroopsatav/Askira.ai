import { useEffect, useRef  } from 'react';
import Header from '../components/Header';
import { gsap } from 'gsap';
import { Link } from 'react-router-dom';

function Home() {
  const personImgRef = useRef(null);
  useEffect(() => {
    // Dropdown on hover
    const dropdowns = document.querySelectorAll('.nav-item.dropdown');
    dropdowns.forEach(dropdown => {
      const isDesktop = () => window.innerWidth >= 1080;
      dropdown.addEventListener('mouseenter', function () {
        if (isDesktop()) {
          dropdown.classList.add('dropdown-hover');
        }
      });
      dropdown.addEventListener('mouseleave', function () {
        if (isDesktop()) {
          dropdown.classList.remove('dropdown-hover');
        }
      });
      window.addEventListener('resize', function () {
        if (!isDesktop()) {
          dropdown.classList.remove('dropdown-hover');
        }
      });
    });
    // Hide/show header on scroll
    const header = document.querySelector('#masthead');
    const onScroll = () => {
      if (window.scrollY > 150) {
        header && header.classList.add('scrolled');
      } else {
        header && header.classList.remove('scrolled');
      }
    };
    window.addEventListener('scroll', onScroll);
    // Wait for person image to load before animation
    const personImg = personImgRef.current;
    if (personImg && personImg.complete) {
      startAnimation();
    } else {
      personImg.onload = () => startAnimation();
    }

    function startAnimation() {
      const tl = gsap.timeline();
      tl.from(personImg, {
        y: 100,
        opacity: 0,
        duration: 1.5,
        ease: 'power3.out',
      }).to(['.boxleft', '.boxright'], {
        opacity: 1,
        y: 100,
        duration: 1,
        stagger: 0.3,
        ease: 'power2.out',
      }, '-=0.5');
    }

    return () => {
      window.removeEventListener('scroll', onScroll);
    };
  }, []);

  return (
    <>        
      <main id="pagemain">
        <section id="homesection">
          <div className="container d-flex h-100">
            <div className="d-flex flex-column gap-5 justify-content-between w-100">
              <div className="w-100 mt-5">
                <div className="row justify-content-center"><div className="col-12 col-md-10 col-lg-8 col-xl-12 col-xxl-6 text-center"><h1 className="text-center">Find the Perfect Solution with Smart AI Technology</h1><p className="text-center">Experience Unparalleled Speed and Accuracy in Finding Solutions</p><Link to="/register" className="btn btn-gradient">Get Started</Link></div></div>
              </div>
              <div className="w-100 position-relative bg-round">
                <div className="d-flex position-relative justify-content-center person-main">
                  <img ref={personImgRef} src="/img/person1.png" className="person-img" alt="Person" />
                </div>
                <div className="boxleft position-absolute d-flex flex-column gap-4 align-items-start"><img src="/img/ai.png" alt="AI" /><div className="d-flex flex-column gap-2"><h4 className="mb-0">AI Technology</h4><p className="mb-0">Become an AI Innovator!</p></div></div>
                <div className="boxright position-absolute d-flex flex-column gap-4 align-items-start"><img src="/img/users.png" alt="Users" /><div className="d-flex flex-column gap-2"><h4 className="mb-0">500+</h4><p className="mb-0">Registered Users</p></div></div>
              </div>
            </div>
          </div>
        </section>
      </main>
    </>
  );
}

export default Home;