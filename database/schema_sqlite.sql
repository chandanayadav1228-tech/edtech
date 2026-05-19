PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT DEFAULT 'student',
    is_verified INTEGER DEFAULT 0,
    encrypted_data TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS company_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    company_name TEXT NOT NULL,
    industry TEXT,
    description TEXT,
    website TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS student_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    university TEXT,
    major TEXT,
    graduation_year INTEGER,
    skills TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    company_id INTEGER NOT NULL,
    category TEXT,
    difficulty TEXT DEFAULT 'beginner',
    duration_days INTEGER DEFAULT 7,
    points INTEGER DEFAULT 100,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    deadline TEXT,
    FOREIGN KEY (company_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    task_id INTEGER NOT NULL,
    file_path TEXT,
    submission_text TEXT,
    status TEXT DEFAULT 'pending',
    submitted_at TEXT DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TEXT,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS job_offers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id INTEGER NOT NULL,
    company_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    message TEXT NOT NULL,
    status TEXT DEFAULT 'sent',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ratings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id INTEGER NOT NULL,
    company_id INTEGER NOT NULL,
    rating INTEGER,
    feedback TEXT,
    skill_score INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS skill_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER UNIQUE NOT NULL,
    overall_rating REAL DEFAULT 0,
    completed_tasks INTEGER DEFAULT 0,
    total_points INTEGER DEFAULT 0,
    skills_verified TEXT,
    profile_created TEXT DEFAULT CURRENT_TIMESTAMP,
    last_updated TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT,
    ip_address TEXT,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

INSERT OR IGNORE INTO users (id, name, email, password, role, is_verified) VALUES
(1, 'Admin User', 'admin@edtech.com', 'pbkdf2:sha256:600000$ch0Ik2XIsXPKPnCB$344d64d98827f620f447bb805e8ebc1bf0f4c5f8530ce038769f1b5c803127d2', 'admin', 1),
(2, 'Tech Corp', 'hr@techcorp.com', 'pbkdf2:sha256:600000$ch0Ik2XIsXPKPnCB$344d64d98827f620f447bb805e8ebc1bf0f4c5f8530ce038769f1b5c803127d2', 'company', 1),
(3, 'John Student', 'john@student.com', 'pbkdf2:sha256:600000$ch0Ik2XIsXPKPnCB$344d64d98827f620f447bb805e8ebc1bf0f4c5f8530ce038769f1b5c803127d2', 'student', 1);

INSERT OR IGNORE INTO company_profiles (user_id, company_name, industry, description) VALUES
(2, 'Tech Corp Solutions', 'Software Development', 'Leading tech company specializing in web and mobile applications');

INSERT OR IGNORE INTO student_profiles (user_id, university, major, graduation_year) VALUES
(3, 'MIT University', 'Computer Science', 2025);

INSERT OR IGNORE INTO tasks (id, title, description, company_id, category, difficulty, duration_days, points) VALUES
(1, 'Build REST API with Flask', 'Create a RESTful API using Flask framework with JWT authentication', 2, 'Backend Development', 'intermediate', 7, 100);
