import React, { useEffect } from "react";
// import "bootstrap/dist/css/bootstrap.min.css";
// import "@fortawesome/fontawesome-free/css/all.min.css";

function App() {
    useEffect(() => {
        const header = document.querySelector('#masthead');
    
        const handleScroll = () => {
            if (window.scrollY > 150) {
                header?.classList.add('scrolled');
            } else {
                header?.classList.remove('scrolled');
            }
        };
    
        window.addEventListener('scroll', handleScroll);
    
        // Dropdown on hover
        const dropdowns = document.querySelectorAll('.nav-item.dropdown');
    
        const isDesktop = () => window.innerWidth >= 1080;
    
        const handleMouseEnter = (dropdown) => {
            if (isDesktop()) dropdown.classList.add('dropdown-hover');
        };
    
        const handleMouseLeave = (dropdown) => {
            if (isDesktop()) dropdown.classList.remove('dropdown-hover');
        };
    
        dropdowns.forEach(dropdown => {
            const mouseEnterHandler = () => handleMouseEnter(dropdown);
            const mouseLeaveHandler = () => handleMouseLeave(dropdown);
    
            dropdown.addEventListener('mouseenter', mouseEnterHandler);
            dropdown.addEventListener('mouseleave', mouseLeaveHandler);
    
            window.addEventListener('resize', () => {
                if (!isDesktop()) dropdown.classList.remove('dropdown-hover');
            });
        });
    
        // Plans list item active toggle
        const listItems = document.querySelectorAll('.plans-main li');
        const listItemClickHandlers = [];
    
        listItems.forEach((item) => {
            const handler = function () {
                listItems.forEach(li => li.classList.remove('active'));
                this.classList.add('active');
            };
            listItemClickHandlers.push(handler);
            item.addEventListener('click', handler);
        });
    
        // Billing switch toggle
        const switchToggle = document.getElementById('billingSwitch');
        const handleBillingToggle = function () {
            const isYearly = this.checked;
            document.querySelectorAll('.plans-titles').forEach(plan => {
                const monthly = plan.querySelector('.monthly-price');
                const yearly = plan.querySelector('.yearly-price');
                const period = plan.querySelector('.price-period');
    
                if (isYearly) {
                    monthly?.classList.add('d-none');
                    yearly?.classList.remove('d-none');
                    if (period) period.textContent = 'Per Year';
                } else {
                    monthly?.classList.remove('d-none');
                    yearly?.classList.add('d-none');
                    if (period) period.textContent = 'Per Month';
                }
            });
        };
    
        if (switchToggle) {
            switchToggle.addEventListener('change', handleBillingToggle);
        }
    
        // GSAP animation
        import('gsap/dist/gsap.min.js').then(({ gsap }) => {
            gsap.from("#features-cards", {
                opacity: 1,
                y: 40,
                duration: 1,
                ease: "power2.out"
            });
        });
    
        // Cleanup
        return () => {
            window.removeEventListener('scroll', handleScroll);
            listItems.forEach((item, idx) => {
                item.removeEventListener('click', listItemClickHandlers[idx]);
            });
            if (switchToggle) {
                switchToggle.removeEventListener('change', handleBillingToggle);
            }
        };
    }, []);
    

    return (
        <div>
            <main id="pagemain">
                <section id="subscriptionsections">
                    <div className="container pt-5 pb-5">
                        <div className="row justify-content-center">
                            <div className="col-12 col-md-12 col-lg-9">
                                <h5 className="page-titles">Features</h5>
                                <div className="d-flex justify-content-between align-items-start mb-5 mb-md-5 gap-4 flex-column flex-md-row align-items-md-center">
                                    <h1 className="font-45 mb-0">
                                        AI-Powered Learning for<br />
                                        the Next Generation
                                    </h1>
                                </div>
                                <div className="row align-items-center mb-5" id="features-contents">
                                    <div className="col-12 col-md-5 col-lg-4 mb-4 mb-md-0 d-flex align-items-center">
                                        <div className="w-100 features-img">
                                            <img src="img/feature1.jpg" alt="Feature 1" />
                                        </div>
                                    </div>
                                    <div className="col-12 col-md-7 col-lg-8 d-flex align-items-center flex-column">
                                        <div className="ps-0 ps-md-0 ps-lg-5">
                                            <p>Lorem ipsum dolor sit amet. A suscipit cupiditate At quibusdam rerum ut eaque magni aut assumenda soluta et esse quibusdam ab voluptatum totam et vitae natus. Sed tenetur veritatis aut neque impedit est quasi dolorem eum ratione velit.</p>
                                            <p>Ut enim incidunt ut tenetur molestias qui sequi culpa sit ratione officiis. Et temporibus galisum aut ullam nemo ut molestiae provident aut fugit voluptatem et officiis nemo sed autem minima. Est minima illo qui internos nobis At fuga quibusdam et consequatur eveniet in velit itaque.</p>
                                        </div>
                                    </div>
                                </div>
                                <div className="row mb-5 pt-0 pt-lg-5" id="features-cards">
                                    <div className="col-12 col-md-6 col-lg-6 mb-4 mb-md-0 d-flex align-items-stretch">
                                        <div className="card w-100 p-4 me-0 me-md-0 me-lg-3 rounded-2xl shadow">
                                            <div className="mb-4 d-flex flex-column align-items-center gap-4">
                                                <img src="img/owl.png" alt="Owl Icon" />
                                                <h5>AI Chat Assistant </h5>
                                            </div>
                                            <ol>
                                                <li><img src="img/green-icon.png" alt="" /> AI-driven assistance for study techniques, focus-building, and time management.</li>
                                                <li><img src="img/green-icon.png" alt="" /> Smart questioning approach to enhance critical thinking.</li>
                                                <li><img src="img/green-icon.png" alt="" /> Step-by-step homework guidance without direct answers.</li>
                                                <li><img src="img/green-icon.png" alt="" /> Motivational support and mindfulness exercises.</li>
                                            </ol>
                                        </div>
                                    </div>
                                    <div className="col-12 col-md-6 col-lg-6 d-flex align-items-stretch">
                                        <div className="card w-100 p-4 m-0 ms-md-0 ms-lg-3 rounded-2xl shadow">
                                            <div className="mb-4 d-flex flex-column align-items-center gap-4">
                                                <img src="img/img1.png" alt="Tracking Icon" />
                                                <h5>Personalized Progress Tracking</h5>
                                            </div>
                                            <ol>
                                                <li><img src="img/green-icon.png" alt="" /> Daily and weekly reports.</li>
                                                <li><img src="img/green-icon.png" alt="" /> Study challenges completion tracking.</li>
                                                <li><img src="img/green-icon.png" alt="" /> Users will be able to download the study history as a form of pdf, or word doc.</li>
                                                <li><img src="img/green-icon.png" alt="" /> The doc should be downloaded within app or can be sent to email address of the user.</li>
                                            </ol>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </section>
            </main>
        </div>
    );
}

export default App;
