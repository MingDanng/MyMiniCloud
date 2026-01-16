CREATE DATABASE IF NOT EXISTS studentdb;
USE studentdb;

CREATE TABLE IF NOT EXISTS students (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id VARCHAR(10) NOT NULL UNIQUE,
    fullname VARCHAR(100) NOT NULL,
    dob DATE,
    major VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Chèn 5 sinh viên
INSERT INTO students(student_id, fullname, dob, major) VALUES 
('SV01', 'Nguyen Phuc Minh Dang', '2003-01-01', 'Cloud Computing'),
('SV02', 'Nguyen Tri Thuc', '2003-02-02', 'Information Security'),
('SV03', 'Vladimir Putin', '2003-03-03', 'Software Engineering'),
('SV04', 'Le Tri', '2003-04-04', 'Data Science'),
('SV05', 'Daniel Hofuson', '2024-11-23', 'AI Assistant');

