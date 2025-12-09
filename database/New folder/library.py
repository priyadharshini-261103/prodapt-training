from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date, Enum, create_engine, func
from sqlalchemy.orm import relationship, sessionmaker, declarative_base
from datetime import date, timedelta
from sqlalchemy import update, delete


Base = declarative_base()

# ---------------------------
# MODELS
# ---------------------------
class Author(Base):
    __tablename__ = "authors"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    country = Column(String)
    books = relationship("Book", back_populates="author")

class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    author_id = Column(Integer, ForeignKey("authors.id"))
    published_year = Column(Integer)
    category = Column(String)
    copies_available = Column(Integer)
    author = relationship("Author", back_populates="books")
    loans = relationship("Loan", back_populates="book")
    reviews = relationship("Review", back_populates="book")

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    age = Column(Integer)
    grade = Column(String)
    loans = relationship("Loan", back_populates="student")
    reviews = relationship("Review", back_populates="student")

class Loan(Base):
    __tablename__ = "loans"
    id = Column(Integer, primary_key=True)
    book_id = Column(Integer, ForeignKey("books.id"))
    student_id = Column(Integer, ForeignKey("students.id"))
    loan_date = Column(Date)
    return_date = Column(Date)
    status = Column(String)  # Borrowed, Returned, Overdue
    student = relationship("Student", back_populates="loans")
    book = relationship("Book", back_populates="loans")

class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    book_id = Column(Integer, ForeignKey("books.id"))
    rating = Column(Float)
    comment = Column(String)
    student = relationship("Student", back_populates="reviews")
    book = relationship("Book", back_populates="reviews")

# ---------------------------
# DATABASE SETUP
# ---------------------------
engine = create_engine("sqlite:///library.db", echo=False)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# ---------------------------
# SAMPLE DATA
# ---------------------------
# Authors
a1 = Author(name="J.K. Rowling", country="UK")
a2 = Author(name="Chetan Bhagat", country="India")
a3 = Author(name="Isaac Asimov", country="USA")
a4 = Author(name="Amish Tripathi", country="India")

# Books
b1 = Book(title="Harry Potter 1", author=a1, published_year=1997, category="Fantasy", copies_available=5)
b2 = Book(title="Harry Potter 2", author=a1, published_year=1998, category="Fantasy", copies_available=3)
b3 = Book(title="2 States", author=a2, published_year=2009, category="Romance", copies_available=4)
b4 = Book(title="Foundation", author=a3, published_year=2010, category="Science Fiction", copies_available=6)
b5 = Book(title="The Immortals", author=a4, published_year=2016, category="History", copies_available=2)
b6 = Book(title="Future Book", author=a3, published_year=2020, category="Science Fiction", copies_available=5)

# Students
s1 = Student(name="Priya", age=20, grade="A")
s2 = Student(name="Ravi", age=21, grade="B")
s3 = Student(name="Meena", age=19, grade="A")
s4 = Student(name="Arjun", age=23, grade="C")
s5 = Student(name="Deepa", age=22, grade="B")

# Loans
today = date.today()
l1 = Loan(book=b1, student=s1, loan_date=today - timedelta(days=10), return_date=today + timedelta(days=10), status="Borrowed")
l2 = Loan(book=b4, student=s1, loan_date=today - timedelta(days=30), return_date=today - timedelta(days=5), status="Returned")
l3 = Loan(book=b3, student=s2, loan_date=today - timedelta(days=3), return_date=today + timedelta(days=7), status="Borrowed")
l4 = Loan(book=b5, student=s3, loan_date=today - timedelta(days=15), return_date=today - timedelta(days=1), status="Returned")
l5 = Loan(book=b6, student=s4, loan_date=today - timedelta(days=1), return_date=today + timedelta(days=14), status="Borrowed")

# Reviews
r1 = Review(student=s1, book=b1, rating=5, comment="Loved it")
r2 = Review(student=s2, book=b3, rating=4, comment="Good read")
r3 = Review(student=s3, book=b5, rating=3.5, comment="Interesting")
r4 = Review(student=s1, book=b4, rating=4.5, comment="Amazing")
r5 = Review(student=s4, book=b6, rating=5, comment="Excellent")

session.add_all([a1,a2,a3,a4] + [b1,b2,b3,b4,b5,b6] + [s1,s2,s3,s4,s5] + [l1,l2,l3,l4,l5] + [r1,r2,r3,r4,r5])
session.commit()

