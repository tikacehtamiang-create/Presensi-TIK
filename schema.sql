-- Database schema for Presensi TIK Polres Aceh Tamiang

-- Roles table to store user roles
CREATE TABLE roles (
    role_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_name TEXT NOT NULL UNIQUE CHECK (role_name IN ('personel', 'admin', 'super_admin'))
);

-- Users table with role-based access
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    nrp TEXT UNIQUE,  -- Nomor Registrasi Polisi
    role_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(role_id)
);

-- Attendance types table
CREATE TABLE attendance_types (
    type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_name TEXT NOT NULL UNIQUE CHECK (type_name IN ('regular', 'shift'))
);

-- Attendance records table
CREATE TABLE attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    type_id INTEGER NOT NULL,
    check_in TIMESTAMP NOT NULL,
    check_out TIMESTAMP,
    status TEXT CHECK (status IN ('present', 'late', 'absent')),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (type_id) REFERENCES attendance_types(type_id)
);

-- Duty schedules table
CREATE TABLE duty_schedules (
    schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    duty_date DATE NOT NULL,
    shift_start TIMESTAMP NOT NULL,
    shift_end TIMESTAMP NOT NULL,
    created_by INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (created_by) REFERENCES users(user_id)
);

-- Daily mutations table
CREATE TABLE daily_mutations (
    mutation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    duty_date DATE NOT NULL,
    mutation_time TIMESTAMP NOT NULL,
    description TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Insert default roles
INSERT INTO roles (role_name) VALUES
    ('personel'),
    ('admin'),
    ('super_admin');

-- Insert default attendance types
INSERT INTO attendance_types (type_name) VALUES
    ('regular'),
    ('shift');

-- Create indexes for better query performance
CREATE INDEX idx_attendance_user ON attendance(user_id);
CREATE INDEX idx_attendance_date ON attendance(check_in);
CREATE INDEX idx_duty_schedules_user ON duty_schedules(user_id);
CREATE INDEX idx_duty_schedules_date ON duty_schedules(duty_date);
CREATE INDEX idx_mutations_user ON daily_mutations(user_id);
CREATE INDEX idx_mutations_date ON daily_mutations(duty_date);