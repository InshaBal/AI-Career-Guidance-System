// State Management
let appState = {
    token: localStorage.getItem('token') || null,
    username: localStorage.getItem('username') || null,
    careerInterest: localStorage.getItem('careerInterest') || null,
    hasResume: localStorage.getItem('hasResume') === 'true',
    profile: null,
    analysis: null,
    selectedFile: null
};

// Global charts cache
window.charts = {};

// API Server base path
const API_BASE = '/api';

// Reset chat history box
function resetChatHistory() {
    const chatHistoryBox = document.getElementById('chatHistoryBox');
    if (chatHistoryBox) {
        chatHistoryBox.innerHTML = `
            <div class="chat-message bot">
                Hello! I am your AI Career Coach. Ask me anything about improving your ATS score, roadmap, interview preparations, or salary negotiations!
            </div>
        `;
    }
}

// Password toggle helper function
window.togglePasswordVisibility = function(inputId, btn) {
    const input = document.getElementById(inputId);
    if (!input) return;
    const icon = btn.querySelector('i');
    if (input.type === 'password') {
        input.type = 'text';
        icon.className = 'fa-solid fa-eye-slash';
    } else {
        input.type = 'password';
        icon.className = 'fa-solid fa-eye';
    }
};

// Toast notifications helper
function showToast(message, type = 'success') {
    const toast = document.getElementById('toastNotification');
    const msgEl = document.getElementById('toastMessage');
    
    msgEl.innerText = message;
    
    // Clear styling
    toast.style.background = '';
    toast.style.borderColor = '';
    toast.style.color = '';
    
    if (type === 'error') {
        toast.style.background = 'rgba(239, 68, 68, 0.15)';
        toast.style.borderColor = 'rgba(239, 68, 68, 0.4)';
        toast.style.color = '#ef4444';
    } else {
        toast.style.background = 'rgba(16, 185, 129, 0.15)';
        toast.style.borderColor = 'rgba(16, 185, 129, 0.4)';
        toast.style.color = '#10b981';
    }
    
    toast.style.display = 'block';
    setTimeout(() => {
        toast.style.display = 'none';
    }, 4000);
}

// Check headers
function getHeaders() {
    const headers = {
        'Authorization': `Bearer ${appState.token}`,
        'Content-Type': 'application/json'
    };
    const apiKey = localStorage.getItem('gemini_api_key');
    if (apiKey) {
        headers['X-Gemini-Key'] = apiKey;
    }
    return headers;
}

// ----------------- VIEW SWITCHER -----------------
function showView(viewId) {
    document.querySelectorAll('.view-section').forEach(view => {
        view.classList.remove('active');
    });
    document.getElementById(viewId).classList.add('active');
}

function showWizardStep(stepNumber) {
    document.querySelectorAll('.wizard-step-content').forEach(step => {
        step.style.display = 'none';
    });
    document.getElementById(`wizardStep${stepNumber}`).style.display = 'block';
    
    // Update Indicators
    document.querySelectorAll('.progress-step').forEach((ind, idx) => {
        ind.classList.remove('active', 'completed');
        if (idx + 1 < stepNumber) {
            ind.classList.add('completed');
        } else if (idx + 1 === stepNumber) {
            ind.classList.add('active');
        }
    });
}

// Initialize session state
function checkSession() {
    if (appState.token) {
        document.getElementById('logoutBtn').style.display = 'flex';
        document.getElementById('avatarName').innerText = appState.username[0].toUpperCase();
        document.getElementById('sidebarUsername').innerText = appState.username;
        
        if (appState.hasResume && appState.careerInterest) {
            loadDashboard();
        } else {
            showView('wizardSection');
            showWizardStep(1);
        }
    } else {
        document.getElementById('logoutBtn').style.display = 'none';
        showView('authSection');
    }
    updateGeminiBadge();
}

// Update settings indicator
function updateGeminiBadge() {
    const apiKey = localStorage.getItem('gemini_api_key');
    const badge = document.getElementById('chatModeBadge');
    if (badge) {
        if (apiKey) {
            badge.innerText = 'AI Coach (Gemini)';
            badge.style.background = 'rgba(16, 185, 129, 0.15)';
            badge.style.color = '#10b981';
        } else {
            badge.innerText = 'Local Advisor Mode';
            badge.style.background = 'rgba(99, 102, 241, 0.1)';
            badge.style.color = '#6366f1';
        }
    }
}

// ----------------- AUTH HANDLERS -----------------
document.getElementById('showSignupLink').addEventListener('click', (e) => {
    e.preventDefault();
    document.getElementById('loginFormContainer').style.display = 'none';
    document.getElementById('signupFormContainer').style.display = 'block';
});

document.getElementById('showLoginLink').addEventListener('click', (e) => {
    e.preventDefault();
    document.getElementById('signupFormContainer').style.display = 'none';
    document.getElementById('loginFormContainer').style.display = 'block';
});