# ---------------------------
# SEGMENT 1: Basic Filters & Queries
# ---------------------------
print("\nBooks published after 2015:")
for book in session.query(Book).filter(Book.published_year > 2015).all():
    print(book.title, book.published_year)

print("\nStudents aged between 18 and 22:")
for student in session.query(Student).filter(Student.age.between(18,22)).all():
    print(student.name, student.age)

print("\nBooks in 'Science Fiction' category:")
for book in session.query(Book).filter(Book.category=="Science Fiction").all():
    print(book.title)

print("\nLoans with status 'Borrowed':")
for loan in session.query(Loan).filter(Loan.status=="Borrowed").all():
    print(loan.book.title, "-", loan.student.name)

print("\nAuthors from India:")
for author in session.query(Author).filter(Author.country=="India").all():
    print(author.name)

# ---------------------------
# SEGMENT 2: Subqueries & Aggregations
# ---------------------------
print("\nStudents who have never borrowed a book:")
subq_loans = session.query(Loan.student_id)
for student in session.query(Student).filter(Student.id.not_in(subq_loans)).all():
    print(student.name)

print("\nMost borrowed book:")
most_borrowed = session.query(Loan.book_id, func.count(Loan.id).label("cnt"))\
                       .group_by(Loan.book_id).order_by(func.count(Loan.id).desc()).first()
if most_borrowed:
    book = session.query(Book).get(most_borrowed.book_id)
    print(book.title, "-", most_borrowed.cnt, "times")

print("\nAuthors whose books have average rating >= 4.5:")
subq_avg = session.query(Book.author_id, func.avg(Review.rating).label("avg_rating"))\
                  .join(Review).group_by(Book.author_id).subquery()
for author in session.query(Author).join(subq_avg, Author.id==subq_avg.c.author_id)\
                              .filter(subq_avg.c.avg_rating >= 4.5).all():
    print(author.name)

print("\nStudents who borrowed more than 5 books:")
subq_student = session.query(Loan.student_id, func.count(Loan.id).label("loan_count"))\
                      .group_by(Loan.student_id).having(func.count(Loan.id)>5).subquery()
for student in session.query(Student).join(subq_student, Student.id==subq_student.c.student_id).all():
    print(student.name)

print("\nBooks never reviewed:")
subq_reviewed = session.query(Review.book_id)
for book in session.query(Book).filter(Book.id.not_in(subq_reviewed)).all():
    print(book.title)

# ---------------------------
# SEGMENT 3: Joins & Many-to-Many
# ---------------------------
print("\nBooks borrowed by student named 'Priya':")
for book in session.query(Book).join(Loan).join(Student).filter(Student.name=="Priya").all():
    print(book.title)

print("\nStudents who borrowed books from 'J.K. Rowling':")
for student in session.query(Student).join(Loan).join(Book).join(Author).filter(Author.name=="J.K. Rowling").all():
    print(student.name)

print("\nBooks borrowed with borrower name and loan date:")
for loan in session.query(Loan).all():
    print(loan.book.title, "-", loan.student.name, "-", loan.loan_date)

print("\nAuthors whose books have been borrowed by >10 students:")
subq_students = session.query(Loan.book_id, func.count(func.distinct(Loan.student_id)).label("student_count"))\
                       .group_by(Loan.book_id).subquery()
subq_authors = session.query(Book.author_id, func.sum(subq_students.c.student_count).label("total_students"))\
                      .join(subq_students, Book.id==subq_students.c.book_id)\
                      .group_by(Book.author_id).subquery()
for author in session.query(Author).join(subq_authors, Author.id==subq_authors.c.author_id)\
                              .filter(subq_authors.c.total_students>10).all():
    print(author.name)

# ---------------------------
# SEGMENT 4: Complex Business Logic
# ---------------------------
print("\nStudents who borrowed all books from 'History' category:")
subq_books = session.query(Book.id).filter(Book.category=="History").subquery()
for student in session.query(Student).all():
    borrowed_books = session.query(Loan.book_id).filter(Loan.student_id==student.id).all()
    borrowed_books_ids = set([b[0] for b in borrowed_books])
    history_books = set([b[0] for b in session.query(subq_books).all()])
    if history_books and history_books.issubset(borrowed_books_ids):
        print(student.name)

