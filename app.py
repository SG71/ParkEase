from flask import Flask, render_template

# from models.database import init_db

# if __name__ == "__main__":
#     init_db()

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('home/index.html')

if __name__ == "__main__":
    app.run(debug = True, port = 8000)

