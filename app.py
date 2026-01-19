from flask import Flask, request, render_template_string, session, redirect, url_for
import sqlite3
import os

DB_FILE = "evaluations.db"

def int_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS evaluations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        teacher_name TEXT NOT NULL,
        student_name TEXT NOT NULL,
        student_section TEXT NOT NULL,
        section1 REAL,
        section2 REAL,
        section3 REAL,
        section4 REAL,
        comment TEXT,
        UNIQUE(teacher_name, student_name)
    )
    """)
    conn.commit()
    conn.close()

def save_evaluation(teacher_name, student_name, student_section, section_averages, comment):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("""
        INSERT INTO evaluations (teacher_name, student_name, student_section, section1, section2, section3, section4, comment)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (teacher_name, student_name, student_section, 
              section_averages[0], section_averages[1], section_averages[2], section_averages[3], comment or ""))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return False
    conn.close()
    return True

def get_description(percent):
    if 20 <= percent <= 30.99:
        return "Poor"
    elif 31 <= percent <= 50.99:
        return "Fair"
    elif 51 <= percent <= 70.99:
        return "Satisfactory"
    elif 71 <= percent <= 90.99:
        return "Very Satisfactory"
    elif 91 <= percent <= 100:
        return "Outstanding"
    else:
        return "N/A"

def get_all_results():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    results = {}
    for teacher in TEACHERS:
        c.execute("""
        SELECT section1, section2, section3, section4 FROM evaluations 
        WHERE teacher_name=?
        """, (teacher,))
        all_scores = c.fetchall()
      
        flat_scores = [score for row in all_scores for score in row if score is not None]
        overall_avg = round(sum(flat_scores)/len(flat_scores), 4) if flat_scores else 0
        
        
        overall_percent = round((overall_avg / 5) * 100, 4)
        
      
        c.execute("SELECT comment FROM evaluations WHERE teacher_name=? AND comment IS NOT NULL AND comment != ''", (teacher,))
        comments = [row[0] for row in c.fetchall()]
        
        results[teacher] = {
            "count": len(all_scores),
            "overall_percent": overall_percent,
            "description": get_description(overall_percent),
            "comments": comments
        }
    conn.close()
    return results


app = Flask(__name__)
app.secret_key = "secret123"

TEACHERS = [
    "Normilet Evangelista",
    "Clifford Togonon",
    "Darl Angala",
    "Jem Samala", 
    "Janice Noda"
]

HTML_PAGE1 = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Digital Student-Based Teacher Evaluation</title>
<style>
body {  font-family: "Segoe UI", Arial, sans-serif;
    background-image: url('{{ url_for('static', filename='background.jpg') }}'); 
    background-size: cover;       
    background-position: center;   
    background-repeat: no-repeat;  
    margin: 0;
    padding: 0; }
