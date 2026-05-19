// Main JavaScript for EDtech Platform
// API Base URL
const API_BASE = '';

// Store JWT token
let accessToken = localStorage.getItem('access_token');

// Helper function for API calls
async function apiCall(endpoint, method = 'GET', data = null) {
    const headers = {
        'Content-Type': 'application/json'
    };
    
    if (accessToken) {
        headers['Authorization'] = `Bearer ${accessToken}`;
    }
    
    const options = {
        method: method,
        headers: headers
    };
    
    if (data && method !== 'GET') {
        options.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        const result = await response.json();
        
        if (!response.ok) {
            if (response.status === 401) {
                logout();
                window.location.href = '/login';
            }
            throw new Error(result.error || 'API call failed');
        }
        
        return result;
    } catch (error) {
        console.error('API Error:', error);
        showNotification(error.message, 'error');
        throw error;
    }
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem;
        background: ${type === 'error' ? '#EF4444' : type === 'success' ? '#10B981' : '#4F46E5'};
        color: white;
        border-radius: 8px;
        z-index: 10000;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Login handler
async function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    
    try {
        const result = await apiCall('/auth/login', 'POST', { email, password });
        
        accessToken = result.access_token;
        localStorage.setItem('access_token', accessToken);
        localStorage.setItem('user', JSON.stringify(result.user));
        
        showNotification('Login successful!', 'success');
        
        const role = result.user.role;
        if (role === 'student') {
            window.location.href = '/student-dashboard';
        } else if (role === 'company') {
            window.location.href = '/company-dashboard';
        } else if (role === 'admin') {
            window.location.href = '/admin-dashboard';
        } else {
            window.location.href = '/';
        }
    } catch (error) {
        showNotification(error.message, 'error');
    }
}

// Register handler
async function handleRegister(event) {
    event.preventDefault();
    
    const name = document.getElementById('name').value;
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirm_password').value;
    
    if (password !== confirmPassword) {
        showNotification('Passwords do not match', 'error');
        return;
    }
    
    const roleBtn = document.querySelector('.role-btn.active');
    const role = roleBtn ? roleBtn.dataset.role : 'student';
    
    const data = {
        name: name,
        email: email,
        password: password,
        role: role
    };
    
    if (role === 'student') {
        data.student_details = {
            university: document.getElementById('university').value,
            major: document.getElementById('major').value,
            graduation_year: document.getElementById('graduation_year').value
        };
    } else if (role === 'company') {
        data.company_details = {
            company_name: document.getElementById('company_name').value,
            industry: document.getElementById('industry').value,
            website: document.getElementById('website').value
        };
    }
    
    try {
        await apiCall('/auth/register', 'POST', data);
        showNotification('Registration successful! Please login.', 'success');
        setTimeout(() => {
            window.location.href = '/login';
        }, 2000);
    } catch (error) {
        showNotification(error.message, 'error');
    }
}

// Logout function
function logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    accessToken = null;
    showNotification('Logged out successfully', 'success');
    window.location.href = '/';
}