print("\nBooks where >50% copies are currently borrowed:")
for book in session.query(Book).all():
    borrowed_count = session.query(func.count(Loan.id)).filter(Loan.book_id==book.id, Loan.status=="Borrowed").scalar()
    if book.copies_available>0 and borrowed_count/book.copies_available > 0.5:
        print(book.title)

print("\nStudents whose avg rating given >=4:")
subq_avg_rating = session.query(Review.student_id, func.avg(Review.rating).label("avg_rating")).group_by(Review.student_id).subquery()
for student in session.query(Student).join(subq_avg_rating, Student.id==subq_avg_rating.c.student_id).filter(subq_avg_rating.c.avg_rating>=4).all():
    print(student.name)



# ---------------------------
# SEGMENT 5: Advanced ORM Operations
# ---------------------------

# 1️⃣ Update all overdue loans (return_date < today and status='Borrowed') to Overdue
overdue_loans = session.query(Loan).filter(Loan.status=="Borrowed", Loan.return_date < today).all()
for loan in overdue_loans:
    loan.status = "Overdue"
session.commit()
print("\nUpdated overdue loans:")
for loan in overdue_loans:
    print(loan.book.title, "-", loan.student.name, "-", loan.status)

# 2️⃣ Delete books never borrowed or reviewed
subq_borrowed = session.query(Loan.book_id)
subq_reviewed = session.query(Review.book_id)
books_to_delete = session.query(Book).filter(Book.id.not_in(subq_borrowed), Book.id.not_in(subq_reviewed)).all()
for book in books_to_delete:
    print("Deleting book:", book.title)
    session.delete(book)
session.commit()

# 3️⃣ Top 5 students who borrowed the most books in last 6 months
six_months_ago = today - timedelta(days=180)
subq_recent_loans = session.query(Loan.student_id, func.count(Loan.id).label("loan_count"))\
                           .filter(Loan.loan_date >= six_months_ago)\
                           .group_by(Loan.student_id)\
                           .order_by(func.count(Loan.id).desc())\
                           .limit(5)
print("\nTop 5 students who borrowed most books in last 6 months:")
for row in subq_recent_loans:
    student = session.query(Student).get(row.student_id)
    print(student.name, "-", row.loan_count, "books")

# 4️⃣ Insert a new loan for a student and reduce copies_available automatically
student_new = session.query(Student).filter(Student.name=="Deepa").first()
book_new = session.query(Book).filter(Book.title=="Future Book").first()
if book_new and book_new.copies_available > 0:
    new_loan = Loan(book=book_new, student=student_new, loan_date=today, return_date=today+timedelta(days=14), status="Borrowed")
    book_new.copies_available -= 1
    session.add(new_loan)
    session.commit()
    print("\nNew loan added for", student_new.name, ":", book_new.title)

# ---------------------------
# SEGMENT 6: Bonus / Expert Challenge
# ---------------------------

# 1️⃣ Students who borrowed books from all authors
all_author_ids = [a.id for a in session.query(Author).all()]
students = session.query(Student).all()
print("\nStudents who borrowed books from all authors:")
for student in students:
    borrowed_author_ids = set([loan.book.author_id for loan in student.loans])
    if set(all_author_ids).issubset(borrowed_author_ids):
        print(student.name)

# 2️⃣ Books borrowed by students who have never written a review
students_no_review = session.query(Student.id).filter(~Student.reviews.any()).subquery()
books_borrowed_by_no_review = session.query(Book).join(Loan).filter(Loan.student_id.in_(students_no_review)).all()
print("\nBooks borrowed by students who never reviewed:")
for book in books_borrowed_by_no_review:
    print(book.title)

# 3️⃣ Authors whose books have never been borrowed but have reviews
subq_borrowed_books = session.query(Loan.book_id)
authors_books_never_borrowed = session.query(Author).join(Book)\
    .filter(Book.id.not_in(subq_borrowed_books), Book.reviews.any()).all()
print("\nAuthors whose books never borrowed but have reviews:")
for author in authors_books_never_borrowed:
    print(author.name)

# 4️⃣ Detect students who improved their ratings consistently over multiple book reviews
print("\nStudents with consistently improving ratings:")
for student in session.query(Student).all():
    ratings = [r.rating for r in session.query(Review).filter(Review.student_id==student.id).order_by(Review.id).all()]
    if len(ratings) > 1 and all(x<y for x, y in zip(ratings, ratings[1:])):
        print(student.name, ratings)
