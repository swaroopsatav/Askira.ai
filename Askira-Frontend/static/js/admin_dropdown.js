// Initialize dropdown submenus
document.addEventListener('DOMContentLoaded', function() {
    // Prevent clicks on dropdown items with submenus from closing the main dropdown
    document.querySelectorAll('.dropdown-item-submenu > .dropdown-item').forEach(function(element) {
        element.addEventListener('click', function(e) {
            e.stopPropagation();
        });
    });
    
    // Handle touch devices - first tap opens submenu, second tap follows the link
    document.querySelectorAll('.dropdown-item-submenu > .dropdown-item').forEach(function(element) {
        let tapped = false;
        
        element.addEventListener('touchstart', function(e) {
            if (!tapped) {
                tapped = true;
                setTimeout(function() { tapped = false; }, 300);
                e.preventDefault();
                
                // Hide any other open submenus
                document.querySelectorAll('.dropdown-submenu').forEach(function(submenu) {
                    submenu.style.display = 'none';
                });
                
                // Show this submenu
                const submenu = element.nextElementSibling;
                if (submenu && submenu.classList.contains('dropdown-submenu')) {
                    submenu.style.display = 'block';
                }
            }
        });
    });
});