// Load student dashboard
async function loadStudentDashboard() {
    try {
        const profile = await apiCall('/auth/profile', 'GET');
        document.getElementById('studentName').textContent = profile.user.name;
        
        const stats = await apiCall('/evaluations/dashboard/stats', 'GET');
        document.getElementById('completedTasks').textContent = stats.stats.completed_tasks || 0;
        document.getElementById('overallRating').textContent = stats.stats.overall_rating?.toFixed(1) || '0.0';
        document.getElementById('totalPoints').textContent = stats.stats.total_points || 0;
        document.getElementById('skillScore').textContent = stats.stats.overall_rating ? Math.round(stats.stats.overall_rating * 20) : 0;
        
        const tasks = await apiCall('/tasks', 'GET');
        displayTasks(tasks.tasks);
        
        const submissions = await apiCall('/submissions/my-submissions', 'GET');
        displaySubmissions(submissions.submissions);
        
        const skillProfile = await apiCall(`/evaluations/student/${profile.user.id}/skill-profile`, 'GET');
        displaySkillProfile(skillProfile);
        
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

function displayTasks(tasks) {
    const container = document.getElementById('tasksList');
    if (!tasks || tasks.length === 0) {
        container.innerHTML = '<div class="no-data">No tasks available at the moment.</div>';
        return;
    }
    
    container.innerHTML = tasks.map(task => `
        <div class="task-card">
            <div class="task-header">
                <div>
                    <div class="task-title">${escapeHtml(task.title)}</div>
                    <div class="task-company">Posted by: ${escapeHtml(task.company_name)}</div>
                </div>
                <span class="task-badge badge-${task.difficulty}">${task.difficulty}</span>
            </div>
            <div class="task-description">${escapeHtml(task.description.substring(0, 200))}...</div>
            <div class="task-footer">
                <div>
                    <span>⏱️ ${task.duration_days} days</span>
                    <span style="margin-left: 1rem;">⭐ ${task.points} points</span>
                </div>
                <button class="btn btn-primary" onclick="openSubmitModal(${task.id}, '${escapeHtml(task.title)}')">
                    Submit Task
                </button>
            </div>
        </div>
    `).join('');
}

function displaySubmissions(submissions) {
    const container = document.getElementById('submissionsList');
    if (!submissions || submissions.length === 0) {
        container.innerHTML = '<div class="no-data">No submissions yet.</div>';
        return;
    }
    
    container.innerHTML = submissions.map(sub => `
        <div class="submission-card">
            <div class="submission-header">
                <div class="submission-title">${escapeHtml(sub.task_title)}</div>
                <span class="status-badge status-${sub.status}">${sub.status}</span>
            </div>
            <div>Company: ${escapeHtml(sub.company_name)}</div>
            <div>Submitted: ${new Date(sub.submitted_at).toLocaleDateString()}</div>
            ${sub.status === 'approved' ? '<div class="success-message">✓ Task Approved!</div>' : ''}
            ${sub.status === 'needs_revision' ? '<div class="warning-message">⚠️ Needs Revision</div>' : ''}
        </div>
    `).join('');
}

function displaySkillProfile(profile) {
    const container = document.getElementById('skillProfileContent');
    if (!profile || !profile.skill_profile) {
        container.innerHTML = '<div class="no-data">No skill profile available yet. Complete tasks to build your profile!</div>';
        return;
    }
    
    const skillProfile = profile.skill_profile;
    const skills = skillProfile.skills_verified || [];
    
    container.innerHTML = `
        <div class="skill-profile-header">
            <h3>Verified Skill Profile</h3>
            <div class="profile-stats">
                <div class="stat">
                    <div class="stat-label">Overall Rating</div>
                    <div class="stat-value">${skillProfile.overall_rating?.toFixed(1) || '0.0'}/5.0</div>
                </div>
                <div class="stat">
                    <div class="stat-label">Tasks Completed</div>
                    <div class="stat-value">${skillProfile.completed_tasks || 0}</div>
                </div>
                <div class="stat">
                    <div class="stat-label">Total Points</div>
                    <div class="stat-value">${skillProfile.total_points || 0}</div>
                </div>
            </div>
        </div>
        
        <div class="verified-skills">
            <h4>Verified Skills (${skills.length})</h4>
            ${skills.length > 0 ? `
                <div class="skills-list">
                    ${skills.map(skill => `
                        <div class="skill-item">
                            <div class="skill-name">${escapeHtml(skill.task)}</div>
                            <div class="skill-score">Score: ${skill.score}</div>
                        </div>
                    `).join('')}
                </div>
            ` : '<p>No verified skills yet. Complete tasks with high ratings to earn verified skills!</p>'}
        </div>
        
        <div class="evaluations">
            <h4>Recent Evaluations</h4>
            ${profile.evaluations && profile.evaluations.length > 0 ? 
                profile.evaluations.slice(0, 5).map(evalItem => `
                    <div class="evaluation-item">
                        <div class="eval-task">${escapeHtml(evalItem.task_title)}</div>
                        <div class="eval-rating">Rating: ${evalItem.rating}/5</div>
                        <div class="eval-feedback">${escapeHtml(evalItem.feedback || 'No feedback')}</div>
                    </div>
                `).join('')
            : '<p>No evaluations yet.</p>'}
        </div>
    `;
}

async function submitTask(event) {
    event.preventDefault();
    
    const taskId = document.getElementById('submitTaskId').value;
    const submissionText = document.getElementById('submission_text').value;
    const fileInput = document.getElementById('file');
    
    const formData = new FormData();
    formData.append('task_id', taskId);
    formData.append('submission_text', submissionText);
    if (fileInput.files[0]) {
        formData.append('file', fileInput.files[0]);
    }
    
    try {
        const response = await fetch(`${API_BASE}/submissions/`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${accessToken}`
            },
            body: formData
        });
        
        const result = await response.json();
        
        if (!response.ok) throw new Error(result.error);
        
        showNotification('Task submitted successfully!', 'success');
        closeModal();
        loadStudentDashboard();
    } catch (error) {
        showNotification(error.message, 'error');
    }
}

async function loadCompanyDashboard() {
    try {
        const profile = await apiCall('/auth/profile', 'GET');
        document.getElementById('companyName').textContent = profile.user.name;
        
        const stats = await apiCall('/evaluations/dashboard/stats', 'GET');
        document.getElementById('activeTasks').textContent = stats.stats.active_tasks || 0;
        document.getElementById('totalSubmissions').textContent = stats.stats.total_submissions_received || 0;
        document.getElementById('pendingReview').textContent = stats.stats.submissions_pending_review || 0;
        
        const tasks = await apiCall('/tasks/company', 'GET');
        displayCompanyTasks(tasks.tasks);
        
    } catch (error) {
        console.error('Error loading company dashboard:', error);
    }
}

function displayCompanyTasks(tasks) {
    const container = document.getElementById('companyTasksList');
    if (!tasks || tasks.length === 0) {
        container.innerHTML = '<div class="no-data">No tasks posted yet. Click "Post New Task" to get started.</div>';
        return;
    }
    
    container.innerHTML = tasks.map(task => `
        <div class="task-card">
            <div class="task-header">
                <div class="task-title">${escapeHtml(task.title)}</div>
                <div class="task-status ${task.is_active ? 'active' : 'inactive'}">
                    ${task.is_active ? 'Active' : 'Inactive'}
                </div>
            </div>
            <div class="task-description">${escapeHtml(task.description.substring(0, 150))}...</div>
            <div class="task-stats">
                <span>📊 ${task.submission_count || 0} submissions</span>
                <span>⏳ ${task.pending_reviews || 0} pending review</span>
                <span>⭐ ${task.points} points</span>
            </div>
            <div class="task-actions">
                <button class="btn btn-secondary" onclick="viewSubmissions(${task.id})">View Submissions</button>
                <button class="btn btn-danger" onclick="deleteTask(${task.id})">Delete</button>
            </div>
        </div>
    `).join('');
}

async function createTask(event) {
    event.preventDefault();
    
    const taskData = {
        title: document.getElementById('title').value,
        description: document.getElementById('description').value,
        category: document.getElementById('category').value,
        difficulty: document.getElementById('difficulty').value,
        duration_days: parseInt(document.getElementById('duration_days').value),
        points: parseInt(document.getElementById('points').value)
    };
    
    try {
        await apiCall('/tasks', 'POST', taskData);
        showNotification('Task posted successfully!', 'success');
        closePostTaskModal();
        loadCompanyDashboard();
    } catch (error) {
        showNotification(error.message, 'error');
    }
}

async function submitEvaluation(event) {
    event.preventDefault();
    
    const submissionId = document.getElementById('evaluateSubmissionId').value;
    const data = {
        rating: parseInt(document.getElementById('rating').value),
        skill_score: parseInt(document.getElementById('skill_score').value),
        feedback: document.getElementById('feedback').value
    };
    
    try {
        await apiCall(`/evaluations/submission/${submissionId}`, 'POST', data);
        showNotification('Evaluation submitted successfully! Skill profile updated.', 'success');
        closeEvaluateModal();
        loadCompanyDashboard();
    } catch (error) {
        showNotification(error.message, 'error');
    }
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showPostTaskModal() {
    document.getElementById('postTaskModal').style.display = 'block';
}

function closePostTaskModal() {
    document.getElementById('postTaskModal').style.display = 'none';
    document.getElementById('postTaskForm').reset();
}

function closeEvaluateModal() {
    document.getElementById('evaluateModal').style.display = 'none';
}

async function viewSubmissions(taskId) {
    try {
        const result = await apiCall(`/submissions/task/${taskId}`, 'GET');
        const submissions = result.submissions || [];
        
        if (submissions.length === 0) {
            showNotification('No submissions for this task yet', 'info');
            return;
        }
        
        const submissionsHtml = submissions.map(sub => `
            <div class="submission-card">
                <div><strong>Student:</strong> ${escapeHtml(sub.student_name)}</div>
                <div><strong>Submitted:</strong> ${new Date(sub.submitted_at).toLocaleString()}</div>
                <div><strong>Status:</strong> ${sub.status}</div>
                <div><strong>Submission:</strong> ${escapeHtml(sub.submission_text?.substring(0, 200))}...</div>
                ${sub.file_path ? `<div><a href="/${sub.file_path}" target="_blank">Download File</a></div>` : ''}
                ${sub.status === 'pending' ? 
                    `<button class="btn btn-primary" onclick="openEvaluateModal(${sub.id}, '${escapeHtml(sub.student_name)}')">
                        Evaluate
                    </button>` : 
                    '<div class="success-message">✓ Already Evaluated</div>'
                }
                <button class="btn btn-secondary" onclick="openOfferModal(${sub.id}, '${escapeHtml(sub.student_name)}')">
                    Send Job Offer
                </button>
            </div>
        `).join('');
        
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.style.display = 'block';
        modal.innerHTML = `
            <div class="modal-content large">
                <span class="close" onclick="this.parentElement.parentElement.remove()">&times;</span>
                <h2>Task Submissions</h2>
                <div class="submissions-list">${submissionsHtml}</div>
            </div>
        `;
        document.body.appendChild(modal);
        
    } catch (error) {
        showNotification(error.message, 'error');
    }
}

function openEvaluateModal(submissionId, studentName) {
    document.getElementById('evaluateSubmissionId').value = submissionId;
    document.getElementById('studentName').textContent = studentName;
    document.getElementById('evaluateModal').style.display = 'block';
}

function openOfferModal(submissionId, studentName) {
    document.getElementById('offerSubmissionId').value = submissionId;
    document.getElementById('offerStudentName').textContent = studentName;
    document.getElementById('offerMessage').value = `Hello ${studentName},\n\nWe reviewed your submission and would like to extend a job offer. Please reply to discuss next steps.\n\nBest regards,\n${document.getElementById('companyName').textContent}`;
    document.getElementById('offerModal').style.display = 'block';
}

async function submitOffer(event) {
    event.preventDefault();

    const submissionId = document.getElementById('offerSubmissionId').value;
    const message = document.getElementById('offerMessage').value.trim();

    if (!message) {
        showNotification('Please enter an offer message before sending.', 'error');
        return;
    }

    try {
        await apiCall(`/submissions/${submissionId}/offer`, 'POST', { message });
        showNotification('Job offer sent successfully!', 'success');
        closeOfferModal();
    } catch (error) {
        showNotification(error.message, 'error');
    }
}

function closeOfferModal() {
    document.getElementById('offerModal').style.display = 'none';
    document.getElementById('offerForm').reset();
}

async function deleteTask(taskId) {
    if (!confirm('Are you sure you want to delete this task? This action cannot be undone.')) return;
    
    try {
        await apiCall(`/tasks/${taskId}`, 'DELETE');
        showNotification('Task deleted successfully', 'success');
        loadCompanyDashboard();
    } catch (error) {
        showNotification(error.message, 'error');
    }
}

// Show/hide tabs
function showTab(event, tabName) {
    const contents = document.querySelectorAll('.tab-content');
    contents.forEach(content => {
        content.style.display = 'none';
    });
    
    const buttons = document.querySelectorAll('.tab-btn');
    buttons.forEach(btn => {
        btn.classList.remove('active');
    });
    
    const tabElement = document.getElementById(tabName);
    if (tabElement) {
        tabElement.style.display = 'block';
    }
    
    if (event && event.currentTarget) {
        event.currentTarget.classList.add('active');
    }
}

// Load submissions to review for company
async function loadSubmissionsToReview() {
    try {
        const tasks = await apiCall('/tasks/company', 'GET');
        const allSubmissions = [];
        
        for (const task of tasks.tasks) {
            try {
                const result = await apiCall(`/submissions/task/${task.id}`, 'GET');
                const submissions = result.submissions || [];
                allSubmissions.push(...submissions.map(sub => ({
                    ...sub,
                    task_title: task.title,
                    task_id: task.id
                })));
            } catch (e) {
                console.error(`Error loading submissions for task ${task.id}:`, e);
            }
        }
        
        const container = document.getElementById('submissionsToReview');
        if (!allSubmissions || allSubmissions.length === 0) {
            container.innerHTML = '<div class="no-data">No submissions to review yet.</div>';
            return;
        }
        
        container.innerHTML = allSubmissions.map(sub => `
            <div class="submission-card">
                <div><strong>Task:</strong> ${escapeHtml(sub.task_title)}</div>
                <div><strong>Student:</strong> ${escapeHtml(sub.student_name)}</div>
                <div><strong>Submitted:</strong> ${new Date(sub.submitted_at).toLocaleString()}</div>
                <div><strong>Status:</strong> <span class="status-badge status-${sub.status}">${sub.status}</span></div>
                <div><strong>Submission:</strong> ${escapeHtml(sub.submission_text?.substring(0, 200))}...</div>
                ${sub.file_path ? `<div><a href="/${sub.file_path}" target="_blank">Download File</a></div>` : ''}
                ${sub.status === 'pending' ? 
                    `<button class="btn btn-primary" onclick="openEvaluateModal(${sub.id}, '${escapeHtml(sub.student_name)}')">
                        Evaluate
                    </button>` : 
                    '<div class="success-message">✓ Already Evaluated</div>'
                }
            </div>
        `).join('');
        
    } catch (error) {
        console.error('Error loading submissions to review:', error);
        showNotification('Error loading submissions', 'error');
    }
}


// Admin Dashboard Functions
async function loadAdminDashboard() {
    try {
        // Load dashboard stats
        const stats = await apiCall('/admin/stats', 'GET');
        document.getElementById('totalUsers').textContent = stats.total_users || 0;
        document.getElementById('verifiedUsers').textContent = stats.verified_users || 0;
        document.getElementById('adminCount').textContent = stats.admin_users || 0;

        // Load initial user list
        loadUsers();
        loadPlatformConfig();
    } catch (error) {
        console.error('Error loading admin dashboard:', error);
        showNotification('Error loading admin dashboard', 'error');
    }
}

async function loadUsers() {
    try {
        const result = await apiCall('/admin/users', 'GET');
        const users = result.users || [];

        const container = document.getElementById('userList');
        if (!users || users.length === 0) {
            container.innerHTML = '<div class="no-data">No users found.</div>';
            return;
        }

        container.innerHTML = users.map(user => `
            <div class="user-card">
                <div class="user-info">
                    <div class="user-name">${escapeHtml(user.name)}</div>
                    <div class="user-email">${escapeHtml(user.email)}</div>
                    <div class="user-role role-${user.role}">${user.role}</div>
                    <div class="user-status">${user.is_verified ? '<span class="status-badge status-approved">Verified</span>' : '<span class="status-badge status-pending">Unverified</span>'}</div>
                </div>
                <div class="user-actions">
                    <button class="btn btn-secondary" onclick="viewUser(${user.id})">View Details</button>
                    <button class="btn btn-danger" onclick="deleteUser(${user.id})">Delete</button>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading users:', error);
        showNotification('Error loading users', 'error');
    }
}

async function viewUser(userId) {
    try {
        const result = await apiCall(`/admin/users/${userId}`, 'GET');
        const user = result.user;
        const profile = user.profile || {};

        document.getElementById('userModalTitle').textContent = `User Details - ${user.name}`;
        document.getElementById('userModalContent').innerHTML = `
            <div class="user-detail-row"><strong>Name:</strong> ${escapeHtml(user.name)}</div>
            <div class="user-detail-row"><strong>Email:</strong> ${escapeHtml(user.email)}</div>
            <div class="user-detail-row"><strong>Role:</strong> ${escapeHtml(user.role)}</div>
            <div class="user-detail-row"><strong>Verified:</strong> ${user.is_verified ? 'Yes' : 'No'}</div>
            <div class="user-detail-row"><strong>Created:</strong> ${new Date(user.created_at).toLocaleString()}</div>
            ${profile ? `
                <div class="user-detail-row"><strong>Profile Info:</strong></div>
                <div class="user-detail-row">${escapeHtml(JSON.stringify(profile, null, 2))}</div>
            ` : ''}
            <div class="form-group">
                <label for="userRoleSelect">Change Role</label>
                <select id="userRoleSelect" class="form-control">
                    <option value="student">Student</option>
                    <option value="company">Company</option>
                    <option value="admin">Admin</option>
                </select>
            </div>
            <div class="modal-action-row">
                <button class="btn btn-primary" onclick="updateUserRole(${user.id})">Save Role</button>
                <button class="btn btn-danger" onclick="deleteUser(${user.id})">Delete User</button>
            </div>
        `;

        document.getElementById('userModal').style.display = 'block';
        document.getElementById('userRoleSelect').value = user.role;
    } catch (error) {
        console.error('Error loading user details:', error);
        showNotification('Could not load user details', 'error');
    }
}

async function updateUserRole(userId) {
    try {
        const newRole = document.getElementById('userRoleSelect').value;
        await apiCall(`/admin/users/${userId}/role`, 'PUT', { role: newRole });
        showNotification('User role updated successfully', 'success');
        loadUsers();
        closeUserModal();
    } catch (error) {
        console.error('Error updating user role:', error);
        showNotification('Could not update user role', 'error');
    }
}

// Platform Configurations form handler
function savePlatformConfig(event) {
    event.preventDefault();
    const platformName = document.getElementById('platformName').value;
    const supportEmail = document.getElementById('supportEmail').value;
    const defaultRole = document.getElementById('defaultRole').value;
    const autoVerifyNewUsers = document.getElementById('autoVerifyNewUsers').value;
    const welcomeMessage = document.getElementById('welcomeMessage').value;

    const config = {
        platformName,
        supportEmail,
        defaultRole,
        autoVerifyNewUsers,
        welcomeMessage
    };

    localStorage.setItem('edtechPlatformConfig', JSON.stringify(config));
    showNotification('Platform configurations saved successfully', 'success');
}

function loadPlatformConfig() {
    const savedConfig = localStorage.getItem('edtechPlatformConfig');
    if (!savedConfig) return;

    const config = JSON.parse(savedConfig);
    document.getElementById('platformName').value = config.platformName || '';
    document.getElementById('supportEmail').value = config.supportEmail || '';
    document.getElementById('defaultRole').value = config.defaultRole || 'student';
    document.getElementById('autoVerifyNewUsers').value = config.autoVerifyNewUsers || 'false';
    document.getElementById('welcomeMessage').value = config.welcomeMessage || '';
}

function closeUserModal() {
    document.getElementById('userModal').style.display = 'none';
}

function closeTaskModal() {
    document.getElementById('taskModal').style.display = 'none';
}

// Initialize based on page
document.addEventListener('DOMContentLoaded', () => {
    const path = window.location.pathname;
    
    if (path === '/student-dashboard' && accessToken) {
        loadStudentDashboard();
    } else if (path === '/company-dashboard' && accessToken) {
        loadCompanyDashboard();
    } else if (path === '/admin-dashboard' && accessToken) {
        loadAdminDashboard();
    }
});

const style = document.createElement('style');
style.textContent = `
    .notification {
        animation: slideIn 0.3s ease;
    }
    
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    
    .status-pending {
        background: #F59E0B;
        color: white;
    }
    
    .status-approved {
        background: #10B981;
        color: white;
    }
    
    .status-rejected {
        background: #EF4444;
        color: white;
    }
    
    .status-needs_revision {
        background: #8B5CF6;
        color: white;
    }
    
    .success-message {
        color: #10B981;
        margin-top: 0.5rem;
        font-weight: 500;
    }
    
    .warning-message {
        color: #F59E0B;
        margin-top: 0.5rem;
        font-weight: 500;
    }
    
    .no-data {
        text-align: center;
        padding: 3rem;
        color: #6B7280;
    }
    
    .task-stats {
        display: flex;
        gap: 1rem;
        margin: 1rem 0;
        color: #6B7280;
        font-size: 0.875rem;
    }
    
    .task-actions {
        display: flex;
        gap: 0.5rem;
        margin-top: 1rem;
    }
    
    .skill-profile-header { }
`;
document.head.appendChild(style);
