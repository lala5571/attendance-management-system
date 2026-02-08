from app import db, User, app

with app.app_context():
    db.drop_all()
    db.create_all()

    admin = User(reg_no='admin01', name='Admin User', role='admin', password='admin123')
    teacher = User(reg_no='teacher01', name='Teacher User', role='teacher', password='teacher123')
    student = User(reg_no='S001', name='Student One', role='student', password='stud123')

    db.session.add_all([admin, teacher, student])
    db.session.commit()

    print("✅ Users created successfully!")
