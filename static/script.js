/* ============================================
   NextRole — Premium SPA Experience
   Pure B&W. Smooth animations. AJAX analysis.
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {

  // ============================================
  // 1. PARTICLE CANVAS (monochrome)
  // ============================================
  const canvas = document.getElementById('particle-canvas');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    let particles = [];
    const COUNT = 80;

    function resize() {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    }

    function init() {
      particles = [];
      for (let i = 0; i < COUNT; i++) {
        particles.push({
          x: Math.random() * canvas.width,
          y: Math.random() * canvas.height,
          r: Math.random() * 1.5 + 0.3,
          dx: (Math.random() - 0.5) * 0.3,
          dy: (Math.random() - 0.5) * 0.3,
          o: Math.random() * 0.4 + 0.1,
        });
      }
    }

    function draw() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      particles.forEach(p => {
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(255,255,255,${p.o})`;
        ctx.fill();
        p.x += p.dx;
        p.y += p.dy;
        if (p.x < 0 || p.x > canvas.width) p.dx *= -1;
        if (p.y < 0 || p.y > canvas.height) p.dy *= -1;
      });
      requestAnimationFrame(draw);
    }

    resize();
    init();
    draw();
    window.addEventListener('resize', () => { resize(); init(); });
  }


  // ============================================
  // 2. SCROLL REVEAL
  // ============================================
  const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('revealed');
        revealObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1, rootMargin: '0px 0px -40px 0px' });

  document.querySelectorAll('[data-reveal]').forEach(el => revealObserver.observe(el));


  // ============================================
  // 3. NAVBAR SCROLL
  // ============================================
  const navbar = document.getElementById('navbar');
  window.addEventListener('scroll', () => {
    navbar.classList.toggle('scrolled', window.scrollY > 50);
  }, { passive: true });


  // ============================================
  // 4. FILE UPLOAD (drag & drop + click)
  // ============================================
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
    const allowed = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'];
    if (!allowed.includes(file.type) && !file.name.match(/\.(pdf|docx|txt)$/i)) {
      notify('Please upload a PDF, DOCX, or TXT file.', 'error');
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
  }

  if (uploadArea && fileInput) {
    uploadArea.addEventListener('click', () => fileInput.click());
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
      fileInfo.classList.add('hidden');
      uploadArea.classList.remove('hidden');
      analyzeBtn.disabled = true;
    });
  }


  // ============================================
  // 5. JD TEXTAREA — character counter + auto-expand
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
  // 6. ANALYZE — AJAX POST to /api/analyze
  // ============================================
  const analyzeBtnEl = document.getElementById('analyze-btn');
  const loadingOverlay = document.getElementById('loading-overlay');

  if (analyzeBtnEl) {
    analyzeBtnEl.addEventListener('click', () => {
      if (!selectedFile) {
        notify('Please select a resume file first.', 'error');
        return;
      }
      runAnalysis();
    });
  }

  async function runAnalysis() {
    // Show loading
    loadingOverlay.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
    animateLoadingSteps();

    const fd = new FormData();
    fd.append('resume', selectedFile);
    if (jdTextarea && jdTextarea.value.trim()) {
      fd.append('job_description', jdTextarea.value.trim());
    }

    try {
      const resp = await fetch('/api/analyze', { method: 'POST', body: fd });
      const data = await resp.json();

      if (!data.success) {
        notify(data.error || 'Analysis failed.', 'error');
        loadingOverlay.classList.add('hidden');
        document.body.style.overflow = '';
        return;
      }

      // Store results globally
      window.__analysisResult = data;

      // Wait a beat for loading animation
      await sleep(1500);

      loadingOverlay.classList.add('hidden');
      document.body.style.overflow = '';

      renderResults(data);

    } catch (err) {
      notify('Network error. Please try again.', 'error');
      loadingOverlay.classList.add('hidden');
      document.body.style.overflow = '';
    }
  }

  function animateLoadingSteps() {
    const steps = ['ls-1', 'ls-2', 'ls-3', 'ls-4'];
    const delays = [800, 1200, 1000, 800];
    steps.forEach((id, i) => {
      const el = document.getElementById(id);
      if (el) { el.classList.remove('active', 'done'); }
    });
    const first = document.getElementById('ls-1');
    if (first) first.classList.add('active');

    let cur = 0;
    function next() {
      if (cur < steps.length - 1) {
        document.getElementById(steps[cur]).classList.remove('active');
        document.getElementById(steps[cur]).classList.add('done');
        cur++;
        document.getElementById(steps[cur]).classList.add('active');
        setTimeout(next, delays[cur]);
      } else {
        document.getElementById(steps[cur]).classList.remove('active');
        document.getElementById(steps[cur]).classList.add('done');
      }
    }
    setTimeout(next, delays[0]);
  }


  // ============================================
  // 7. RENDER RESULTS
  // ============================================
  function renderResults(data) {
    const resultsSection = document.getElementById('results-section');
    const insightsSection = document.getElementById('insights-section');
    const downloadSection = document.getElementById('download-section');
    const navResultsLink = document.getElementById('nav-results-link');

    // Show sections
    resultsSection.classList.remove('hidden');
    insightsSection.classList.remove('hidden');
    downloadSection.classList.remove('hidden');
    navResultsLink.classList.remove('hidden');

    // Re-observe for scroll reveal
    resultsSection.querySelectorAll('[data-reveal]').forEach(el => {
      el.classList.remove('revealed');
      revealObserver.observe(el);
    });
    insightsSection.querySelectorAll('[data-reveal]').forEach(el => {
      el.classList.remove('revealed');
      revealObserver.observe(el);
    });
    downloadSection.querySelectorAll('[data-reveal]').forEach(el => {
      el.classList.remove('revealed');
      revealObserver.observe(el);
    });

    // Determine score source: JD analysis or default scoring
    const jdAnalysis = data.jd_analysis;
    const atsScore = jdAnalysis ? jdAnalysis.ats_score : data.score.overall_score;
    const breakdown = jdAnalysis ? jdAnalysis.breakdown : data.score.breakdown;

    // Animate ATS score
    animateATSScore(atsScore, data.score.grade);

    // Render breakdown cards
    renderBreakdown(breakdown, jdAnalysis);

    // Render skills
    renderSkillsTags('matched-skills-tags', jdAnalysis ? jdAnalysis.matched_skills : []);
    renderSkillsTags('missing-skills-tags', jdAnalysis ? jdAnalysis.missing_skills : data.missing_skills);
    renderSkillsTags('all-skills-tags', [
      ...data.skills.technical,
      ...data.skills.soft,
      ...data.skills.certifications,
    ]);

    // Render job matches
    renderJobMatches(data.job_matches);

    // Render insights
    renderInsights(jdAnalysis, data);

    // Render tips
    renderTips(jdAnalysis ? jdAnalysis.tips : data.score.tips);

    // Scroll to results
    setTimeout(() => {
      resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 200);
  }

  function animateATSScore(score, grade) {
    const numEl = document.getElementById('ats-score-num');
    const ringFill = document.getElementById('ats-ring-fill');
    const gradeText = document.getElementById('ats-grade-text');
    const circumference = 2 * Math.PI * 70;

    // Set ring
    const offset = circumference - (score / 100) * circumference;
    setTimeout(() => { ringFill.style.strokeDashoffset = offset; }, 300);

    // Count-up
    const duration = 1500;
    const start = performance.now();
    function ease(t) { return 1 - Math.pow(1 - t, 4); }
    function tick(now) {
      const progress = Math.min((now - start) / duration, 1);
      numEl.textContent = Math.floor(ease(progress) * score);
      if (progress < 1) requestAnimationFrame(tick);
      else numEl.textContent = score;
    }
    setTimeout(() => requestAnimationFrame(tick), 500);

    // Grade text
    if (score >= 80) gradeText.textContent = 'Excellent — Your resume is highly optimized.';
    else if (score >= 60) gradeText.textContent = 'Good — Your resume has solid foundations.';
    else if (score >= 40) gradeText.textContent = 'Fair — There is room for improvement.';
    else gradeText.textContent = 'Needs work — Significant improvements recommended.';
  }

  function renderBreakdown(breakdown, jdAnalysis) {
    const grid = document.getElementById('breakdown-grid');
    grid.innerHTML = '';

    if (jdAnalysis && jdAnalysis.breakdown) {
      // JD-based breakdown
      Object.values(jdAnalysis.breakdown).forEach(item => {
        const card = document.createElement('div');
        card.className = 'breakdown-card';
        const pct = item.max > 0 ? (item.score / item.max) * 100 : 0;
        card.innerHTML = `
          <div class="bd-label">${item.label}</div>
          <div class="bd-score">${item.score}</div>
          <div class="bd-max">/ ${item.max}</div>
          <div class="breakdown-bar"><div class="breakdown-bar-fill" style="width:0" data-pct="${pct}"></div></div>
        `;
        grid.appendChild(card);
      });
    } else {
      // Default breakdown
      Object.values(breakdown).forEach(item => {
        const card = document.createElement('div');
        card.className = 'breakdown-card';
        card.innerHTML = `
          <div class="bd-label">${item.label}</div>
          <div class="bd-score">${item.score}</div>
          <div class="bd-max">${item.weight}</div>
          <div class="breakdown-bar"><div class="breakdown-bar-fill" style="width:0" data-pct="${item.score}"></div></div>
        `;
        grid.appendChild(card);
      });
    }

    // Animate bars
    setTimeout(() => {
      grid.querySelectorAll('.breakdown-bar-fill').forEach(bar => {
        bar.style.width = bar.dataset.pct + '%';
      });
    }, 600);
  }

  function renderSkillsTags(containerId, skills) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';
    if (!skills || skills.length === 0) {
      container.innerHTML = '<span style="color:var(--text-muted);font-size:0.85rem;">None detected</span>';
      return;
    }
    skills.forEach(s => {
      const tag = document.createElement('span');
      tag.className = 'skill-tag';
      tag.textContent = s;
      container.appendChild(tag);
    });
  }

  function renderJobMatches(matches) {
    const container = document.getElementById('job-matches');
    container.innerHTML = '';
    if (!matches || matches.length === 0) {
      container.innerHTML = '<p style="color:var(--text-muted);font-size:0.85rem;">No matching jobs found in database.</p>';
      return;
    }
    matches.forEach(m => {
      const card = document.createElement('div');
      card.className = 'job-match-card';
      card.innerHTML = `
        <div class="job-match-info">
          <h4>${m.title}</h4>
          <p>${m.company} &mdash; ${m.location}</p>
        </div>
        <div class="job-match-pct">${m.match_percent}%</div>
      `;
      container.appendChild(card);
    });
  }

  function renderInsights(jdAnalysis, data) {
    const strengthsList = document.getElementById('strengths-list');
    const weaknessesList = document.getElementById('weaknesses-list');

    const strengths = jdAnalysis ? jdAnalysis.strengths : [];
    const weaknesses = jdAnalysis ? jdAnalysis.weaknesses : [];

    strengthsList.innerHTML = '';
    weaknessesList.innerHTML = '';

    if (strengths.length === 0) {
      strengthsList.innerHTML = '<li>Resume contains relevant content</li>';
    } else {
      strengths.forEach(s => {
        const li = document.createElement('li');
        li.textContent = s;
        strengthsList.appendChild(li);
      });
    }

    if (weaknesses.length === 0) {
      weaknessesList.innerHTML = '<li>No major weaknesses detected</li>';
    } else {
      weaknesses.forEach(w => {
        const li = document.createElement('li');
        li.textContent = w;
        weaknessesList.appendChild(li);
      });
    }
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
  // 8. PDF REPORT GENERATION (jsPDF)
  // ============================================
  const downloadPdfBtn = document.getElementById('download-pdf-btn');
  if (downloadPdfBtn) {
    downloadPdfBtn.addEventListener('click', generatePDF);
  }

  function generatePDF() {
    const data = window.__analysisResult;
    if (!data) { notify('No results to export.', 'error'); return; }

    const { jsPDF } = window.jspdf;
    const doc = new jsPDF();
    const jdAnalysis = data.jd_analysis;
    const atsScore = jdAnalysis ? jdAnalysis.ats_score : data.score.overall_score;

    let y = 20;

    // Header
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(22);
    doc.text('NEXT ROLE', 20, y);
    y += 8;
    doc.setFont('helvetica', 'normal');
    doc.setFontSize(9);
    doc.setTextColor(120);
    doc.text('AI Resume Scoring System — Analysis Report', 20, y);
    y += 4;
    doc.setDrawColor(200);
    doc.line(20, y, 190, y);
    y += 10;

    // ATS Score
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(16);
    doc.setTextColor(0);
    doc.text('ATS Score: ' + atsScore + ' / 100', 20, y);
    y += 8;

    doc.setFont('helvetica', 'normal');
    doc.setFontSize(10);
    doc.text('Grade: ' + data.score.grade + '  |  Resume: ' + data.filename, 20, y);
    y += 10;

    // Score Breakdown
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(13);
    doc.text('Score Breakdown', 20, y);
    y += 8;

    doc.setFont('helvetica', 'normal');
    doc.setFontSize(10);
    if (jdAnalysis && jdAnalysis.breakdown) {
      Object.values(jdAnalysis.breakdown).forEach(item => {
        doc.text(item.label + ':  ' + item.score + ' / ' + item.max, 24, y);
        y += 6;
      });
    } else {
      Object.values(data.score.breakdown).forEach(item => {
        doc.text(item.label + ':  ' + item.score + '  (' + item.weight + ')', 24, y);
        y += 6;
      });
    }
    y += 6;

    // Matched Skills
    if (jdAnalysis && jdAnalysis.matched_skills && jdAnalysis.matched_skills.length) {
      doc.setFont('helvetica', 'bold');
      doc.setFontSize(13);
      doc.text('Matched Skills', 20, y);
      y += 8;
      doc.setFont('helvetica', 'normal');
      doc.setFontSize(10);
      doc.text(jdAnalysis.matched_skills.join(', '), 24, y, { maxWidth: 160 });
      y += 10;
    }

    // Missing Skills
    const missing = jdAnalysis ? jdAnalysis.missing_skills : data.missing_skills;
    if (missing && missing.length) {
      doc.setFont('helvetica', 'bold');
      doc.setFontSize(13);
      doc.text('Missing Skills', 20, y);
      y += 8;
      doc.setFont('helvetica', 'normal');
      doc.setFontSize(10);
      doc.text(missing.join(', '), 24, y, { maxWidth: 160 });
      y += 10;
    }

    // Check page break
    if (y > 240) { doc.addPage(); y = 20; }

    // Strengths
    const strengths = jdAnalysis ? jdAnalysis.strengths : [];
    if (strengths.length) {
      doc.setFont('helvetica', 'bold');
      doc.setFontSize(13);
      doc.text('Strengths', 20, y);
      y += 8;
      doc.setFont('helvetica', 'normal');
      doc.setFontSize(10);
      strengths.forEach(s => {
        if (y > 270) { doc.addPage(); y = 20; }
        doc.text('- ' + s, 24, y, { maxWidth: 160 });
        y += 6;
      });
      y += 4;
    }

    // Weaknesses
    const weaknesses = jdAnalysis ? jdAnalysis.weaknesses : [];
    if (weaknesses.length) {
      doc.setFont('helvetica', 'bold');
      doc.setFontSize(13);
      doc.text('Weaknesses', 20, y);
      y += 8;
      doc.setFont('helvetica', 'normal');
      doc.setFontSize(10);
      weaknesses.forEach(w => {
        if (y > 270) { doc.addPage(); y = 20; }
        doc.text('- ' + w, 24, y, { maxWidth: 160 });
        y += 6;
      });
      y += 4;
    }

    // Tips
    const tips = jdAnalysis ? jdAnalysis.tips : data.score.tips;
    if (tips && tips.length) {
      if (y > 240) { doc.addPage(); y = 20; }
      doc.setFont('helvetica', 'bold');
      doc.setFontSize(13);
      doc.text('Recommendations', 20, y);
      y += 8;
      doc.setFont('helvetica', 'normal');
      doc.setFontSize(10);
      tips.forEach(t => {
        if (y > 270) { doc.addPage(); y = 20; }
        doc.text('- ' + t, 24, y, { maxWidth: 160 });
        y += 6;
      });
    }

    // Footer
    const pageCount = doc.getNumberOfPages();
    for (let i = 1; i <= pageCount; i++) {
      doc.setPage(i);
      doc.setFontSize(8);
      doc.setTextColor(150);
      doc.text('Generated by NextRole AI Resume Analyzer', 20, 290);
      doc.text('Page ' + i + ' of ' + pageCount, 170, 290);
    }

    doc.save('NextRole_Report_' + Date.now() + '.pdf');
    notify('PDF report downloaded.', 'success');
  }


  // ============================================
  // 9. NEW ANALYSIS / VIEW DEMO
  // ============================================
  const newAnalysisBtn = document.getElementById('new-analysis-btn');
  if (newAnalysisBtn) {
    newAnalysisBtn.addEventListener('click', () => {
      // Hide results
      document.getElementById('results-section').classList.add('hidden');
      document.getElementById('insights-section').classList.add('hidden');
      document.getElementById('download-section').classList.add('hidden');
      document.getElementById('nav-results-link').classList.add('hidden');

      // Reset upload
      selectedFile = null;
      fileInput.value = '';
      fileInfo.classList.add('hidden');
      uploadArea.classList.remove('hidden');
      analyzeBtn.disabled = true;
      if (jdTextarea) { jdTextarea.value = ''; jdCharCount.textContent = '0'; }

      // Scroll to top
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  const viewDemoBtn = document.getElementById('view-demo-btn');
  if (viewDemoBtn) {
    viewDemoBtn.addEventListener('click', () => {
      document.getElementById('upload-section').scrollIntoView({ behavior: 'smooth' });
    });
  }


  // ============================================
  // 10. SMOOTH SCROLL (nav links)
  // ============================================
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      e.preventDefault();
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        const offset = navbar.offsetHeight + 16;
        const top = target.getBoundingClientRect().top + window.scrollY - offset;
        window.scrollTo({ top, behavior: 'smooth' });
      }
    });
  });


  // ============================================
  // 11. NOTIFICATION
  // ============================================
  function notify(message, type = 'info') {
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
      transition: 'all 0.4s cubic-bezier(0.16, 1, 0.3, 1)',
      backdropFilter: 'blur(16px)',
      WebkitBackdropFilter: 'blur(16px)',
      border: '1px solid #333',
      background: '#111',
      color: '#fff',
      fontFamily: 'var(--font)',
    });

    document.body.appendChild(el);
    requestAnimationFrame(() => {
      el.style.opacity = '1';
      el.style.transform = 'translateX(-50%) translateY(0)';
    });

    setTimeout(() => {
      el.style.opacity = '0';
      el.style.transform = 'translateX(-50%) translateY(-12px)';
      setTimeout(() => el.remove(), 400);
    }, 3500);
  }

  // Make notify global
  window.notify = notify;


  // ============================================
  // UTILS
  // ============================================
  function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

});
