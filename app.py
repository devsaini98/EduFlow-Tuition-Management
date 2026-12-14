import os
from decimal import Decimal
from flask import Flask, jsonify, request, send_from_directory
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__, static_folder='.', static_url_path='')

def db():
    return mysql.connector.connect(host=os.getenv('DB_HOST','127.0.0.1'),
        port=int(os.getenv('DB_PORT','3306')), user=os.getenv('DB_USER','root'),
        password=os.getenv('DB_PASSWORD',''), database=os.getenv('DB_NAME','eduflow_db'))

def run(sql, params=(), mode='all'):
    conn=db()
    try:
        cur=conn.cursor(dictionary=True)
        cur.execute(sql,params)
        if mode=='one': result=cur.fetchone()
        elif mode=='write': conn.commit(); result={'id':cur.lastrowid}
        else: result=cur.fetchall()
        cur.close()
        def convert(x):
            if isinstance(x,Decimal): return float(x)
            if isinstance(x,dict): return {k:convert(v) for k,v in x.items()}
            if isinstance(x,list): return [convert(v) for v in x]
            return x
        return convert(result)
    finally: conn.close()

@app.get('/')
def home(): return send_from_directory('.', 'index.html')
@app.get('/api/health')
def health():
    run('SELECT 1',mode='one'); return jsonify(status='ok',database='connected')
@app.get('/api/dashboard')
def dashboard():
    d=run("""SELECT (SELECT COUNT(*) FROM students WHERE status='Active') total_students,
      (SELECT COUNT(*) FROM batches WHERE status='Active') active_batches,
      (SELECT COALESCE(SUM(paid_amount),0) FROM students) fees_collected,
      (SELECT COALESCE(SUM(GREATEST(total_fees-paid_amount,0)),0) FROM students) fees_pending,
      (SELECT COUNT(*) FROM students WHERE total_fees>paid_amount) pending_students""",mode='one')
    d['recent_batches']=run("""SELECT b.id,b.batch_name,b.subject,b.schedule,b.status,COUNT(s.id) student_count
      FROM batches b LEFT JOIN students s ON s.batch_id=b.id
      GROUP BY b.id,b.batch_name,b.subject,b.schedule,b.status ORDER BY b.id DESC LIMIT 4""")
    return jsonify(d)
@app.get('/api/students')
def students():
    return jsonify(run("""SELECT s.id,s.student_id,s.name,s.grade,s.email,s.phone,s.total_fees,s.paid_amount,
      GREATEST(s.total_fees-s.paid_amount,0) pending_amount,b.batch_name
      FROM students s LEFT JOIN batches b ON b.id=s.batch_id ORDER BY s.id DESC"""))
@app.post('/api/students')
def add_student():
    d=request.get_json(silent=True) or {}
    if not all(str(d.get(k,'')).strip() for k in ('name','grade','batch')):
        return jsonify(error='Name, class and batch are required.'),400
    b=run('SELECT id FROM batches WHERE batch_name=%s LIMIT 1',(d['batch'],),'one')
    if not b: return jsonify(error=f"Batch '{d['batch']}' does not exist in MySQL. Add it to batches first."),400
    import time
    result=run("""INSERT INTO students(student_id,name,grade,batch_id,email,total_fees,paid_amount)
      VALUES(%s,%s,%s,%s,%s,%s,%s)""",('EF'+str(time.time_ns())[-8:],d['name'].strip(),d['grade'].strip(),b['id'],d.get('email') or None,float(d.get('total_fees') or 0),float(d.get('paid_amount') or 0)),'write')
    return jsonify(message='Student added',id=result['id']),201
@app.delete('/api/students/<int:sid>')
def delete_student(sid):
    run('DELETE FROM students WHERE id=%s',(sid,),'write'); return jsonify(message='Deleted')
@app.get('/api/batches')
def batches():
    return jsonify(run("""SELECT b.id,b.batch_name,b.subject,b.schedule,b.status,COUNT(s.id) student_count
      FROM batches b LEFT JOIN students s ON s.batch_id=b.id
      GROUP BY b.id,b.batch_name,b.subject,b.schedule,b.status ORDER BY b.id DESC"""))
@app.errorhandler(Error)
def mysql_error(e): return jsonify(error='MySQL error: '+str(e)),500
@app.errorhandler(Exception)
def app_error(e):
    app.logger.exception(e); return jsonify(error=str(e)),500
if __name__=='__main__': app.run(host='0.0.0.0',port=int(os.getenv('PORT','5000')),debug=True)
