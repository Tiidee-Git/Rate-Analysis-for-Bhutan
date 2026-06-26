// Smooth scroll and active nav link
document.addEventListener('DOMContentLoaded', function() {
    const navLinks = document.querySelectorAll('.nav-links a[href^="#"]');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                targetElement.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });
});

// Highlight active nav link on scroll
window.addEventListener('scroll', function() {
    const navLinks = document.querySelectorAll('.nav-links a[href^="#"]');
    let current = '';
    
    const sections = document.querySelectorAll('section[id]');
    sections.forEach(section => {
        const sectionTop = section.offsetTop;
        const sectionHeight = section.clientHeight;
        if (pageYOffset >= sectionTop - 200) {
            current = section.getAttribute('id');
        }
    });
    
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href').slice(1) === current) {
            link.classList.add('active');
        }
    });
});

// Add active class styling in CSS
const style = document.createElement('style');
style.textContent = `
    .nav-links a.active {
        color: var(--primary-color);
        border-bottom: 2px solid var(--primary-color);
        padding-bottom: 5px;
    }
`;
document.head.appendChild(style);

// Intersection Observer for fade-in animations
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver(function(entries) {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.animation = 'fadeIn 0.6s ease-out forwards';
            observer.unobserve(entry.target);
        }
    });
}, observerOptions);

// Observe all cards
document.querySelectorAll('.feature-card, .tech-category, .doc-card, .stat-card, .api-card').forEach(el => {
    el.style.opacity = '0';
    observer.observe(el);
});

// Copy code to clipboard
function setupCodeCopyButtons() {
    const codeBlocks = document.querySelectorAll('pre');
    
    codeBlocks.forEach(block => {
        const copyButton = document.createElement('button');
        copyButton.className = 'copy-btn';
        copyButton.textContent = 'Copy';
        copyButton.style.cssText = `
            position: absolute;
            top: 5px;
            right: 5px;
            padding: 5px 10px;
            background-color: var(--primary-color);
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 0.85rem;
            z-index: 10;
        `;
        
        block.parentElement.style.position = 'relative';
        block.parentElement.appendChild(copyButton);
        
        copyButton.addEventListener('click', function() {
            const code = block.textContent;
            navigator.clipboard.writeText(code).then(() => {
                const originalText = copyButton.textContent;
                copyButton.textContent = 'Copied!';
                setTimeout(() => {
                    copyButton.textContent = originalText;
                }, 2000);
            });
        });
    });
}

setupCodeCopyButtons();

// Mobile menu toggle (if needed in future)
function setupMobileMenu() {
    const menuButton = document.querySelector('.menu-toggle');
    const navLinks = document.querySelector('.nav-links');
    
    if (menuButton) {
        menuButton.addEventListener('click', function() {
            navLinks.classList.toggle('active');
            menuButton.classList.toggle('active');
        });
    }
}

setupMobileMenu();

// Analytics and tracking (optional)
function trackPageView() {
    if (typeof gtag !== 'undefined') {
        gtag('config', 'GA_MEASUREMENT_ID', {
            'page_path': window.location.pathname
        });
    }
}

// Lazy load images
function setupLazyLoading() {
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.add('loaded');
                    observer.unobserve(img);
                }
            });
        });
        
        document.querySelectorAll('img[data-src]').forEach(img => {
            imageObserver.observe(img);
        });
    }
}

setupLazyLoading();

// Add smooth scroll behavior polyfill for older browsers
if (!('scrollBehavior' in document.documentElement.style)) {
    console.log('Adding scrollBehavior polyfill');
}

// Track button clicks for analytics
document.querySelectorAll('a.btn').forEach(button => {
    button.addEventListener('click', function() {
        const target = this.getAttribute('href');
        if (typeof gtag !== 'undefined') {
            gtag('event', 'button_click', {
                'button_text': this.textContent,
                'button_target': target
            });
        }
    });
});

// Console welcome message
console.log('%c🏔️ Welcome to Bhutan Rate Analysis System', 'font-size: 20px; color: #0066cc; font-weight: bold;');
console.log('%cVisit https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan', 'font-size: 14px; color: #00b4d8;');
console.log('%cMade with ❤️ for Bhutan\'s Construction Industry', 'font-size: 12px; color: #f77f00;');
