/* ============================================
   NextRole — Premium SPA Experience
   Pure B&W. Smooth animations. AJAX analysis.
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {

  const isSPA = !!document.getElementById('upload-area');

  // ============================================
  // 1. PARTICLE CANVAS (monochrome, offscreen buffer)
  // ============================================
  const canvas = document.getElementById('particle-canvas');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    const offscreen = document.createElement('canvas');
    const offCtx = offscreen.getContext('2d');
    let particles = [];
    const COUNT = 70;
    let rafId = null;

    function resize() {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
      offscreen.width = canvas.width;
      offscreen.height = canvas.height;
    }

    function init() {
      particles = [];
      for (let i = 0; i < COUNT; i++) {
        particles.push({
          x: Math.random() * canvas.width,
          y: Math.random() * canvas.height,
          r: Math.random() * 1.4 + 0.3,
          dx: (Math.random() - 0.5) * 0.25,
          dy: (Math.random() - 0.5) * 0.25,
          o: Math.random() * 0.35 + 0.08,
        });
      }
    }

    function draw() {
      offCtx.clearRect(0, 0, offscreen.width, offscreen.height);
      for (let i = 0; i < particles.length; i++) {
        const p = particles[i];
        offCtx.beginPath();
        offCtx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        offCtx.fillStyle = `rgba(255,255,255,${p.o})`;
        offCtx.fill();
        p.x += p.dx;
        p.y += p.dy;
        if (p.x < 0 || p.x > offscreen.width) p.dx *= -1;
        if (p.y < 0 || p.y > offscreen.height) p.dy *= -1;
      }
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(offscreen, 0, 0);
      rafId = requestAnimationFrame(draw);
    }

    resize();
    init();
    draw();

    let resizeTimer;
    window.addEventListener('resize', () => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => { resize(); init(); }, 150);
    });

    // Pause when not visible
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        cancelAnimationFrame(rafId);
        rafId = null;
      } else if (!rafId) {
        draw();
      }
    });
  }


  // ============================================
  // 1b. STARFIELD CANVAS — dreamy background
  // ============================================
  const starfieldCanvas = document.getElementById('starfield');
  if (starfieldCanvas) {
    const sCtx = starfieldCanvas.getContext('2d');
    let stars = [];
    const STAR_COUNT = 80;
    let starRaf = null;
    let starLastTime = 0;

    function resizeStarfield() {
      starfieldCanvas.width = window.innerWidth;
      starfieldCanvas.height = window.innerHeight;
    }

    function initStars() {
      stars = [];
      for (let i = 0; i < STAR_COUNT; i++) {
        stars.push({
          x: Math.random() * starfieldCanvas.width,
          y: Math.random() * starfieldCanvas.height,
          r: Math.random() * 1.2 + 0.2,
          o: Math.random() * 0.5 + 0.1,
          speed: Math.random() * 0.15 + 0.02,
          phase: Math.random() * Math.PI * 2,
        });
      }
    }

    function drawStars(time) {
      if (starLastTime === 0) starLastTime = time;
      const delta = time - starLastTime;
      starLastTime = time;
      sCtx.clearRect(0, 0, starfieldCanvas.width, starfieldCanvas.height);
      for (let i = 0; i < stars.length; i++) {
        const s = stars[i];
        const twinkle = Math.sin(time * 0.001 * s.speed + s.phase) * 0.3 + 0.7;
        sCtx.beginPath();
        sCtx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        sCtx.fillStyle = `rgba(255,255,255,${s.o * twinkle})`;
        sCtx.fill();
      }
      starRaf = requestAnimationFrame(drawStars);
    }

    resizeStarfield();
    initStars();
    starRaf = requestAnimationFrame(drawStars);

    let sfResizeTimer;
    window.addEventListener('resize', () => {
      clearTimeout(sfResizeTimer);
      sfResizeTimer = setTimeout(() => { resizeStarfield(); initStars(); }, 150);
    });

    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        cancelAnimationFrame(starRaf);
        starRaf = null;
      } else if (!starRaf) {
        starLastTime = 0;
        starRaf = requestAnimationFrame(drawStars);
      }
    });
  }


  // ============================================
  // 1c. ANIMATE-ON-SCROLL — class-based reveal
  // ============================================
  const animateOnScrollObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const delay = entry.target.getAttribute('data-delay') || 0;
        setTimeout(() => {
          entry.target.classList.add('visible');
        }, parseInt(delay));
        animateOnScrollObserver.unobserve(entry.target);
      }
    });
  }, {
    threshold: 0.06,
    rootMargin: '0px 0px -30px 0px',
  });

  document.querySelectorAll('.animate-on-scroll').forEach(el => {
    animateOnScrollObserver.observe(el);
  });


  // ============================================
  // 1d. RESULT PAGE — score ring + mini-bar fill
  // ============================================
  const scoreRingFill = document.querySelector('.score-ring-fill');
  if (scoreRingFill) {
    const scoreTarget = parseInt(scoreRingFill.getAttribute('data-score')) || 0;
    const circumference = 2 * Math.PI * 68;
    scoreRingFill.style.strokeDasharray = circumference;
    scoreRingFill.style.strokeDashoffset = circumference;

    setTimeout(() => {
      const offset = circumference - (scoreTarget / 100) * circumference;
      scoreRingFill.style.strokeDashoffset = offset;
    }, 300);
  }

  const scoreNumber = document.getElementById('score-number');
  if (scoreNumber) {
    const target = parseInt(scoreNumber.getAttribute('data-target')) || 0;
    const duration = 2000;
    const startTime = performance.now();
    function ease(t) { return t === 1 ? 1 : 1 - Math.pow(2, -10 * t); }
    function animateCount(now) {
      const progress = Math.min((now - startTime) / duration, 1);
      scoreNumber.textContent = Math.floor(ease(progress) * target);
      if (progress < 1) requestAnimationFrame(animateCount);
      else scoreNumber.textContent = target;
    }
    setTimeout(() => requestAnimationFrame(animateCount), 400);
  }

  document.querySelectorAll('.mini-bar-fill').forEach(bar => {
    const fill = bar.getAttribute('data-fill');
    if (fill) {
      bar.style.width = '0';
      setTimeout(() => {
        bar.style.width = fill + '%';
      }, 500);
    }
  });


  // ============================================
  // 2. SCROLL REVEAL — staggered, early trigger
  // ============================================
  const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        // Stagger siblings in the same parent
        const parent = entry.target.parentElement;
        const siblings = parent ? Array.from(parent.querySelectorAll('[data-reveal]')) : [];
        const idx = siblings.indexOf(entry.target);
        const delay = idx >= 0 ? idx * 60 : 0;

        setTimeout(() => {
          entry.target.classList.add('revealed');
        }, delay);

        revealObserver.unobserve(entry.target);
      }
    });
  }, {
    threshold: 0.08,
    rootMargin: '0px 0px -20px 0px',
  });

  document.querySelectorAll('[data-reveal]').forEach(el => revealObserver.observe(el));


  // ============================================
  // 3. THROTTLED SCROLL — navbar + active link
  // ============================================
  const navbar = document.getElementById('navbar');
  const navLinks = document.querySelectorAll('.nav-links a[href^="#"]');
  const sections = document.querySelectorAll('.section[id]');
  let lastScroll = 0;
  let ticking = false;

  function onScroll() {
    const y = window.scrollY;

    // Navbar background
    if (navbar) navbar.classList.toggle('scrolled', y > 50);

    // Active section tracking
    let current = '';
    sections.forEach(sec => {
      const top = sec.offsetTop - navbar.offsetHeight - 80;
      if (y >= top) current = sec.getAttribute('id');
    });

    navLinks.forEach(link => {
      link.classList.toggle('active', link.getAttribute('href') === '#' + current);
    });

    lastScroll = y;
    ticking = false;
  }

  window.addEventListener('scroll', () => {
    if (!ticking) {
      requestAnimationFrame(onScroll);
      ticking = true;
    }
  }, { passive: true });

  // Initial call
  if (navbar) onScroll();


  // ============================================
  // 4. CUSTOM SMOOTH SCROLL — eased, not CSS only
  // ============================================
  function smoothScrollTo(target, duration) {
    const start = window.scrollY;
    const dist = target - start;
    const startTime = performance.now();

    function ease(t) {
      // easeOutExpo
      return t === 1 ? 1 : 1 - Math.pow(2, -10 * t);
    }

    function step(now) {
      const elapsed = now - startTime;
      const progress = Math.min(elapsed / duration, 1);
      window.scrollTo(0, start + dist * ease(progress));
      if (progress < 1) requestAnimationFrame(step);
    }

    requestAnimationFrame(step);
  }

  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      e.preventDefault();
      const id = this.getAttribute('href');
      if (id === '#') return;
      const target = document.querySelector(id);
      if (target) {
        const offset = navbar.offsetHeight + 16;
        const top = target.getBoundingClientRect().top + window.scrollY - offset;
        smoothScrollTo(top, 600);
      }
    });
  });


  // ============================================
  // 5. FILE UPLOAD (drag & drop + click) — SPA only
  // ============================================
  if (isSPA) {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');
    const fileInfo = document.getElementById('file-info');
    const fileName = document.getElementById('file-name');
    const fileSize = document.getElementById('file-size');
    const removeFile = document.getElementById('remove-file');
    const analyzeBtn = document.getElementById('analyze-btn');
    let selectedFile = null;

    function formatSize(bytes) {
      if (bytes < 1024) return bytes + ' B';
      if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
      return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
    }

    function selectFile(file) {
      const allowed = ['application/pdf', 'text/plain'];
      if (!allowed.includes(file.type) && !file.name.match(/\.(pdf|txt)$/i)) {
        notify('Please upload a PDF or TXT file.', 'error');
        return;
      }
      if (file.size > 10 * 1024 * 1024) {
        notify('File size must be under 10MB.', 'error');
        return;
      }
      selectedFile = file;
      fileName.textContent = file.name;
      fileSize.textContent = formatSize(file.size);
      uploadArea.classList.add('hidden');
      fileInfo.classList.remove('hidden');
      analyzeBtn.disabled = false;

      fileInfo.style.opacity = '0';
      fileInfo.style.transform = 'translateY(8px)';
      requestAnimationFrame(() => {
        fileInfo.style.transition = 'opacity 0.4s cubic-bezier(0.22,1,0.36,1), transform 0.4s cubic-bezier(0.22,1,0.36,1)';
        fileInfo.style.opacity = '1';
        fileInfo.style.transform = 'translateY(0)';
      });
    }

    if (uploadArea && fileInput) {
      uploadArea.addEventListener('click', () => fileInput.click());
      uploadArea.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fileInput.click(); }
      });
      uploadArea.addEventListener('dragover', e => { e.preventDefault(); uploadArea.classList.add('drag-over'); });
      uploadArea.addEventListener('dragleave', () => uploadArea.classList.remove('drag-over'));
      uploadArea.addEventListener('drop', e => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        if (e.dataTransfer.files.length) selectFile(e.dataTransfer.files[0]);
      });
      fileInput.addEventListener('change', e => { if (e.target.files.length) selectFile(e.target.files[0]); });
    }

    if (removeFile) {
      removeFile.addEventListener('click', () => {
        selectedFile = null;
        fileInput.value = '';
        fileInfo.style.opacity = '0';
        fileInfo.style.transform = 'translateY(8px)';
        setTimeout(() => {
          fileInfo.classList.add('hidden');
          uploadArea.classList.remove('hidden');
          uploadArea.style.opacity = '0';
          uploadArea.style.transform = 'translateY(8px)';
          requestAnimationFrame(() => {
            uploadArea.style.transition = 'opacity 0.4s cubic-bezier(0.22,1,0.36,1), transform 0.4s cubic-bezier(0.22,1,0.36,1)';
            uploadArea.style.opacity = '1';
            uploadArea.style.transform = 'translateY(0)';
          });
          analyzeBtn.disabled = true;
        }, 300);
      });
    }

  // ============================================
  // 6. JD TEXTAREA — character counter + auto-expand
  // ============================================
    const jdTextarea = document.getElementById('jd-textarea');
    const jdCharCount = document.getElementById('jd-char-count');

    if (jdTextarea) {
      jdTextarea.addEventListener('input', () => {
        jdCharCount.textContent = jdTextarea.value.length;
        jdTextarea.style.height = 'auto';
        jdTextarea.style.height = Math.min(jdTextarea.scrollHeight, 400) + 'px';
      });
    }

  // ============================================
  // 7. ANALYZE — AJAX POST to /api/analyze
  // ============================================
    const analyzeBtnEl = document.getElementById('analyze-btn');
    const loadingOverlay = document.getElementById('loading-overlay');

    if (analyzeBtnEl) {
      let analyzing = false;
      analyzeBtnEl.addEventListener('click', () => {
        if (!selectedFile || analyzing) {
          if (!selectedFile) notify('Please select a resume file first.', 'error');
          return;
        }
        analyzing = true;
        analyzeBtnEl.disabled = true;
        runAnalysis().finally(() => { analyzing = false; analyzeBtnEl.disabled = false; });
      });
    }

    async function runAnalysis() {
      if (loadingOverlay) loadingOverlay.classList.remove('hidden');
      document.body.style.overflow = 'hidden';
      animateLoadingSteps();

      const fd = new FormData();
      fd.append('resume', selectedFile);
      if (jdTextarea && jdTextarea.value.trim()) {
        fd.append('job_description', jdTextarea.value.trim());
      }

      try {
        const resp = await fetch('/api/analyze', { method: 'POST', body: fd });

        if (!resp.ok) {
          let errMsg = 'Server error (' + resp.status + '). Please try again.';
          try {
            const errData = await resp.json();
            errMsg = errData.error || errMsg;
          } catch (_) { /* non-JSON */ }
          notify(errMsg, 'error');
          hideLoading();
          return;
        }

        let data;
        const contentType = resp.headers.get('content-type') || '';
        if (contentType.includes('application/json')) {
          data = await resp.json();
        } else {
          const text = await resp.text();
          notify(text || 'Server returned an unexpected response.', 'error');
          hideLoading();
          return;
        }

        if (!data.success) {
          notify(data.error || 'Analysis failed.', 'error');
          hideLoading();
          return;
        }

        window.__analysisResult = data;
        hideLoading();
        renderResults(data);

      } catch (err) {
        notify('Network error. Please try again.', 'error');
        hideLoading();
      }
    }

    function hideLoading() {
      loadingTimeouts.forEach(clearTimeout);
      loadingTimeouts = [];
      if (loadingOverlay) loadingOverlay.classList.add('hidden');
      document.body.style.overflow = '';
    }

    let loadingTimeouts = [];
    function animateLoadingSteps() {
      loadingTimeouts.forEach(clearTimeout);
      loadingTimeouts = [];
      const steps = ['ls-1', 'ls-2', 'ls-3', 'ls-4'];
      const delays = [800, 1200, 1000, 800];
      steps.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.classList.remove('active', 'done');
      });
      const first = document.getElementById('ls-1');
      if (first) first.classList.add('active');

      let cur = 0;
      function next() {
        if (cur < steps.length - 1) {
          const curEl = document.getElementById(steps[cur]);
          const nextEl = document.getElementById(steps[cur + 1]);
          if (curEl) { curEl.classList.remove('active'); curEl.classList.add('done'); }
          cur++;
          if (nextEl) nextEl.classList.add('active');
          loadingTimeouts.push(setTimeout(next, delays[cur]));
        } else {
          const lastEl = document.getElementById(steps[cur]);
          if (lastEl) { lastEl.classList.remove('active'); lastEl.classList.add('done'); }
        }
      }
      loadingTimeouts.push(setTimeout(next, delays[0]));
    }

  // ============================================
  // 8. RENDER RESULTS
  // ============================================
    function renderResults(data) {
      const resultsSection = document.getElementById('results-section');
      const insightsSection = document.getElementById('insights-section');
      const downloadSection = document.getElementById('download-section');
      const navResultsLink = document.getElementById('nav-results-link');

      resultsSection.classList.remove('hidden');
      insightsSection.classList.remove('hidden');
      downloadSection.classList.remove('hidden');
      navResultsLink.classList.remove('hidden');

      [resultsSection, insightsSection, downloadSection].forEach(sec => {
        sec.querySelectorAll('[data-reveal]').forEach(el => {
          el.classList.remove('revealed');
          revealObserver.observe(el);
        });
      });

      const jdAnalysis = data.jd_analysis;
      const score = data.score || {};
      const skills = data.skills || {};
      const atsScore = jdAnalysis ? jdAnalysis.ats_score : (score.overall_score || 0);
      const breakdown = jdAnalysis ? jdAnalysis.breakdown : (score.breakdown || {});

      animateATSScore(atsScore, score.grade || 'N/A');
      renderBreakdown(breakdown, jdAnalysis);
      renderSkillsTags('matched-skills-tags', jdAnalysis ? jdAnalysis.matched_skills : []);
      renderSkillsTags('missing-skills-tags', jdAnalysis ? jdAnalysis.missing_skills : (data.missing_skills || []));
      renderSkillsTags('all-skills-tags', [
        ...(skills.technical || []),
        ...(skills.soft || []),
        ...(skills.certifications || []),
      ]);
      renderJobMatches(data.job_matches);
      renderInsights(jdAnalysis, data);
      renderTips(jdAnalysis ? jdAnalysis.tips : (score.tips || []));

      setTimeout(() => {
        const offset = navbar.offsetHeight + 16;
        const top = resultsSection.getBoundingClientRect().top + window.scrollY - offset;
        smoothScrollTo(top, 700);
      }, 200);
    }

    function animateATSScore(score, grade) {
      const numEl = document.getElementById('ats-score-num');
      const ringFill = document.getElementById('ats-ring-fill');
      const gradeText = document.getElementById('ats-grade-text');
      const circumference = 2 * Math.PI * 70;

      const offset = circumference - (score / 100) * circumference;
      if (ringFill) setTimeout(() => { ringFill.style.strokeDashoffset = offset; }, 400);

      const duration = 1800;
      const start = performance.now();
      function ease(t) { return t === 1 ? 1 : 1 - Math.pow(2, -10 * t); }
      function tick(now) {
        const progress = Math.min((now - start) / duration, 1);
        if (numEl) numEl.textContent = Math.floor(ease(progress) * score);
        if (progress < 1) requestAnimationFrame(tick);
        else if (numEl) numEl.textContent = score;
      }
      setTimeout(() => requestAnimationFrame(tick), 600);

      if (gradeText) {
        if (score >= 80) gradeText.textContent = 'Excellent — Your resume is highly optimized.';
        else if (score >= 60) gradeText.textContent = 'Good — Your resume has solid foundations.';
        else if (score >= 40) gradeText.textContent = 'Fair — There is room for improvement.';
        else gradeText.textContent = 'Needs work — Significant improvements recommended.';
      }
    }

    function renderBreakdown(breakdown, jdAnalysis) {
      const grid = document.getElementById('breakdown-grid');
      grid.innerHTML = '';

      const items = jdAnalysis && jdAnalysis.breakdown
        ? Object.values(jdAnalysis.breakdown)
        : Object.values(breakdown);

      items.forEach((item, i) => {
        const card = document.createElement('div');
        card.className = 'breakdown-card';
        const pct = jdAnalysis && jdAnalysis.breakdown
          ? (item.max > 0 ? (item.score / item.max) * 100 : 0)
          : item.score;
        card.style.opacity = '0';
        card.style.transform = 'translateY(16px)';

        card.innerHTML = `
          <div class="bd-label">${escapeHtml(item.label)}</div>
          <div class="bd-score">${escapeHtml(String(item.score))}</div>
          <div class="bd-max">${jdAnalysis ? '/ ' + escapeHtml(String(item.max)) : escapeHtml(item.weight)}</div>
          <div class="breakdown-bar"><div class="breakdown-bar-fill" style="width:0" data-pct="${pct}"></div></div>
        `;
        grid.appendChild(card);

        setTimeout(() => {
          card.style.transition = 'opacity 0.5s cubic-bezier(0.22,1,0.36,1), transform 0.5s cubic-bezier(0.22,1,0.36,1)';
          card.style.opacity = '1';
          card.style.transform = 'translateY(0)';
        }, 300 + i * 80);
      });

      setTimeout(() => {
        grid.querySelectorAll('.breakdown-bar-fill').forEach(bar => {
          bar.style.width = bar.dataset.pct + '%';
        });
      }, 600 + items.length * 80);
    }

    function renderSkillsTags(containerId, skills) {
      const container = document.getElementById(containerId);
      container.innerHTML = '';
      if (!skills || skills.length === 0) {
        container.innerHTML = '<span style="color:var(--text-muted);font-size:0.85rem;">None detected</span>';
        return;
      }
      skills.forEach((s, i) => {
        const tag = document.createElement('span');
        tag.className = 'skill-tag';
        tag.textContent = s;
        tag.style.opacity = '0';
        tag.style.transform = 'scale(0.8)';
        container.appendChild(tag);

        setTimeout(() => {
          tag.style.transition = 'opacity 0.3s cubic-bezier(0.22,1,0.36,1), transform 0.3s cubic-bezier(0.22,1,0.36,1)';
          tag.style.opacity = '1';
          tag.style.transform = 'scale(1)';
        }, 100 + i * 30);
      });
    }

    function renderJobMatches(matches) {
      const container = document.getElementById('job-matches');
      container.innerHTML = '';
      if (!matches || matches.length === 0) {
        container.innerHTML = '<p style="color:var(--text-muted);font-size:0.85rem;">No matching jobs found in database.</p>';
        return;
      }
      matches.forEach((m, i) => {
        const card = document.createElement('div');
        card.className = 'job-match-card';
        card.style.opacity = '0';
        card.style.transform = 'translateX(-12px)';
        const title = escapeHtml(m.title);
        const company = escapeHtml(m.company);
        const location = escapeHtml(m.location);
        card.innerHTML = `
          <div class="job-match-info">
            <h4>${title}</h4>
            <p>${company} &mdash; ${location}</p>
          </div>
          <div class="job-match-pct">${escapeHtml(String(m.match_percent))}%</div>
        `;
        container.appendChild(card);

        setTimeout(() => {
          card.style.transition = 'opacity 0.5s cubic-bezier(0.22,1,0.36,1), transform 0.5s cubic-bezier(0.22,1,0.36,1)';
          card.style.opacity = '1';
          card.style.transform = 'translateX(0)';
        }, 200 + i * 100);
      });
    }

    function renderInsights(jdAnalysis, data) {
      const strengthsList = document.getElementById('strengths-list');
      const weaknessesList = document.getElementById('weaknesses-list');

      const strengths = jdAnalysis ? jdAnalysis.strengths : [];
      const weaknesses = jdAnalysis ? jdAnalysis.weaknesses : [];

      strengthsList.innerHTML = '';
      weaknessesList.innerHTML = '';

      (strengths.length ? strengths : ['Resume contains relevant content']).forEach(s => {
        const li = document.createElement('li');
        li.textContent = s;
        strengthsList.appendChild(li);
      });

      (weaknesses.length ? weaknesses : ['No major weaknesses detected']).forEach(w => {
        const li = document.createElement('li');
        li.textContent = w;
        weaknessesList.appendChild(li);
      });
    }

    function renderTips(tips) {
      const list = document.getElementById('tips-list');
      list.innerHTML = '';
      if (!tips || tips.length === 0) {
        list.innerHTML = '<li>Your resume looks good. Keep refining it for each application.</li>';
        return;
      }
      tips.forEach(t => {
        const li = document.createElement('li');
        li.textContent = t;
        list.appendChild(li);
      });
    }

  // ============================================
  // 9. PDF REPORT GENERATION (jsPDF)
  // ============================================
    const downloadPdfBtn = document.getElementById('download-pdf-btn');
    if (downloadPdfBtn) {
      downloadPdfBtn.addEventListener('click', generatePDF);
    }

    function generatePDF() {
      const data = window.__analysisResult;
      if (!data) { notify('No results to export.', 'error'); return; }

      if (!window.jspdf) {
        notify('PDF library failed to load. Check your internet connection.', 'error');
        return;
      }

      const { jsPDF } = window.jspdf;
      const doc = new jsPDF();
      const jdAnalysis = data.jd_analysis;
      const atsScore = jdAnalysis ? jdAnalysis.ats_score : data.score.overall_score;

      const pageHeight = 297;
      const margin = 20;
      const maxLineWidth = 170;

      function checkPageBreak(yPos, needed) {
        if (yPos + needed > pageHeight - 20) {
          doc.addPage();
          return margin;
        }
        return yPos;
      }

      function addWrappedText(text, x, yPos, options) {
        const lines = doc.splitTextToSize(text, options.maxWidth || maxLineWidth);
        for (const line of lines) {
          yPos = checkPageBreak(yPos, 6);
          doc.text(line, x, yPos);
          yPos += 6;
        }
        return yPos;
      }

      let y = margin;

      doc.setFont('helvetica', 'bold');
      doc.setFontSize(22);
      doc.text('NEXT ROLE', margin, y);
      y += 8;
      doc.setFont('helvetica', 'normal');
      doc.setFontSize(9);
      doc.setTextColor(120);
      doc.text('AI Resume Scoring System — Analysis Report', margin, y);
      y += 4;
      doc.setDrawColor(200);
      doc.line(margin, y, 190, y);
      y += 10;

      doc.setFont('helvetica', 'bold');
      doc.setFontSize(16);
      doc.setTextColor(0);
      doc.text('ATS Score: ' + atsScore + ' / 100', margin, y);
      y += 8;

      doc.setFont('helvetica', 'normal');
      doc.setFontSize(10);
      doc.text('Grade: ' + data.score.grade + '  |  Resume: ' + data.filename, margin, y);
      y += 10;

      doc.setFont('helvetica', 'bold');
      doc.setFontSize(13);
      doc.text('Score Breakdown', margin, y);
      y += 8;

      doc.setFont('helvetica', 'normal');
      doc.setFontSize(10);
      if (jdAnalysis && jdAnalysis.breakdown) {
        Object.values(jdAnalysis.breakdown).forEach(item => {
          y = checkPageBreak(y, 6);
          doc.text(item.label + ':  ' + item.score + ' / ' + item.max, margin + 4, y);
          y += 6;
        });
      } else {
        Object.values(data.score.breakdown).forEach(item => {
          y = checkPageBreak(y, 6);
          doc.text(item.label + ':  ' + item.score + '  (' + item.weight + ')', margin + 4, y);
          y += 6;
        });
      }
      y += 6;

      if (jdAnalysis && jdAnalysis.matched_skills && jdAnalysis.matched_skills.length) {
        y = checkPageBreak(y, 14);
        doc.setFont('helvetica', 'bold');
        doc.setFontSize(13);
        doc.text('Matched Skills', margin, y);
        y += 8;
        doc.setFont('helvetica', 'normal');
        doc.setFontSize(10);
        y = addWrappedText(jdAnalysis.matched_skills.join(', '), margin + 4, y, { maxWidth: maxLineWidth });
        y += 4;
      }

      const missing = jdAnalysis ? jdAnalysis.missing_skills : data.missing_skills;
      if (missing && missing.length) {
        y = checkPageBreak(y, 14);
        doc.setFont('helvetica', 'bold');
        doc.setFontSize(13);
        doc.text('Missing Skills', margin, y);
        y += 8;
        doc.setFont('helvetica', 'normal');
        doc.setFontSize(10);
        y = addWrappedText(missing.join(', '), margin + 4, y, { maxWidth: maxLineWidth });
        y += 4;
      }

      const strengths = jdAnalysis ? jdAnalysis.strengths : [];
      if (strengths.length) {
        y = checkPageBreak(y, 14);
        doc.setFont('helvetica', 'bold');
        doc.setFontSize(13);
        doc.text('Strengths', margin, y);
        y += 8;
        doc.setFont('helvetica', 'normal');
        doc.setFontSize(10);
        strengths.forEach(s => {
          y = addWrappedText('- ' + s, margin + 4, y, { maxWidth: maxLineWidth });
        });
        y += 4;
      }

      const weaknesses = jdAnalysis ? jdAnalysis.weaknesses : [];
      if (weaknesses.length) {
        y = checkPageBreak(y, 14);
        doc.setFont('helvetica', 'bold');
        doc.setFontSize(13);
        doc.text('Weaknesses', margin, y);
        y += 8;
        doc.setFont('helvetica', 'normal');
        doc.setFontSize(10);
        weaknesses.forEach(w => {
          y = addWrappedText('- ' + w, margin + 4, y, { maxWidth: maxLineWidth });
        });
        y += 4;
      }

      const tips = jdAnalysis ? jdAnalysis.tips : data.score.tips;
      if (tips && tips.length) {
        y = checkPageBreak(y, 14);
        doc.setFont('helvetica', 'bold');
        doc.setFontSize(13);
        doc.text('Recommendations', margin, y);
        y += 8;
        doc.setFont('helvetica', 'normal');
        doc.setFontSize(10);
        tips.forEach(t => {
          y = addWrappedText('- ' + t, margin + 4, y, { maxWidth: maxLineWidth });
        });
      }

      const pageCount = doc.getNumberOfPages();
      for (let i = 1; i <= pageCount; i++) {
        doc.setPage(i);
        doc.setFontSize(8);
        doc.setTextColor(150);
        doc.text('Generated by NextRole AI Resume Analyzer', margin, pageHeight - 10);
        doc.text('Page ' + i + ' of ' + pageCount, 170, pageHeight - 10);
      }

      doc.save('NextRole_Report_' + Date.now() + '.pdf');
      notify('PDF report downloaded.', 'success');
    }

  // ============================================
  // 10. NEW ANALYSIS / VIEW DEMO
  // ============================================
    const newAnalysisBtn = document.getElementById('new-analysis-btn');
    if (newAnalysisBtn) {
      newAnalysisBtn.addEventListener('click', () => {
        document.getElementById('results-section').classList.add('hidden');
        document.getElementById('insights-section').classList.add('hidden');
        document.getElementById('download-section').classList.add('hidden');
        document.getElementById('nav-results-link').classList.add('hidden');

        selectedFile = null;
        fileInput.value = '';
        fileInfo.classList.add('hidden');
        uploadArea.classList.remove('hidden');
        uploadArea.style.opacity = '';
        uploadArea.style.transform = '';
        analyzeBtn.disabled = true;
        if (jdTextarea) { jdTextarea.value = ''; jdCharCount.textContent = '0'; }

        smoothScrollTo(0, 600);
      });
    }

    const viewDemoBtn = document.getElementById('view-demo-btn');
    if (viewDemoBtn) {
      viewDemoBtn.addEventListener('click', () => {
        const target = document.getElementById('upload-section');
        if (target) {
          const offset = navbar.offsetHeight + 16;
          const top = target.getBoundingClientRect().top + window.scrollY - offset;
          smoothScrollTo(top, 600);
        }
      });
    }

  } // end isSPA block


  // ============================================
  // 11. NOTIFICATION (shared)
  // ============================================
  let notifyTimeout;
  function notify(message, type = 'info') {
    clearTimeout(notifyTimeout);
    const existing = document.querySelector('.nr-notification');
    if (existing) existing.remove();

    const el = document.createElement('div');
    el.className = 'nr-notification';
    el.textContent = message;

    Object.assign(el.style, {
      position: 'fixed',
      top: '80px',
      left: '50%',
      transform: 'translateX(-50%) translateY(-12px)',
      padding: '12px 24px',
      borderRadius: '10px',
      fontSize: '0.85rem',
      fontWeight: '500',
      zIndex: '300',
      opacity: '0',
      transition: 'all 0.4s cubic-bezier(0.22, 1, 0.36, 1)',
      backdropFilter: 'blur(16px)',
      WebkitBackdropFilter: 'blur(16px)',
      border: '1px solid #333',
      background: '#111',
      color: '#fff',
      fontFamily: 'var(--font)',
      willChange: 'transform, opacity',
    });

    document.body.appendChild(el);
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        el.style.opacity = '1';
        el.style.transform = 'translateX(-50%) translateY(0)';
      });
    });

    notifyTimeout = setTimeout(() => {
      el.style.opacity = '0';
      el.style.transform = 'translateX(-50%) translateY(-12px)';
      setTimeout(() => el.remove(), 400);
    }, 3500);
  }

  window.notify = notify;


  // ============================================
  // UTILS (shared)
  // ============================================
  function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

  function escapeHtml(str) {
    if (str == null) return '';
    str = String(str);
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }

});
