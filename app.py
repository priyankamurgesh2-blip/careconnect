            history_rows.append((row["id"], module, row["action"], row["item"], row["extra"]))

    db.close()
    history_rows.sort(key=lambda x: x[0], reverse=True)

    table = "".join(
        f"<tr><td>{i}</td><td>{module}</td><td>{action}</td><td>{item}</td><td>{extra}</td></tr>"
        for i, (record_id, module, action, item, extra) in enumerate(history_rows[:100], 1)
    )

    if not table:
        table = '<tr><td colspan="5">No history records yet.</td></tr>'

    return page("History", f"""
    <h1>📜 Care History</h1>
    <p>Recent records from CareConnect.</p>
    <table>
        <tr><th>#</th><th>Module</th><th>Action</th><th>Resident / Item</th><th>Details</th></tr>
        {table}
    </table>
    <br>
    <a href="/dashboard"><button>⬅ Dashboard</button></a>
    """)


@app.route("/emergency", methods=["GET", "POST"])
@login_required
@login_required
def emergency():
    db = get_db()
    if request.method == "POST":
        db.execute("""INSERT INTO emergencies (resident,room,problem,date_time)
        VALUES (?,?,?,?)""", (request.form["resident"],request.form["room"],request.form["problem"],
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        db.commit()
    rows = db.execute("SELECT * FROM emergencies ORDER BY id DESC").fetchall()
    db.close()
    table = "".join(f"<tr><td>{r['id']}</td><td>{r['resident']}</td><td>{r['room']}</td><td>{r['problem']}</td><td>{r['date_time']}</td><td>{action_buttons('emergencies', r['id'])}</td></tr>" for r in rows)
    return page("Emergency", f"""
    <div class="emergency-page"><h1>🚨 Emergency</h1>
    <p class="warning">Use this page to record an emergency immediately.</p>
    <form method="POST"><label>Resident</label><input name="resident" required>
    <label>Room</label><input name="room" required><label>Problem</label><textarea name="problem" required></textarea>
    <button class="danger" type="submit">🚨 Record Emergency</button></form>
    <h2>Emergency Records</h2><table><tr><th>ID</th><th>Resident</th><th>Room</th><th>Problem</th><th>Date/Time</th><th>Actions</th></tr>{table}</table>
    <a href="/dashboard"><button>⬅ Dashboard</button></a></div>
    """)



TABLE_FIELDS = {
    "residents": [("name","Name","text"),("age","Age","text"),("gender","Gender","text"),("room","Room","text"),("contact","Contact","text")],
    "rooms": [("room","Room Number","text"),("capacity","Capacity","text")],
    "doctors": [("name","Name","text"),("specialization","Specialization","text"),("hospital","Hospital","text"),("contact","Contact","text")],
    "hospitals": [("name","Name","text"),("address","Address","text"),("contact","Contact","text")],
    "medicines": [("resident","Resident","text"),("medicine","Medicine","text"),("time","Time","time"),("status","Status","select:Pending,Given,Missed"),("date_time","Date/Time","text")],
    "health": [("resident","Resident","text"),("temperature","Temperature","text"),("bp","Blood Pressure","text"),("pulse","Pulse","text"),("oxygen","Oxygen","text"),("weight","Weight","text"),("condition","Condition","text"),("doctor","Doctor","text"),("date_time","Date/Time","text")],
    "visitors": [("visitor","Visitor Name","text"),("resident","Resident","text"),("relation","Relation","text"),("contact","Contact","text"),("date","Date","date"),("time","Time","time"),("purpose","Purpose","text")],
    "caretakers": [("name","Name","text"),("contact","Contact","text"),("duty_time","Duty Time","text"),("duties","Duties","textarea")],
    "meals": [("resident","Resident","text"),("breakfast","Breakfast","text"),("lunch","Lunch","text"),("dinner","Dinner","text"),("water","Water","text"),("notes","Notes","textarea"),("date_time","Date/Time","text")],
    "dailycare": [("resident","Resident","text"),("food","Food","text"),("water","Water","text"),("activity","Activity","text"),("condition","Condition","text"),("date_time","Date/Time","text")],
    "appointments": [("resident","Resident","text"),("doctor","Doctor","text"),("hospital","Hospital","text"),("date","Date","date"),("time","Time","time"),("reason","Reason","text"),("status","Status","select:Scheduled,Completed,Cancelled")],
    "emergencies": [("resident","Resident","text"),("room","Room","text"),("problem","Problem","textarea"),("date_time","Date/Time","text")]
}
MODULE_PATH = {"emergencies":"emergency"}

@app.route("/edit/<table_name>/<int:record_id>", methods=["GET","POST"])
@login_required
def edit_record(table_name, record_id):
    if table_name not in TABLE_FIELDS:
        return "Invalid table", 400
    db = get_db()
    row = db.execute(f"SELECT * FROM {table_name} WHERE id=?", (record_id,)).fetchone()
    if row is None:
        db.close()
        return "Record not found", 404
    if request.method == "POST":
        fields = [x[0] for x in TABLE_FIELDS[table_name]]
        values = [request.form.get(f, "").strip() for f in fields]
        db.execute(f"UPDATE {table_name} SET {', '.join(f+'=?' for f in fields)} WHERE id=?", values + [record_id])
        db.commit()
        db.close()
        return redirect('/' + MODULE_PATH.get(table_name, table_name))
    form = ""
    for field, label, kind in TABLE_FIELDS[table_name]:
        value = e(row[field])
        if kind.startswith("select:"):
            opts = kind.split(":", 1)[1].split(",")
            control = '<select name="'+field+'">' + ''.join('<option '+('selected' if o == row[field] else '')+'>'+e(o)+'</option>' for o in opts) + '</select>'
        elif kind == "textarea":
            control = f'<textarea name="{field}" required>{value}</textarea>'
        else:
            control = f'<input type="{kind}" name="{field}" value="{value}" required>'
        form += f'<label>{e(label)}</label>{control}'
    db.close()
    return page("Edit Record", f'<div class="form-card"><h1>✏️ Edit {e(table_name.title())}</h1><form method="POST">{form}<button type="submit">💾 Update</button></form><a href="/{MODULE_PATH.get(table_name,table_name)}"><button type="button" class="secondary">Cancel</button></a></div>')

@app.route("/delete/<table_name>/<int:record_id>", methods=["POST"])
@login_required
def delete_record(table_name, record_id):
    if table_name not in TABLE_FIELDS:
        return "Invalid table", 400
    db = get_db()
    db.execute(f"DELETE FROM {table_name} WHERE id=?", (record_id,))
    db.commit()
    db.close()
    return redirect('/' + MODULE_PATH.get(table_name, table_name))

# Create all database tables when the app starts.
# This is important for both local use and online hosting.
create_database()


if __name__ == "__main__":
    app.run(debug=True)
c