.container {
    background-color: rgba(255, 255, 255, 0.9);
    max-width: 700px;
    margin: 30px auto;
    padding: 24px;
    border-radius: 12px;
    box-shadow: 0 6px 18px rgba(0,0,0,0.15);
}
.header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 25px;
}
.header img { width: 75px; }
.header div { flex: 1; text-align: center; }
.header h1 { margin: 0; font-size: 24px; }
.header p { margin: 0; font-size: 20px; }
input[type=text] {
    width: 100%;
    padding: 16px;
    margin: 8px 0 20px 0;
    border: 1px solid #b5b5b5;
    border-radius: 8px;
    font-size: 16px;
    box-sizing: border-box;
}
input[type=text]:focus {
    outline: none;
    border-color: #1f6b1f;
    box-shadow: 0 0 6px rgba(31,107,31,0.5);
}
.btn-container { text-align: center; }
button {
    padding: 12px 28px;
    background-color: #1f6b1f;
    color: #fff;
    border: none;
    border-radius: 25px;
    font-weight: bold;
    cursor: pointer;
}
.footer { text-align: center; font-weight: bold; margin-top: 20px; font-size: 14px; color: #444; }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <img src="{{ url_for('static', filename='MNHS.png') }}" alt="School Logo">
    <div>
      <h1>Maragondon National High School</h1>
      <p>Maragondon, Cavite</p>
    </div>
    <img src="{{ url_for('static', filename='PUP.jpg') }}" alt="Partner Logo">
  </div>

  <form method="post">
    <label><b>Your Name:</b></label>
    <input type="text" name="student_name_input" autocomplete="new-password" required value="">
    <label><b>Your Section:</b></label>
    <input type="text" name="student_section_input" autocomplete="new-password" required value="">
    <div class="btn-container">
      <button type="submit">Next →</button>
    </div>
  </form>

  <div class="footer">Digital Student-Based Teacher Evaluation</div>
</div>
</body>
</html>
"""

HTML_SECTION = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Section {{ section_number }}</title>
<style>
body { font-family: "Segoe UI", Arial, sans-serif; background-color: #f4f1ec; margin:0; padding:0; color:#1f1f1f;}
.container { background-color: #ffffff; max-width:700px; margin:30px auto; padding:24px; border-radius:12px; box-shadow:0 6px 18px rgba(0,0,0,0.15);}
h2 { text-align:center; margin-bottom:20px; }
p { font-weight:bold; margin:5px 0; }
table { width:100%; border-collapse:collapse; margin-bottom:20px;}
th, td { border:1px solid #c7c7c7; padding:10px; text-align:center; }
th:first-child, td:first-child { text-align:left; }
textarea { width:100%; padding:8px; margin-top:10px; border-radius:5px; border:1px solid #b5b5b5; }
.btn-container { text-align:center; margin-top:20px; }
button { padding:12px 28px; background-color:#1f6b1f; color:#fff; border:none; border-radius:25px; font-weight:bold; cursor:pointer; }
.scale-table { width:100%; border-collapse:collapse; margin-bottom:20px; }
.scale-table th, .scale-table td { border:1px solid #c7c7c7; padding:8px; text-align:center; }
.scale-table th:first-child, .scale-table td:first-child { text-align:left; font-weight:bold; }
</style>
</head>
<body>
<div class="container">

{% if show_scale %}
<p><b>Student Name:</b> {{ student_name }} | <b>Section:</b> {{ student_section }}</p>
<table class="scale-table">
<tr>
<th>Scale</th>
<th>1</th><th>2</th><th>3</th><th>4</th><th>5</th>
</tr>
<tr>
<td>Range</td>
<td>20–30.99</td>
<td>31–50.99</td>
<td>51–70.99</td>
<td>71–90.99</td>
<td>91–100</td>
</tr>
<tr>
<td>Description</td>
<td>Poor</td><td>Fair</td><td>Satisfactory</td><td>Very Satisfactory</td><td>Outstanding</td>
</tr>
</table>
{% endif %}

<h2>Section {{ section_number }}: {{ heading }}</h2>

<form method="post">

{% if error_message %}
  <div style="color:red; font-weight:bold; margin-bottom:15px;">
    {{ error_message }}
  </div>
{% endif %}


{% if show_teacher_name %}
<div style="display:flex; align-items:center; gap:10px; margin:15px 0;">
    <label><b>Name of Teacher Evaluated:</b></label>
    <select name="teacher_name" required style="flex:1; padding:6px;">
        <option value="" disabled selected>Select Teacher</option>
        {% for t in teachers %}
            <option value="{{ t }}" {% if teacher_name == t %}selected{% endif %}>{{ t }}</option>
        {% endfor %}
    </select>
</div>
{% elif teacher_name %}
<p><b>Teacher Evaluated:</b> {{ teacher_name }}</p>
{% endif %}

<table>
<tr>
<th>Question</th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th>
</tr>
{% for q in questions %}
<tr>
<td>{{ q }}</td>
{% for i in range(1,6) %}
<td><input type="radio" name="{{ q }}" value="{{ i }}" required {% if selected[q]==i %}checked{% endif %}></td>
{% endfor %}
</tr>
{% endfor %}
</table>

{% if show_comment %}
<label><b>Comments:</b></label>
<textarea name="comment" rows="5">{{ comment or '' }}</textarea>
{% endif %}

<div class="btn-container">
<button type="submit">{{ button_text }}</button>
</div>
</form>

</div>
</body>
</html>
"""

HTML_RESULT = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Evaluation Result</title>
<style>
body { font-family: "Segoe UI", Arial, sans-serif; background-color: #f4f1ec; margin:0; padding:0; color:#1f1f1f;}
.container { background-color: #ffffff; max-width:700px; margin:30px auto; padding:24px; border-radius:12px; box-shadow:0 6px 18px rgba(0,0,0,0.15); }
h2 { text-align:center; margin-bottom:20px; }
p { font-size:16px; margin:5px 0; }
</style>
</head>
<body>
<div class="container">
<h2>Evaluation Result </h2>
<p><b>Teacher Evaluated:</b> {{ teacher_name }}</p>
<p><b>Student:</b> {{ student_name }} | <b>Section:</b> {{ student_section }}</p>
{% for section, avg in section_averages.items() %}
<p><b>{{ section }} Average:</b> {{ avg }}</p>
{% endfor %}
<p><b>Comments:</b> {{ comment }}</p>
</div>
</body>
</html>
"""

SECTIONS = [
    {"heading": "Instruction and discussion facilitation refer to sharing control and direction with students.", "questions": [
        "Demonstrates sensitivity to students’ abilities to attend and absorb content information.",
        "Integrates sensitively his/her learning objectives into those of the students in a collaborative process.",
        "Makes himself/herself available to students beyond official time.",
        "Regularly comes to class on time; well-groomed and well-prepared to complete assigned responsibilities.",
        "Keeps accurate records of students' performance and promptly submits the same."
    ]},
    {"heading": "Commitment refers to the course specialist's act or quality of fulfilling responsibility giving the dedication, discipline, maturity for the learner's development and advancement.", "questions": [
        "Demonstrates mastery of the subject matter (explains the subject matter without relying solely on the prescribed textbooks.).",
        "Draws and shares information on the state-of the-art theories and practices in his/her discipline.",
        "Integrates subjects into practical circumstances and learning intents/purpose of students.",
        "Explains the relevance of present topics to previous lessons and relates the subject matter to relevant current issues and/or daily life activities.",
        "Demonstrate up-to-date knowledge and/or awareness of current trends and issues in the subjects."
    ]},
    {"heading": "Teaching for independent learning pertains to the course specialist's ability to organize teaching-learning process to enable learners to maximize their potentials.", "questions": [
        "Creates strategies that allow students to practice using concepts they need to understand (interactive discussion).",
        "Enhances students' self-esteem and/or gives due recognition to students performances/potentials.",
        "Allows students to create their own course objectives, realistically defines student-professor rules, and makes them accountable to their performance.",
        "Allows students to think independently, make their own decisions, and holds them accountable for their performance based largely on their success in executing decisions.",
        "Encourages students to learn beyond what is required and guides them on how to apply the concepts learned."
    ]},
    {"heading": "Use of instructional materials and other educational resources to help maximize learning.", "questions": [
        "Creates opportunities for intensive and/or extensive contribution of students in the class activities (e.g., breaks class into dyads, triads, or buzz/task group).",
        "Assumes roles as facilitator, resource person, coach, inquisitor, integrator, referee, in drawing students to contribute to knowledge and understanding of the concepts at hand.",
        "Design and implements learning conditions and experiences that promote healthy exchanges and/or confrontations.",
        "Structures/re-structures learning and teaching-learning contexts to enhance the attainment of collective learning objectives.",
        "Uses instructional materials (audio/video materials: fieldtrips, film-showing, computer-aided instructions etc.) to reinforce learning processes."
    ]},
]

@app.route("/", methods=["GET", "POST"])
def page1():
    session.clear()
    if request.method == "POST":
        session["student_name"] = request.form.get("student_name_input")
        session["student_section"] = request.form.get("student_section_input")
        session["teacher_name"] = ""
        return redirect(url_for("section_page", sec=0))
    return render_template_string(
        HTML_PAGE1,
        student_name="",
        student_section=""
    )

@app.route("/section", methods=["GET", "POST"])
def section_default():
    return redirect(url_for("section_page", sec=0)) 

@app.route("/section/<int:sec>", methods=["GET", "POST"])
def section_page(sec):
    if sec < 0 or sec >= len(SECTIONS):
        return redirect(url_for("page1"))

    section = SECTIONS[sec]
    questions = section["questions"]
    selected = session.get(f"section_{sec}", {})

    show_teacher_name = True if sec == 0 else False
    show_scale = True if sec == 0 else False

    error_message = None

    if request.method == "POST":
        if show_teacher_name:
            session["teacher_name"] = request.form.get("teacher_name")
        session[f"section_{sec}"] = {q: int(request.form[q]) for q in questions}

        if sec == len(SECTIONS) - 1:
            session["comment"] = request.form.get("comment") or ""

            section_averages = []
            for i in range(len(SECTIONS)):
                scores = list(session.get(f"section_{i}", {}).values())
                avg = round(sum(scores)/len(scores), 4) if scores else 0
                section_averages.append(avg)

            success = save_evaluation(
                session.get("teacher_name"),
                session.get("student_name"),
                session.get("student_section"),
                section_averages,
                session.get("comment")
            )
            if not success:
                error_message = "You have already evaluated this teacher!"
                return render_template_string(
                    HTML_SECTION,
                    section_number=sec + 1,
                    heading=section["heading"],
                    questions=questions,
                    selected=selected,
                    button_text="Submit",
                    show_comment=True,
                    comment=session.get("comment"),
                    student_name=session.get("student_name") if sec == 0 else None,
                    student_section=session.get("student_section") if sec == 0 else None,
                    show_scale=show_scale,
                    show_teacher_name=show_teacher_name,
                    teacher_name=session.get("teacher_name"),
                    teachers=TEACHERS,
                    error_message=error_message
                )

            return redirect(url_for("results"))

        else:
            return redirect(url_for("section_page", sec=sec + 1))

    return render_template_string(
        HTML_SECTION,
        section_number=sec + 1,
        heading=section["heading"],
        questions=questions,
        selected=selected,
        button_text="Next →" if sec < len(SECTIONS) - 1 else "Submit",
        show_comment=(sec == len(SECTIONS) - 1),
        comment=session.get("comment"),
        student_name=session.get("student_name") if sec == 0 else None,
        student_section=session.get("student_section") if sec == 0 else None,
        show_scale=show_scale,
        show_teacher_name=show_teacher_name,
        teacher_name=session.get("teacher_name"),
        teachers=TEACHERS,
        error_message=error_message
    )

@app.route("/results")
def results():
    all_results = get_all_results()
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>All Teachers Results</title>
        <style>
            body { font-family: Arial, sans-serif; background-color: #f4f1ec; margin: 20px; color: #333; }
            h1 { text-align: center; color: #1f6b1f; }
            h2 { margin-bottom: 5px; color: #1f6b1f; }
            ul { margin-top: 5px; margin-bottom: 15px; }
            li { margin-bottom: 3px; }
            .teacher-box { background-color: #ffffff; padding: 15px; margin-bottom: 20px; border-radius: 8px; box-shadow: 0 3px 8px rgba(0,0,0,0.1); }
            a { text-decoration: none; color: white; background-color: #1f6b1f; padding: 10px 20px; border-radius: 5px; display: inline-block; }
        </style>
    </head>
    <body>
        <h1>Evaluation Summary</h1>
        {% for teacher, data in all_results.items() %}
            <div class="teacher-box">
                <h2>{{ teacher }}</h2>
                <p><b>Number of Students Evaluated:</b> {{ data.count }}</p>
                <p><b>Overall Score:</b> {{ data.overall_percent }}</p>
                <p><b>Interpretation:</b> {{ data.description }}</p>
                <p><b>Comments:</b></p>
                <ul>
                {% if data.comments %}
                    {% for c in data.comments %}
                        <li>{{ c }}</li>
                    {% endfor %}
                {% else %}
                    <li>(No comments yet)</li>
                {% endif %}
                </ul>
            </div>
        {% endfor %}
        <div style="text-align:center;">
            <a href="{{ url_for('page1') }}">Back to Home</a>
        </div>
    </body>
    </html>
    """, all_results=all_results)


@app.route("/reset")
def reset():
    session.clear()
    return redirect(url_for("page1"))

int_db()

if __name__ == "__main__":
    app.run()
