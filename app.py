from flask import Flask
from flask_restful import Api, Resource, reqparse, fields, marshal_with, abort
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
api = Api(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
db = SQLAlchemy(app)

class StudentModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer, nullable=False)

student_fields = {
    'id': fields.Integer,
    'name': fields.String,
    'age': fields.Integer,
    'subject': fields.String,
    'score': fields.Integer,
}

parser = reqparse.RequestParser()
parser.add_argument('name', type=str, required=True, help='name is required')
parser.add_argument('age', type=int, required=True, help='age is required')
parser.add_argument('subject', type=str, required=True, help='subject is required')
parser.add_argument('score', type=int, required=True, help='score is required')

update_args = reqparse.RequestParser()
update_args.add_argument('name', type=str)
update_args.add_argument('age', type=int)
update_args.add_argument('subject', type=str)
update_args.add_argument('score', type=int)


# Handles /students — no ID
class StudentList(Resource):
    @marshal_with(student_fields)
    def get(self):
        return StudentModel.query.all()

    @marshal_with(student_fields)
    def post(self):
        args = parser.parse_args()
        student = StudentModel(**args)
        db.session.add(student)
        db.session.commit()
        return student, 201


# Handles /student/<id> — with ID
class Student(Resource):
    @marshal_with(student_fields)
    def get(self, student_id):
        student = StudentModel.query.get(student_id)
        if not student:
            abort(404, message=f"Student {student_id} not found")
        return student

    @marshal_with(student_fields)
    def put(self, student_id):
        args = parser.parse_args()
        existing = StudentModel.query.get(student_id)
        if existing:
            abort(409, message=f"Student {student_id} already exists")  # 409, not 404
        student = StudentModel(id=student_id, **args)
        db.session.add(student)
        db.session.commit()
        return student, 201

    @marshal_with(student_fields)
    def patch(self, student_id):
        args = update_args.parse_args()
        student = StudentModel.query.get(student_id)
        if not student:
            abort(404, message=f"Student {student_id} not found")
        if args['name']: student.name = args['name']
        if args['age']: student.age = args['age']
        if args['subject']: student.subject = args['subject']
        if args['score']: student.score = args['score']
        db.session.commit()
        return student, 200

    def delete(self, student_id):
        student = StudentModel.query.get(student_id)
        if not student:
            abort(404, message=f"Student {student_id} not found")
        db.session.delete(student)
        db.session.commit()
        return {"message": f"Student {student_id} deleted successfully"}, 200


api.add_resource(StudentList, '/students')       # list + create
api.add_resource(Student, '/student/<int:student_id>')  # get, put, patch, delete

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)




