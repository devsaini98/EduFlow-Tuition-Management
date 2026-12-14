CREATE DATABASE IF NOT EXISTS eduflow_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE eduflow_db;
CREATE TABLE IF NOT EXISTS batches (
 id INT AUTO_INCREMENT PRIMARY KEY,
 batch_name VARCHAR(100) NOT NULL UNIQUE,
 subject VARCHAR(100) NOT NULL,
 schedule VARCHAR(80),
 status ENUM('Active','Inactive') NOT NULL DEFAULT 'Active',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS students (
 id INT AUTO_INCREMENT PRIMARY KEY,
 student_id VARCHAR(30) NOT NULL UNIQUE,
 name VARCHAR(120) NOT NULL,
 grade VARCHAR(40) NOT NULL,
 batch_id INT NULL,
 email VARCHAR(160), phone VARCHAR(20),
 total_fees DECIMAL(10,2) NOT NULL DEFAULT 0,
 paid_amount DECIMAL(10,2) NOT NULL DEFAULT 0,
 status ENUM('Active','Inactive') NOT NULL DEFAULT 'Active',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_students_batch FOREIGN KEY(batch_id) REFERENCES batches(id) ON UPDATE CASCADE ON DELETE SET NULL
);
INSERT IGNORE INTO batches(batch_name,subject,schedule,status) VALUES
('Mathematics','Mathematics','08:00 AM','Active'),('Physics','Physics','10:30 AM','Active'),
('Chemistry','Chemistry','02:00 PM','Active'),('English','English','04:00 PM','Active');
INSERT IGNORE INTO students(student_id,name,grade,batch_id,email,total_fees,paid_amount)
SELECT 'EF1001','Aanya Sharma','Grade 10',id,'aanya@example.com',5000,5000 FROM batches WHERE batch_name='Mathematics';
INSERT IGNORE INTO students(student_id,name,grade,batch_id,email,total_fees,paid_amount)
SELECT 'EF1002','Rohan Verma','Grade 11',id,'rohan@example.com',5000,2500 FROM batches WHERE batch_name='Physics';
