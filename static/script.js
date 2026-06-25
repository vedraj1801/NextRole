/* ============================================
   NextRole — Dreamy Interactive Experience
   Calm, smooth, magical animations & logic
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {

  // -------------------------------------------
  // 1. STARFIELD BACKGROUND (twinkling stars)
  // -------------------------------------------
  const canvas = document.getElementById('starfield');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    let stars = [];
    const STAR_COUNT = 120;

    function resizeCanvas() {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight * 3;
    }

    function createStars() {
      stars = [];
      for (let i = 0; i < STAR_COUNT; i++) {
        stars.push({
          x: Math.random() * canvas.width,
          y: Math.random() * canvas.height,
          radius: Math.random() * 1.5 + 0.3,
          opacity: Math.random() * 0.6 + 0.2,
          twinkleSpeed: Math.random() * 0.008 + 0.003,
          twinklePhase: Math.random() * Math.PI * 2,
        });
      }
    }

    function drawStars(time) {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      stars.forEach((star) => {
        const twinkle = Math.sin(time * star.twinkleSpeed + star.twinklePhase);
        const opacity = star.opacity + twinkle * 0.25;
        const hue = 240 + Math.random() * 40;

        ctx.beginPath();
        ctx.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
        ctx.fillStyle = `hsla(${hue}, 60%, 80%, ${Math.max(0.05, opacity)})`;
        ctx.fill();

        if (star.radius > 1) {
          ctx.beginPath();
          ctx.arc(star.x, star.y, star.radius * 3, 0, Math.PI * 2);
          ctx.fillStyle = `hsla(${hue}, 60%, 80%, ${Math.max(0.01, opacity * 0.1)})`;
          ctx.fill();
        }
      });
    }

    function animateStars(time) {
      drawStars(time);
      requestAnimationFrame(animateStars);
    }

    resizeCanvas();
    createStars();
    requestAnimationFrame(animateStars);

    window.addEventListener('resize', () => {
      resizeCanvas();
      createStars();
    });
  }


  // -------------------------------------------
  // 2. TYPING EFFECT (calm, slower pace)
  // -------------------------------------------
  const typedEl = document.getElementById('typed-text');
  if (typedEl) {
    const phrases = [
      'Next Role with AI',
      'Dream Career with AI',
      'Perfect Match with AI',
    ];
    let phraseIndex = 0;
    let charIndex = 0;
    let isDeleting = false;
    let typeSpeed = 100;

    function typeEffect() {
      const currentPhrase = phrases[phraseIndex];

      if (isDeleting) {
        typedEl.textContent = currentPhrase.substring(0, charIndex - 1);
        charIndex--;
        typeSpeed = 50;
      } else {
        typedEl.textContent = currentPhrase.substring(0, charIndex + 1);
        charIndex++;
        typeSpeed = 100;
      }

      if (!isDeleting && charIndex === currentPhrase.length) {
        typeSpeed = 3000;
        isDeleting = true;
      } else if (isDeleting && charIndex === 0) {
        isDeleting = false;
        phraseIndex = (phraseIndex + 1) % phrases.length;
        typeSpeed = 600;
      }

      setTimeout(typeEffect, typeSpeed);
    }

    typeEffect();
  }


  // -------------------------------------------
  // 3. SCROLL REVEAL ANIMATIONS
  // -------------------------------------------
  const observerOpts = {
    threshold: 0.12,
    rootMargin: '0px 0px -60px 0px',
  };

  const scrollObserver = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        const delay = entry.target.dataset.delay || 0;
        setTimeout(() => {
          entry.target.classList.add('visible');
        }, parseInt(delay));
        scrollObserver.unobserve(entry.target);
      }
    });
  }, observerOpts);

  document.querySelectorAll('.animate-on-scroll').forEach((el) => {
    scrollObserver.observe(el);
  });


  // -------------------------------------------
  // 4. NAVBAR SCROLL EFFECT
  // -------------------------------------------
  const navbar = document.getElementById('navbar');
  if (navbar && !navbar.classList.contains('scrolled')) {
    window.addEventListener('scroll', () => {
      navbar.classList.toggle('scrolled', window.scrollY > 50);
    }, { passive: true });
  }


  // -------------------------------------------
  // 5. MOBILE MENU
  // -------------------------------------------
  const mobileMenuBtn = document.getElementById('mobile-menu-btn');
  const mobileMenu = document.getElementById('mobile-menu');

  if (mobileMenuBtn && mobileMenu) {
    mobileMenuBtn.addEventListener('click', () => {
      mobileMenuBtn.classList.toggle('active');
      mobileMenu.classList.toggle('active');
      document.body.style.overflow = mobileMenu.classList.contains('active') ? 'hidden' : '';
    });

    mobileMenu.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => {
        mobileMenuBtn.classList.remove('active');
        mobileMenu.classList.remove('active');
        document.body.style.overflow = '';
      });
    });
  }


  // -------------------------------------------
  // 6. FILE UPLOAD (index page)
  // -------------------------------------------
  const uploadArea = document.getElementById('upload-area');
  const fileInput = document.getElementById('file-input');
  const fileInfo = document.getElementById('file-info');
  const fileName = document.getElementById('file-name');
  const fileSize = document.getElementById('file-size');
  const removeFileBtn = document.getElementById('remove-file');
  const analyzeBtn = document.getElementById('analyze-btn');
  const uploadForm = document.getElementById('upload-form');

  if (uploadArea && fileInput) {
    uploadArea.addEventListener('click', () => fileInput.click());

    uploadArea.addEventListener('dragover', (e) => {
      e.preventDefault();
      uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
      uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
      e.preventDefault();
      uploadArea.classList.remove('drag-over');
      if (e.dataTransfer.files.length > 0) {
        handleFileSelection(e.dataTransfer.files[0]);
      }
    });

    fileInput.addEventListener('change', (e) => {
      if (e.target.files.length > 0) {
        handleFileSelection(e.target.files[0]);
      }
    });

    function handleFileSelection(file) {
      if (file.type !== 'application/pdf') {
        showNotification('Please upload a PDF file only.', 'error');
        return;
      }
      if (file.size > 10 * 1024 * 1024) {
        showNotification('File size must be under 10MB.', 'error');
        return;
      }

      // Set the file on the input for form submission
      const dt = new DataTransfer();
      dt.items.add(file);
      fileInput.files = dt.files;

      fileName.textContent = file.name;
      fileSize.textContent = formatFileSize(file.size);

      uploadArea.classList.add('hidden');
      fileInfo.classList.remove('hidden');
      analyzeBtn.classList.remove('hidden');
    }

    function formatFileSize(bytes) {
      if (bytes < 1024) return bytes + ' B';
      if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
      return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
    }

    if (removeFileBtn) {
      removeFileBtn.addEventListener('click', () => {
        fileInput.value = '';
        fileInfo.classList.add('hidden');
        analyzeBtn.classList.add('hidden');
        uploadArea.classList.remove('hidden');
      });
    }
  }


  // -------------------------------------------
  // 7. PROCESSING OVERLAY (before form submit)
  // -------------------------------------------
  if (uploadForm) {
    uploadForm.addEventListener('submit', (e) => {
      if (!fileInput || !fileInput.files || fileInput.files.length === 0) {
        e.preventDefault();
        showNotification('Please select a PDF resume first.', 'error');
        return;
      }

      // Show processing overlay
      const overlay = document.getElementById('processing-overlay');
      if (overlay) {
        overlay.classList.remove('hidden');
        document.body.style.overflow = 'hidden';
        animateProcessingSteps();
      }
      // Form will submit normally and redirect
    });
  }

  function animateProcessingSteps() {
    const steps = [
      document.getElementById('p-step-1'),
      document.getElementById('p-step-2'),
      document.getElementById('p-step-3'),
      document.getElementById('p-step-4'),
    ];

    if (!steps[0]) return;

    steps.forEach((s) => { if (s) s.classList.remove('active', 'done'); });
    steps[0].classList.add('active');

    const delays = [1200, 1500, 1400, 1000];
    let currentStep = 0;

    function nextStep() {
      if (currentStep < steps.length - 1) {
        steps[currentStep].classList.remove('active');
        steps[currentStep].classList.add('done');
        currentStep++;
        steps[currentStep].classList.add('active');
        setTimeout(nextStep, delays[currentStep]);
      } else {
        steps[currentStep].classList.remove('active');
        steps[currentStep].classList.add('done');
      }
    }

    setTimeout(nextStep, delays[0]);
  }


  // -------------------------------------------
  // 8. RESULTS PAGE — Score Animation
  // -------------------------------------------
  const scoreNumber = document.getElementById('score-number');
  const scoreRingFill = document.querySelector('.score-ring-fill');

  if (scoreNumber && scoreRingFill) {
    const targetScore = parseInt(scoreNumber.dataset.target) || 0;
    const circumference = 2 * Math.PI * 68; // r=68
    const offset = circumference - (targetScore / 100) * circumference;

    // Animate ring
    setTimeout(() => {
      scoreRingFill.style.strokeDashoffset = offset;
    }, 300);

    // Animate counter
    const duration = 2000;
    const startTime = performance.now();

    function easeOutQuart(t) {
      return 1 - Math.pow(1 - t, 4);
    }

    function updateCounter(now) {
      const elapsed = now - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const current = Math.floor(easeOutQuart(progress) * targetScore);
      scoreNumber.textContent = current;

      if (progress < 1) {
        requestAnimationFrame(updateCounter);
      } else {
        scoreNumber.textContent = targetScore;
      }
    }

    setTimeout(() => {
      requestAnimationFrame(updateCounter);
    }, 500);
  }

  // Animate mini bars on results page
  document.querySelectorAll('.mini-bar-fill').forEach((bar) => {
    const fill = bar.dataset.fill || 0;
    bar.style.setProperty('--fill', fill);
    setTimeout(() => {
      bar.classList.add('animate');
    }, 800);
  });


  // -------------------------------------------
  // 9. SMOOTH SCROLL
  // -------------------------------------------
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener('click', function (e) {
      e.preventDefault();
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        const navHeight = navbar ? navbar.offsetHeight : 0;
        const targetPos = target.getBoundingClientRect().top + window.scrollY - navHeight;
        window.scrollTo({ top: targetPos, behavior: 'smooth' });
      }
    });
  });


  // -------------------------------------------
  // 10. DREAMY MOUSE PARALLAX (soft, slow)
  // -------------------------------------------
  let mouseX = 0.5;
  let mouseY = 0.5;
  let currentX = 0.5;
  let currentY = 0.5;

  window.addEventListener('mousemove', (e) => {
    mouseX = e.clientX / window.innerWidth;
    mouseY = e.clientY / window.innerHeight;
  }, { passive: true });

  function smoothParallax() {
    currentX += (mouseX - currentX) * 0.02;
    currentY += (mouseY - currentY) * 0.02;

    const offsetX = (currentX - 0.5) * 2;
    const offsetY = (currentY - 0.5) * 2;

    document.querySelectorAll('.dream-orb').forEach((orb, i) => {
      const speed = (i + 1) * 6;
      orb.style.transform = `translate(${offsetX * speed}px, ${offsetY * speed}px)`;
    });

    requestAnimationFrame(smoothParallax);
  }

  smoothParallax();


  // -------------------------------------------
  // 11. NOTIFICATION
  // -------------------------------------------
  function showNotification(message, type = 'info') {
    const existing = document.querySelector('.notification');
    if (existing) existing.remove();

    const notif = document.createElement('div');
    notif.className = 'notification';
    notif.textContent = message;

    Object.assign(notif.style, {
      position: 'fixed',
      top: '90px',
      left: '50%',
      transform: 'translateX(-50%) translateY(-12px)',
      padding: '14px 28px',
      borderRadius: '14px',
      fontSize: '0.88rem',
      fontWeight: '500',
      zIndex: '3000',
      opacity: '0',
      transition: 'all 0.5s cubic-bezier(0.16, 1, 0.3, 1)',
      backdropFilter: 'blur(20px)',
      WebkitBackdropFilter: 'blur(20px)',
      border: '1px solid',
      fontFamily: 'var(--font-primary)',
    });

    if (type === 'error') {
      notif.style.background = 'rgba(244, 114, 182, 0.1)';
      notif.style.color = '#f472b6';
      notif.style.borderColor = 'rgba(244, 114, 182, 0.2)';
    } else {
      notif.style.background = 'rgba(167, 139, 250, 0.1)';
      notif.style.color = '#a78bfa';
      notif.style.borderColor = 'rgba(167, 139, 250, 0.2)';
    }

    document.body.appendChild(notif);

    requestAnimationFrame(() => {
      notif.style.opacity = '1';
      notif.style.transform = 'translateX(-50%) translateY(0)';
    });

    setTimeout(() => {
      notif.style.opacity = '0';
      notif.style.transform = 'translateX(-50%) translateY(-12px)';
      setTimeout(() => notif.remove(), 500);
    }, 3500);
  }

});