document.getElementById('signupForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('signupUsername').value.trim();
    const email = document.getElementById('signupEmail').value.trim();
    const password = document.getElementById('signupPassword').value;
    
    if (password.length < 6) {
        showToast('Password must be at least 6 characters long', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/auth/signup`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, email, password })
        });
        
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || 'Signup failed');
        
        showToast('Registration successful! Please login.');
        document.getElementById('signupForm').reset();
        document.getElementById('showLoginLink').click();
    } catch (err) {
        showToast(err.message, 'error');
    }
});

document.getElementById('loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('loginUsername').value.trim();
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || 'Login failed');
        
        // Save State - Force starting onboarding from the beginning
        appState.token = data.access_token;
        appState.username = data.username;
        appState.hasResume = false;
        appState.careerInterest = null;
        appState.profile = null;
        appState.analysis = null;
        appState.selectedFile = null;
        
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('username', data.username);
        localStorage.removeItem('hasResume');
        localStorage.removeItem('careerInterest');
        
        // Reset chat history
        resetChatHistory();
        
        // Reset file upload inputs and UI state
        if (selectedFileBadge) selectedFileBadge.style.display = 'none';
        if (uploadResumeBtn) uploadResumeBtn.disabled = true;
        if (fileInput) fileInput.value = '';
        
        // Reset password visibility fields and icons to hidden
        document.querySelectorAll('.password-input-container input').forEach(inp => {
            inp.type = 'password';
        });
        document.querySelectorAll('.toggle-password-btn i').forEach(ico => {
            ico.className = 'fa-solid fa-eye';
        });
        
        showToast('Logged in successfully! Starting career guidance onboarding.');
        document.getElementById('loginForm').reset();
        checkSession();
    } catch (err) {
        showToast(err.message, 'error');
    }
});

document.getElementById('logoutBtn').addEventListener('click', () => {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    localStorage.removeItem('hasResume');
    localStorage.removeItem('careerInterest');
    
    appState.token = null;
    appState.username = null;
    appState.hasResume = false;
    appState.careerInterest = null;
    appState.profile = null;
    appState.analysis = null;
    appState.selectedFile = null;
    
    // Reset chat history
    resetChatHistory();
    
    // Reset file upload inputs and UI state
    if (selectedFileBadge) selectedFileBadge.style.display = 'none';
    if (uploadResumeBtn) uploadResumeBtn.disabled = true;
    if (fileInput) fileInput.value = '';
    
    // Reset password visibility fields and icons to hidden
    document.querySelectorAll('.password-input-container input').forEach(inp => {
        inp.type = 'password';
    });
    document.querySelectorAll('.toggle-password-btn i').forEach(ico => {
        ico.className = 'fa-solid fa-eye';
    });
    
    showToast('Logged out successfully.');
    checkSession();
});

// ----------------- WIZARD FLOW -----------------

// Drag & Drop
const dropArea = document.getElementById('dropArea');
const fileInput = document.getElementById('fileInput');
const selectedFileBadge = document.getElementById('selectedFileBadge');
const selectedFileName = document.getElementById('selectedFileName');
const uploadResumeBtn = document.getElementById('uploadResumeBtn');
const fileTypeIcon = document.getElementById('fileTypeIcon');

['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
    dropArea.addEventListener(eventName, preventDefaults, false);
});
function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

['dragenter', 'dragover'].forEach(eventName => {
    dropArea.addEventListener(eventName, () => dropArea.style.borderColor = 'var(--primary)', false);
});
['dragleave', 'drop'].forEach(eventName => {
    dropArea.addEventListener(eventName, () => dropArea.style.borderColor = 'var(--border-glass)', false);
});

dropArea.addEventListener('drop', handleDrop, false);
function handleDrop(e) {
    const dt = e.dataTransfer;
    const files = dt.files;
    if (files.length) handleFileSelect(files[0]);
}

fileInput.addEventListener('change', (e) => {
    if (fileInput.files.length) handleFileSelect(fileInput.files[0]);
});

function handleFileSelect(file) {
    const extension = file.name.split('.').pop().toLowerCase();
    if (extension !== 'pdf' && extension !== 'docx') {
        showToast('Invalid file format. Upload PDF or DOCX.', 'error');
        return;
    }
    appState.selectedFile = file;
    selectedFileName.innerText = file.name;
    
    // Style icon
    if (extension === 'docx') {
        fileTypeIcon.className = 'fa-solid fa-file-word';
        fileTypeIcon.style.color = '#2b579a';
    } else {
        fileTypeIcon.className = 'fa-solid fa-file-pdf';
        fileTypeIcon.style.color = '#ef4444';
    }
    
    selectedFileBadge.style.display = 'inline-flex';
    uploadResumeBtn.disabled = false;
}

// Upload File API
uploadResumeBtn.addEventListener('click', async () => {
    if (!appState.selectedFile) return;
    
    uploadResumeBtn.innerHTML = 'Parsing Resume <i class="fa-solid fa-circle-notch fa-spin"></i>';
    uploadResumeBtn.disabled = true;
    
    const formData = new FormData();
    formData.append('file', appState.selectedFile);
    
    const headers = {};
    if (appState.token) {
        headers['Authorization'] = `Bearer ${appState.token}`;
    }
    const apiKey = localStorage.getItem('gemini_api_key');
    if (apiKey) {
        headers['X-Gemini-Key'] = apiKey;
    }
    
    try {
        const response = await fetch(`${API_BASE}/resume/upload`, {
            method: 'POST',
            headers: headers,
            body: formData
        });
        
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || 'Resume parsing failed');
        
        appState.profile = data;
        appState.hasResume = true;
        localStorage.setItem('hasResume', 'true');
        
        showToast('Resume parsed successfully!');
        populateProfileForm(data);
        showWizardStep(2);
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        uploadResumeBtn.innerHTML = 'Extract Profile <i class="fa-solid fa-wand-magic-sparkles"></i>';
        uploadResumeBtn.disabled = false;
    }
});

function populateProfileForm(profile) {
    document.getElementById('profName').value = profile.name || '';
    document.getElementById('profEmail').value = profile.email || '';
    document.getElementById('profPhone').value = profile.phone || '';
    document.getElementById('profLinkedin').value = profile.linkedin || '';
    document.getElementById('profGithub').value = profile.github || '';
    
    document.getElementById('profSkills').value = (profile.skills || []).join(', ');
    document.getElementById('profEducation').value = (profile.education || []).join('\n');
    document.getElementById('profProjects').value = (profile.projects || []).join('\n');
    document.getElementById('profExperience').value = (profile.experience || []).join('\n');
    document.getElementById('profCertifications').value = (profile.certifications || []).join('\n');
}

// Back buttons
document.getElementById('backToStep1').addEventListener('click', () => showWizardStep(1));
document.getElementById('backToStep2').addEventListener('click', () => showWizardStep(2));

// Save Profile form Step 2
document.getElementById('profileForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const updatedProfile = {
        name: document.getElementById('profName').value.trim(),
        email: document.getElementById('profEmail').value.trim(),
        phone: document.getElementById('profPhone').value.trim(),
        linkedin: document.getElementById('profLinkedin').value.trim(),
        github: document.getElementById('profGithub').value.trim(),
        skills: document.getElementById('profSkills').value.split(',').map(s => s.trim()).filter(Boolean),
        education: document.getElementById('profEducation').value.split('\n').map(s => s.trim()).filter(Boolean),
        projects: document.getElementById('profProjects').value.split('\n').map(s => s.trim()).filter(Boolean),
        experience: document.getElementById('profExperience').value.split('\n').map(s => s.trim()).filter(Boolean),
        certifications: document.getElementById('profCertifications').value.split('\n').map(s => s.trim()).filter(Boolean)
    };
    
    try {
        const response = await fetch(`${API_BASE}/resume/profile/update`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify(updatedProfile)
        });
        
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || 'Failed to update profile');
        
        appState.profile = updatedProfile;
        showToast('Profile reviewed and saved.');
        showWizardStep(3);
    } catch (err) {
        showToast(err.message, 'error');
    }
});

// Step 3 Career selection cards
let selectedCareer = null;
document.querySelectorAll('.career-card').forEach(card => {
    card.addEventListener('click', () => {
        document.querySelectorAll('.career-card').forEach(c => c.classList.remove('selected'));
        card.classList.add('selected');
        selectedCareer = card.dataset.career;
        document.getElementById('completeOnboardingBtn').disabled = false;
    });
});

document.getElementById('completeOnboardingBtn').addEventListener('click', async () => {
    if (!selectedCareer) return;
    
    document.getElementById('completeOnboardingBtn').innerHTML = 'Analyzing Path <i class="fa-solid fa-circle-notch fa-spin"></i>';
    document.getElementById('completeOnboardingBtn').disabled = true;
    
    try {
        const response = await fetch(`${API_BASE}/resume/analyze`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify({ career: selectedCareer })
        });
        
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || 'Analysis generation failed');
        
        appState.careerInterest = selectedCareer;
        appState.analysis = data;
        localStorage.setItem('careerInterest', selectedCareer);
        
        showToast('AI analysis completed successfully!');
        loadDashboard();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        document.getElementById('completeOnboardingBtn').innerHTML = 'Generate Insights <i class="fa-solid fa-chart-pie"></i>';
        document.getElementById('completeOnboardingBtn').disabled = false;
    }
});

// ----------------- DASHBOARD PANEL MANAGEMENT -----------------

async function loadDashboard() {
    showView('dashboardSection');
    
    // Fetch profile and analysis if not already locally cached
    if (!appState.profile || !appState.analysis) {
        try {
            // Load Profile
            let profileRes = await fetch(`${API_BASE}/resume/profile`, { headers: getHeaders() });
            if (profileRes.ok) {
                appState.profile = await profileRes.json();
            } else {
                // profile missing - go back to upload
                appState.hasResume = false;
                checkSession();
                return;
            }
            
            // Load Analysis
            let analyzeRes = await fetch(`${API_BASE}/resume/analyze`, {
                method: 'POST',
                headers: getHeaders(),
                body: JSON.stringify({ career: appState.careerInterest })
            });
            if (analyzeRes.ok) {
                appState.analysis = await analyzeRes.json();
            }
        } catch (err) {
            showToast('Error fetching analysis details', 'error');
            return;
        }
    }
    
    populateDashboardUI();
    showPanel('panelOverview', 'menuOverview');
}

function populateDashboardUI() {
    const analysis = appState.analysis;
    const profile = appState.profile;
    
    // Header tags
    document.getElementById('sidebarCareer').innerText = appState.careerInterest;
    document.getElementById('overviewTargetCareer').innerText = appState.careerInterest;
    document.getElementById('skillGapPathName').innerText = appState.careerInterest;
    
    // Scores
    document.getElementById('atsScoreVal').innerText = analysis.ats_score;
    document.getElementById('readinessScoreVal').innerText = analysis.readiness_scores.readiness_score;
    
    // Score Breakdowns
    document.getElementById('metricsResume').innerText = `${analysis.readiness_scores.resume_quality}%`;
    document.getElementById('metricsSkills').innerText = `${analysis.readiness_scores.skill_match}%`;
    document.getElementById('metricsProjects').innerText = `${analysis.readiness_scores.project_strength}%`;
    
    document.getElementById('matchSkillsCount').innerText = analysis.skill_gap.matching.length;
    document.getElementById('missingSkillsCount').innerText = analysis.skill_gap.missing.length;
    
    // Charts
    renderGaugeChart('atsChart', analysis.ats_score, '#6366f1');
    renderGaugeChart('readinessChart', analysis.readiness_scores.readiness_score, '#8b5cf6');
    renderSkillsPieChart('skillsPieChart', analysis.skill_gap.matching.length, analysis.skill_gap.missing.length);
    
    // Skills gap tags listing
    const skillsContainer = document.getElementById('skillComparisonContainer');
    skillsContainer.innerHTML = '';
    
    analysis.skill_gap.matching.forEach(s => {
        const span = document.createElement('span');
        span.className = 'skill-tag match';
        span.innerHTML = `<i class="fa-solid fa-circle-check"></i> ${s}`;
        skillsContainer.appendChild(span);
    });
    
    analysis.skill_gap.missing.forEach(s => {
        const span = document.createElement('span');
        span.className = 'skill-tag missing';
        span.innerHTML = `<i class="fa-solid fa-triangle-exclamation"></i> ${s}`;
        skillsContainer.appendChild(span);
    });
    
    // Suggestions
    const suggestionsContainer = document.getElementById('suggestionsContainer');
    suggestionsContainer.innerHTML = '';
    analysis.suggestions.forEach(s => {
        const item = document.createElement('div');
        let iconClass = 'warning';
        let faIcon = 'fa-triangle-exclamation';
        
        if (s.toLowerCase().includes('format') || s.toLowerCase().includes('section')) {
            iconClass = 'danger';
            faIcon = 'fa-file-circle-exclamation';
        } else if (s.toLowerCase().includes('perfect')) {
            iconClass = 'check';
            faIcon = 'fa-circle-check';
        }
        
        item.className = `checklist-item ${iconClass}`;
        item.innerHTML = `<i class="fa-solid ${faIcon}"></i> <span>${s}</span>`;
        suggestionsContainer.appendChild(item);
    });
    
    // Roadmap Timeline
    const timelineContainer = document.getElementById('roadmapTimeline');
    timelineContainer.innerHTML = '';
    analysis.roadmap.forEach((phase) => {
        const item = document.createElement('div');
        let statusClass = phase.status.toLowerCase().replace(' ', '');
        let displayStatus = phase.status;
        
        let focusHtml = '';
        if (phase.missing_skills_focused.length > 0) {
            focusHtml = `
                <div class="roadmap-focus">
                    <span class="roadmap-focus-label">Missing Skills Focus:</span>
                    ${phase.missing_skills_focused.map(s => `<span class="skill-tag missing" style="padding: 2px 8px; font-size: 0.7rem;">${s}</span>`).join('')}
                </div>
            `;
        }
        
        item.className = `timeline-item ${statusClass}`;
        item.innerHTML = `
            <div class="timeline-marker"></div>
            <div class="timeline-content">
                <div class="timeline-header">
                    <span class="timeline-phase">${phase.phase}</span>
                    <span class="timeline-status ${statusClass}">${displayStatus}</span>
                </div>
                <h4 class="timeline-title">${phase.title}</h4>
                <p class="timeline-description">${phase.topic}</p>
                ${focusHtml}
            </div>
        `;
        timelineContainer.appendChild(item);
    });
    
    // Jobs recommendations cards list
    const jobsListContainer = document.getElementById('jobsListContainer');
    jobsListContainer.innerHTML = '';
    analysis.jobs.forEach(job => {
        const card = document.createElement('div');
        card.className = 'job-card';
        card.innerHTML = `
            <div class="job-header">
                <h3 class="job-title">${job.title}</h3>
                <span class="job-salary-pred">${analysis.salaries.predicted_fresher_offer}</span>
            </div>
            <p class="job-desc">${job.desc}</p>
            <div class="job-meta">
                <div style="margin-bottom: 6px;"><strong style="color:var(--text-primary);">Skills Required:</strong> ${job.skills.join(', ')}</div>
                <div><strong style="color:var(--text-primary);">Eligibility:</strong> ${job.eligibility}</div>
            </div>
        `;
        jobsListContainer.appendChild(card);
    });
    
    // Salaries widget
    document.getElementById('predictedSalaryOffer').innerText = analysis.salaries.predicted_fresher_offer;
    document.getElementById('fresherSalaryBaseline').innerText = analysis.salaries.fresher;
    document.getElementById('midSalaryBaseline').innerText = analysis.salaries.mid;
    document.getElementById('seniorSalaryBaseline').innerText = analysis.salaries.senior;

    // Populate Interview Role Dropdown
    const roleSelect = document.getElementById('interviewRoleSelect');
    roleSelect.innerHTML = '';
    analysis.jobs.forEach(job => {
        const opt = document.createElement('option');
        opt.value = job.title;
        opt.innerText = job.title;
        roleSelect.appendChild(opt);
    });

    // Render Job Match Widget (Step 12)
    const jobMatchContainer = document.getElementById('jobMatchPercentagesContainer');
    jobMatchContainer.innerHTML = '';
    if (analysis.job_matches && analysis.job_matches.length > 0) {
        analysis.job_matches.forEach(match => {
            const row = document.createElement('div');
            row.style.marginBottom = '8px';
            
            let missingHtml = 'None';
            if (match.missing_skills.length > 0) {
                missingHtml = match.missing_skills.map(s => `<span style="color:var(--accent-danger); font-weight:500;">${s}</span>`).join(', ');
            }
            
            row.innerHTML = `
                <div style="display:flex; justify-content:space-between; margin-bottom:4px; font-size:0.9rem;">
                    <strong>${match.title}</strong>
                    <span style="font-weight:600; color:var(--primary);">${match.match_percentage}% Match</span>
                </div>
                <div style="height:8px; background:rgba(255,255,255,0.05); border-radius:4px; overflow:hidden; margin-bottom:4px;">
                    <div style="height:100%; width:${match.match_percentage}%; background:linear-gradient(to right, var(--primary), var(--secondary)); border-radius:4px;"></div>
                </div>
                <div style="font-size:0.75rem; color:var(--text-muted);">
                    <strong>Matching Skills:</strong> ${match.matching_skills.join(', ') || 'None'} | 
                    <strong>Missing Skills:</strong> ${missingHtml}
                </div>
            `;
            jobMatchContainer.appendChild(row);
        });
    } else {
        jobMatchContainer.innerHTML = '<div style="font-size:0.85rem; color:var(--text-muted);">No job matching details available.</div>';
    }
    
    // Load stored interview results if available
    if (profile.interview) {
        document.getElementById('interviewOverallScore').innerText = profile.interview.overall_score;
        document.getElementById('interviewTechScore').innerText = profile.interview.technical_score;
        document.getElementById('interviewCommScore').innerText = profile.interview.communication_score;
        document.getElementById('interviewConfScore').innerText = profile.interview.confidence_score;
        
        renderGaugeChart('interviewOverallChart', profile.interview.overall_score, '#10b981');
        renderGaugeChart('interviewTechChart', profile.interview.technical_score, '#6366f1');
        renderGaugeChart('interviewCommChart', profile.interview.communication_score, '#8b5cf6');
        renderGaugeChart('interviewConfChart', profile.interview.confidence_score, '#f59e0b');
        
        const feedbackContainer = document.getElementById('interviewFeedbackContainer');
        feedbackContainer.innerHTML = '';
        profile.interview.suggestions.forEach(s => {
            const item = document.createElement('div');
            item.className = 'checklist-item warning';
            item.innerHTML = `<i class="fa-solid fa-lightbulb"></i> <span>${s}</span>`;
            feedbackContainer.appendChild(item);
        });
        
        document.getElementById('interviewSetupScreen').style.display = 'none';
        document.getElementById('interviewActiveScreen').style.display = 'none';
        document.getElementById('interviewResultScreen').style.display = 'block';
    } else {
        document.getElementById('interviewSetupScreen').style.display = 'block';
        document.getElementById('interviewActiveScreen').style.display = 'none';
        document.getElementById('interviewResultScreen').style.display = 'none';
    }
}

// Dashboard tab switching
function showPanel(panelId, menuItemId) {
    // Hide all panels
    ['panelOverview', 'panelRoadmap', 'panelJobs', 'panelChat', 'panelInterview'].forEach(id => {
        document.getElementById(id).style.display = 'none';
    });
    // Show active panel
    document.getElementById(panelId).style.display = 'grid';
    
    // Toggle active classes on sidebar menu items
    document.querySelectorAll('.sidebar-item').forEach(item => {
        item.classList.remove('active');
    });
    document.getElementById(menuItemId).classList.add('active');
}

document.getElementById('menuOverview').addEventListener('click', () => showPanel('panelOverview', 'menuOverview'));
document.getElementById('menuRoadmap').addEventListener('click', () => showPanel('panelRoadmap', 'menuRoadmap'));
document.getElementById('menuJobs').addEventListener('click', () => showPanel('panelJobs', 'menuJobs'));
document.getElementById('menuInterview').addEventListener('click', () => showPanel('panelInterview', 'menuInterview'));
document.getElementById('menuChat').addEventListener('click', () => showPanel('panelChat', 'menuChat'));

// Header Buttons
document.getElementById('reuploadResumeBtn').addEventListener('click', () => {
    showView('wizardSection');
    showWizardStep(1);
});
document.getElementById('changeTargetBtn').addEventListener('click', () => {
    showView('wizardSection');
    showWizardStep(3);
});

// ----------------- CHART RENDER HELPER -----------------
function renderGaugeChart(canvasId, value, color) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    
    if (window.charts[canvasId]) {
        window.charts[canvasId].destroy();
    }
    
    window.charts[canvasId] = new Chart(ctx, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [value, 100 - value],
                backgroundColor: [color, 'rgba(255, 255, 255, 0.05)'],
                borderWidth: 0,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '82%',
            circumference: 180,
            rotation: 270,
            plugins: {
                legend: { display: false },
                tooltip: { enabled: false }
            }
        }
    });
}

function renderSkillsPieChart(canvasId, matchingCount, missingCount) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    
    if (window.charts[canvasId]) {
        window.charts[canvasId].destroy();
    }
    
    window.charts[canvasId] = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: ['Matching', 'Missing'],
            datasets: [{
                data: [matchingCount, missingCount],
                backgroundColor: ['#10b981', '#ef4444'],
                borderWidth: 1,
                borderColor: 'var(--border-glass)'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            }
        }
    });
}

// ----------------- CHATBOT HANDLERS -----------------
const sendChatBtn = document.getElementById('sendChatBtn');
const chatInputMessage = document.getElementById('chatInputMessage');
const chatHistoryBox = document.getElementById('chatHistoryBox');

sendChatBtn.addEventListener('click', sendChatMessage);
chatInputMessage.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendChatMessage();
});

async function sendChatMessage() {
    const text = chatInputMessage.value.trim();
    if (!text) return;
    
    // Append User Message
    appendMessage(text, 'user');
    chatInputMessage.value = '';
    
    // Typing placeholder
    const typingIndicator = appendMessage('AI advisor typing...', 'bot typing');
    
    try {
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify({ message: text })
        });
        
        const data = await response.json();
        typingIndicator.remove(); // Remove typing loader
        
        if (!response.ok) throw new Error(data.detail || 'Chatbot connection error');
        appendMessage(data.reply, 'bot');
    } catch (err) {
        typingIndicator.remove();
        appendMessage(`Could not contact advisor: ${err.message}`, 'bot error');
    }
}

function appendMessage(text, type) {
    const msg = document.createElement('div');
    msg.className = `chat-message ${type}`;
    // Simple markdown link converter
    let formattedText = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    formattedText = formattedText.replace(/\n/g, '<br>');
    msg.innerHTML = formattedText;
    chatHistoryBox.appendChild(msg);
    chatHistoryBox.scrollTop = chatHistoryBox.scrollHeight;
    return msg;
}

// ----------------- SETTINGS MODAL -----------------
const settingsModal = document.getElementById('settingsModal');
const settingsToggleBtn = document.getElementById('settingsToggleBtn');
const closeSettingsBtn = document.getElementById('closeSettingsBtn');
const saveApiKeyBtn = document.getElementById('saveApiKeyBtn');
const clearApiKeyBtn = document.getElementById('clearApiKeyBtn');
const geminiApiKeyInput = document.getElementById('geminiApiKeyInput');

settingsToggleBtn.addEventListener('click', () => {
    const currentKey = localStorage.getItem('gemini_api_key') || '';
    geminiApiKeyInput.value = currentKey;
    settingsModal.classList.add('active');
});

closeSettingsBtn.addEventListener('click', () => {
    settingsModal.classList.remove('active');
});

settingsModal.addEventListener('click', (e) => {
    if (e.target === settingsModal) {
        settingsModal.classList.remove('active');
    }
});

saveApiKeyBtn.addEventListener('click', () => {
    const key = geminiApiKeyInput.value.trim();
    if (key) {
        localStorage.setItem('gemini_api_key', key);
        showToast('Gemini API Key saved successfully.');
    } else {
        localStorage.removeItem('gemini_api_key');
        showToast('Gemini API Key cleared.');
    }
    settingsModal.classList.remove('active');
    updateGeminiBadge();
});

clearApiKeyBtn.addEventListener('click', () => {
    localStorage.removeItem('gemini_api_key');
    geminiApiKeyInput.value = '';
    showToast('Gemini API Key cleared.');
    settingsModal.classList.remove('active');
    updateGeminiBadge();
});

// ----------------- THEME SWITCHER -----------------
const themeToggleBtn = document.getElementById('themeToggleBtn');
let currentTheme = localStorage.getItem('theme') || 'dark';

document.documentElement.setAttribute('data-theme', currentTheme);
updateThemeIcon();

themeToggleBtn.addEventListener('click', () => {
    currentTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', currentTheme);
    localStorage.setItem('theme', currentTheme);
    updateThemeIcon();
    
    // Force charts repaint to adapt colors
    if (appState.analysis) {
        setTimeout(populateDashboardUI, 100);
    }
});

function updateThemeIcon() {
    const icon = themeToggleBtn.querySelector('i');
    if (currentTheme === 'dark') {
        icon.className = 'fa-solid fa-sun';
    } else {
        icon.className = 'fa-solid fa-moon';
    }
}

// ----------------- AI MOCK INTERVIEW CONTROLLERS -----------------
let interviewState = {
    role: '',
    questions: [],
    answers: [],
    currentIndex: 0,
    recognition: null,
    isListening: false
};

// Start Interview
document.getElementById('startInterviewBtn').addEventListener('click', async () => {
    const role = document.getElementById('interviewRoleSelect').value;
    if (!role) return;
    
    const btn = document.getElementById('startInterviewBtn');
    btn.innerHTML = 'Loading questions <i class="fa-solid fa-circle-notch fa-spin"></i>';
    btn.disabled = true;
    
    try {
        const res = await fetch(`${API_BASE}/interview/start`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify({ role })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Failed to start interview');
        
        interviewState.role = data.role;
        interviewState.questions = data.questions;
        interviewState.answers = ['', '', ''];
        interviewState.currentIndex = 0;
        
        document.getElementById('activeInterviewRole').innerText = data.role;
        showInterviewQuestion(0);
        
        document.getElementById('interviewSetupScreen').style.display = 'none';
        document.getElementById('interviewActiveScreen').style.display = 'block';
        document.getElementById('interviewResultScreen').style.display = 'none';
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        btn.innerHTML = 'Start Mock Interview <i class="fa-solid fa-play"></i>';
        btn.disabled = false;
    }
});

function showInterviewQuestion(index) {
    interviewState.currentIndex = index;
    document.getElementById('interviewQuestionNumber').innerText = `Question ${index + 1} of 3`;
    document.getElementById('interviewQuestionText').innerText = interviewState.questions[index];
    document.getElementById('interviewAnswerInput').value = interviewState.answers[index];
    
    const nextBtn = document.getElementById('nextQuestionBtn');
    if (index === 2) {
        nextBtn.innerHTML = 'Submit Interview & Finish <i class="fa-solid fa-square-check"></i>';
    } else {
        nextBtn.innerHTML = 'Submit Answer & Next <i class="fa-solid fa-arrow-right"></i>';
    }
    
    stopVoiceRecognition();
}

// Speak Question aloud (Text-to-Speech)
document.getElementById('speakQuestionBtn').addEventListener('click', () => {
    const text = document.getElementById('interviewQuestionText').innerText;
    if (!text || text === '...') return;
    
    window.speechSynthesis.cancel(); // Stop active voice
    
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.95;
    
    const voices = window.speechSynthesis.getVoices();
    const engVoice = voices.find(v => v.lang.includes('en-'));
    if (engVoice) utterance.voice = engVoice;
    
    window.speechSynthesis.speak(utterance);
});

// Speech Recognition (Speech-to-Text)
const voiceBtn = document.getElementById('voiceRecognitionBtn');
const voiceMsg = document.getElementById('voiceStatusMsg');
const answerInput = document.getElementById('interviewAnswerInput');

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if (SpeechRecognition) {
    interviewState.recognition = new SpeechRecognition();
    interviewState.recognition.continuous = true;
    interviewState.recognition.interimResults = false;
    interviewState.recognition.lang = 'en-US';
    
    interviewState.recognition.onstart = () => {
        interviewState.isListening = true;
        voiceBtn.innerHTML = '<i class="fa-solid fa-microphone-slash"></i> Stop Voice Input';
        voiceBtn.style.borderColor = 'var(--accent-danger)';
        voiceBtn.style.color = 'var(--accent-danger)';
        voiceMsg.style.display = 'block';
    };
    
    interviewState.recognition.onresult = (event) => {
        const resultIndex = event.resultIndex;
        const transcript = event.results[resultIndex][0].transcript;
        answerInput.value = (answerInput.value + ' ' + transcript).trim();
    };
    
    interviewState.recognition.onerror = (event) => {
        console.error("Speech recognition error:", event.error);
        stopVoiceRecognition();
    };
    
    interviewState.recognition.onend = () => {
        stopVoiceRecognition();
    };
} else {
    voiceBtn.title = "Web Speech API not supported in this browser";
    voiceBtn.style.opacity = '0.5';
}

voiceBtn.addEventListener('click', () => {
    if (!interviewState.recognition) {
        showToast('Speech-to-text is not supported in this browser. Please type your answer.', 'error');
        return;
    }
    if (interviewState.isListening) {
        stopVoiceRecognition();
    } else {
        startVoiceRecognition();
    }
});

function startVoiceRecognition() {
    if (interviewState.recognition && !interviewState.isListening) {
        try {
            interviewState.recognition.start();
        } catch(e) {
            console.error(e);
        }
    }
}

function stopVoiceRecognition() {
    if (interviewState.recognition && interviewState.isListening) {
        try {
            interviewState.recognition.stop();
        } catch(e) {
            console.error(e);
        }
    }
    interviewState.isListening = false;
    if (voiceBtn) {
        voiceBtn.innerHTML = '<i class="fa-solid fa-microphone"></i> Start Voice Input';
        voiceBtn.style.borderColor = 'rgba(99, 102, 241, 0.3)';
        voiceBtn.style.color = 'var(--primary)';
    }
    if (voiceMsg) {
        voiceMsg.style.display = 'none';
    }
}

// Next / Submit Question
document.getElementById('nextQuestionBtn').addEventListener('click', async () => {
    const answerText = answerInput.value.trim();
    if (!answerText) {
        showToast('Please provide an answer (type or speak) before moving forward.', 'error');
        return;
    }
    
    interviewState.answers[interviewState.currentIndex] = answerText;
    stopVoiceRecognition();
    
    if (interviewState.currentIndex < 2) {
        showInterviewQuestion(interviewState.currentIndex + 1);
    } else {
        const nextBtn = document.getElementById('nextQuestionBtn');
        nextBtn.innerHTML = 'Evaluating answers <i class="fa-solid fa-circle-notch fa-spin"></i>';
        nextBtn.disabled = true;
        
        try {
            const res = await fetch(`${API_BASE}/interview/evaluate`, {
                method: 'POST',
                headers: getHeaders(),
                body: JSON.stringify({
                    role: interviewState.role,
                    questions: interviewState.questions,
                    answers: interviewState.answers
                })
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Evaluation failed');
            
            // Render results
            document.getElementById('interviewOverallScore').innerText = data.overall_score;
            document.getElementById('interviewTechScore').innerText = data.technical_score;
            document.getElementById('interviewCommScore').innerText = data.communication_score;
            document.getElementById('interviewConfScore').innerText = data.confidence_score;
            
            renderGaugeChart('interviewOverallChart', data.overall_score, '#10b981');
            renderGaugeChart('interviewTechChart', data.technical_score, '#6366f1');
            renderGaugeChart('interviewCommChart', data.communication_score, '#8b5cf6');
            renderGaugeChart('interviewConfChart', data.confidence_score, '#f59e0b');
            
            // Render suggestions
            const feedbackContainer = document.getElementById('interviewFeedbackContainer');
            feedbackContainer.innerHTML = '';
            data.suggestions.forEach(s => {
                const item = document.createElement('div');
                item.className = 'checklist-item warning';
                item.innerHTML = `<i class="fa-solid fa-lightbulb"></i> <span>${s}</span>`;
                feedbackContainer.appendChild(item);
            });
            
            // Clear local cache to force reload dashboard data
            appState.profile = null;
            appState.analysis = null;
            
            document.getElementById('interviewSetupScreen').style.display = 'none';
            document.getElementById('interviewActiveScreen').style.display = 'none';
            document.getElementById('interviewResultScreen').style.display = 'block';
            
            showToast('Mock Interview completed and evaluated!');
        } catch(err) {
            showToast(err.message, 'error');
        } finally {
            nextBtn.innerHTML = 'Submit Answer & Next <i class="fa-solid fa-arrow-right"></i>';
            nextBtn.disabled = false;
        }
    }
 });

 // Retry Interview
 document.getElementById('restartInterviewBtn').addEventListener('click', () => {
     document.getElementById('interviewSetupScreen').style.display = 'block';
     document.getElementById('interviewActiveScreen').style.display = 'none';
     document.getElementById('interviewResultScreen').style.display = 'none';
 });

// On start check session
checkSession();
