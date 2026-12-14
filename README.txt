EDUFLOW — MYSQL CONNECTED 3-TIER APPLICATION
============================================
Architecture: HTML/CSS/JavaScript (frontend) + Python Flask (backend API) + MySQL (database).

SETUP
1. Start/install MySQL Server.
2. Open MySQL Workbench, open schema.sql and execute it. It creates eduflow_db,
   batches and students tables, plus four sample batches and two sample students.
3. Open this project folder in VS Code / Command Prompt.
4. Run: py -m venv .venv
5. Run: .venv\Scripts\activate
6. Run: pip install -r requirements.txt
7. Copy .env.example to a file named .env. Put your actual MySQL password in DB_PASSWORD.
8. Run: python app.py
9. Open: http://localhost:5000  (not IIS localhost:80)

ENTER DATA IN MYSQL
- Add batches first in batches table. Example:
  INSERT INTO batches(batch_name,subject,schedule,status)
  VALUES('Python Evening','Python','06:00 PM','Active');
- Then add students. Find the batch id using SELECT * FROM batches; Example:
  INSERT INTO students(student_id,name,grade,batch_id,email,total_fees,paid_amount)
  VALUES('EF1003','Dev Kumar','Class 12',5,'dev@example.com',8000,3000);
- Refresh the browser. Dashboard KPIs, batch overview, student list, fee list and
  reports fetch the current values from MySQL.
- Add Student popup also saves to MySQL. Its batch must exist in batches table.

ANOTHER PC ON SAME NETWORK
Run Flask on the host PC, allow Python through Windows Firewall, then open
http://HOST-PC-IP:5000 on the other PC. Both PCs use the same host database.
Do not expose Flask development server directly to the public internet.
