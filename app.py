
from flask import Flask , render_template,request,redirect,url_for,jsonify

import sqlite3
# sqlite3 is lightweight,filebased relational database that comes built into
# python. It allows to store,update,delete,retrieve data without installing a seperate database server

# Flask : Flask is a micrp web framework written in python that provide tool and libraries for 
# developing web application quickly and efficiently.

from datetime import datetime

app= Flask(__name__)

# ----------Create Database---------

def init_db():
    conn=sqlite3.connect('expenses.db')
    cur=conn.cursor()
    cur.execute("""create table if not exists expenses(
                id INTEGER primary key autoincrement,
                description text not null,
                category text not null,
                amount real not null,
                date text not null)
                """)

#-------------------- show all records from the table---------------------
@app.route('/')
def index():
    conn=sqlite3.connect('expenses.db')
    cur=conn.cursor()
    cur.execute('select * from expenses Order by id asc')
    expenses = cur.fetchall()
    total = sum(row[3] for row in expenses)
    conn.close()
    return render_template('index.html',expenses=expenses,total=total,title='All expenses')

# ------------------ To insert expenses data into table ------------------

@app.route("/add",methods=['POST'])
def add():
    description=request.form.get('description')
    category=request.form.get('category')
    amount=request.form.get('amount')
    date=request.form.get('date') or datetime.now().strftime('%Y-%m-%d')

    if description and category and amount :
        conn= sqlite3.connect('expenses.db')
        cur= conn.cursor()
        cur.execute('Insert into expenses (description,category,amount,date) values(?,?,?,?)',
                    (description,category,amount,date))
        conn.commit()
        conn.close()
    return redirect(url_for('index'))

# -------------- Delete Expenses -----------------
@app.route('/delete/<int:expense_id>')
def delete(expense_id):
    conn=sqlite3.connect('expenses.db')
    cur= conn.cursor()
    cur.execute('delete from expenses where id = ?',(expense_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# Filtering by day month quarter year and by custom range

@app.route('/filter',methods=['GET','POST'])
def filter_expenses():
    conn=sqlite3.connect('expenses.db')
    cur=conn.cursor()
    filter_type=request.args.get('type')
    title=''

    if filter_type=='day':
        today=datetime.now.strftime('%Y-%m-%d')
        cur.execute('select * from expenses where date=?',(today))
        title=f'Expenses for today {today}'

    elif filter_type=='month':
        month=datetime.now().strftime('%Y-%m')
        cur.execute('select * from expenses where strftime("%Y-%m",date)=?',(month))
        title=f'Expenses for this month : {month}'

    elif filter_type=='year':
        year=datetime.now().strftime('%Y')
        cur.execute('select * from expenses where strftime("%Y",date)=?',(year))
        title=f"Expenses for this year : {year}"

    elif filter_type=='Quarter':
        month=datetime.now().month
        year=datetime.now().strftime('%Y')
        if month in [1,2,3] :
            start,end=1,3
            q='Q1'
        elif month in [4,5,6] :
            start,end=4,6
            q='Q2'
        elif month in [7,8,9] :
            start,end=7,9
            q='Q3'
        else:
            start,end=10,12
            q='Q4'
        cur.execute(""" select * from expenses
                    where strftime('%Y',date) = ?
                    AND CAST(strftime('%m',date)as Integer) between ? AND ? """,
                    (year,start,end))
        title=f'Expenses for quarter {q} - {year}'

# Filter by custom range (using post form)
    elif request.method=='POST':
        from_date= request.form.get('from_date')
        to_date = request.form.get('to_date')

        if from_date and to_date :
            cur.execute('select * from expenses where date BETWEEN ? AND ? order by date desc',
                        (from_date,to_date))
            title=f'Expenses from {from_date} to {to_date}'

        else:
            cur.execute('select * from expenses order by date desc')
            title='All Expenses'

    else:
        cur.execute('select * from execute order by id asc')
        title='All Expenses'

    expenses= cur.fetchall()
    total = sum([row[3] for row in expenses])
    conn.close()

    return render_template('index.html',expenses=expenses,total=total,title=title)

#-------------- Chart Data ------------------
@app.route('/chart-data')
def chart_date():
    conn=sqlite3.connect('expenses.db')
    cur=conn.cursor()
    cur.execute('select category,sum(amount) from expenses group by category')
    category_data=cur.fetchall()
    conn.close()

    labels= [row[0] for row in category_data]
    values= [row[1] for row in category_data]

    return jsonify({'labels':labels,'values':values})

#------------------ Run Flask app -------------------
if __name__=='__main__':
    init_db()
    app.run(debug=True)













