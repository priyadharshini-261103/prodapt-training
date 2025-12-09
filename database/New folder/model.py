from sqlalchemy import Column, Integer, String, ForeignKey, Float, create_engine, func
from sqlalchemy.orm import relationship, sessionmaker, declarative_base

Base = declarative_base()

# ---------------------------
# MODELS
# ---------------------------
class Department(Base):
    __tablename__ = "departments"
    id = Column(Integer, primary_key=True)
    name = Column(String)

    employees = relationship("Employee", back_populates="department")


class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    salary = Column(Float)
    dept_id = Column(Integer, ForeignKey("departments.id"))

    department = relationship("Department", back_populates="employees")


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    age = Column(Integer)
    grade = Column(String)


class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    orders = relationship("Order", back_populates="customer")

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    amount = Column(Float)
    customer = relationship("Customer", back_populates="orders")

class Author(Base):
    __tablename__ = "authors"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    books = relationship("Book", back_populates="author")
    awards = relationship("Award", back_populates="author")

class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    year = Column(Integer)
    author_id = Column(Integer, ForeignKey("authors.id"))
    author = relationship("Author", back_populates="books")

class Award(Base):
    __tablename__ = "awards"
    id = Column(Integer, primary_key=True)
    author_id = Column(Integer, ForeignKey("authors.id"))
    award_name = Column(String)
    author = relationship("Author", back_populates="awards")


# ---------------------------
# DATABASE SETUP
# ---------------------------
engine = create_engine("sqlite:///sample.db", echo=False)

Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# ---------------------------
# SAMPLE DATA
# ---------------------------
# Departments
# hr = Department(name="HR")
# it = Department(name="IT")
# sales = Department(name="Sales")

# session.add_all([hr, it, sales])
# session.commit()

# # Employees
# session.add_all([
#     Employee(name="Karan", salary=60000, department=it),
#     Employee(name="Kabir", salary=45000, department=hr),
#     Employee(name="Anita", salary=70000, department=sales),
#     Employee(name="Kavya", salary=52000, department=it),
# ])
# session.commit()

# # Students
# session.add_all([
#     Student(name="Ravi", age=19, grade="A"),
#     Student(name="Meena", age=20, grade="B"),
#     Student(name="Arjun", age=22, grade="C"),
#     Student(name="Kiran", age=21, grade="A"),
#     Student(name="Deepa", age=23, grade="B"),
# ])
# session.commit()

# c1 = Customer(name="Alice")
# c2 = Customer(name="Bob")
# c3 = Customer(name="Charlie")
# c4 = Customer(name="David")

# o1 = Order(customer=c1, amount=15000)
# o2 = Order(customer=c1, amount=8000)
# o3 = Order(customer=c2, amount=5000)
# o4 = Order(customer=c3, amount=20000)

# session.add_all([c1, c2, c3, c4, o1, o2, o3, o4])
# session.commit()

# a1 = Author(name="Author1")
# a2 = Author(name="Author2")
# a3 = Author(name="Author3")

# books = [
#     Book(title="Book1", year=1995, author=a1),
#     Book(title="Book2", year=2001, author=a1),
#     Book(title="Book3", year=1990, author=a1),
#     Book(title="Book4", year=2005, author=a1),
#     Book(title="Book5", year=2010, author=a1),
#     Book(title="Book6", year=2015, author=a1),

#     Book(title="Book7", year=2002, author=a2),
#     Book(title="Book8", year=1998, author=a2),

#     Book(title="Book9", year=1999, author=a3)
# ]

# award1 = Award(author=a1, award_name="Best Author")
# award2 = Award(author=a3, award_name="Lifetime Achievement")

# session.add_all([a1, a2, a3] + books + [award1, award2])
# session.commit()

# ---------------------------
# QUERIES (YOUR ASSIGNMENT)
# ---------------------------

# print("\nEmployees with salary > 50,000:")
# for emp in session.query(Employee).filter(Employee.salary > 50000).all():
#     print(emp.name, emp.salary)

# print("\nEmployees not in HR:")
# for emp in session.query(Employee).join(Department).filter(Department.name != "HR").all():
#     print(emp.name, emp.department.name)

# print("\nEmployees whose names start with 'Ka':")
# for emp in session.query(Employee).filter(Employee.name.like("Ka%")).all():
#     print(emp.name)

# print("\nStudents aged between 18 and 22:")
# for s in session.query(Student).filter(Student.age.between(18, 22)).all():
#     print(s.name, s.age)

# print("\nStudents with grade A or B:")
# for s in session.query(Student).filter(Student.grade.in_(["A", "B"])).all():
#     print(s.name, s.grade)

# print("\nTop 3 oldest students:")
# for s in session.query(Student).order_by(Student.age.desc()).limit(3).all():
#     print(s.name, s.age)


# ---------------------------
# QUERIES: Orders & Customers
# ---------------------------

print("\nCustomers with at least one order above 10,000:")
for cust in session.query(Customer).join(Order).filter(Order.amount > 10000).all():
    print(cust.name)

print("\nCustomers who never placed an order:")
subq_orders = session.query(Order.customer_id)
for cust in session.query(Customer).filter(Customer.id.not_in(subq_orders)).all():
    print(cust.name)

print("\nHighest order amount per customer:")
subq_max = session.query(Order.customer_id, func.max(Order.amount).label("max_amount"))\
                  .group_by(Order.customer_id).subquery()
for name, max_amt in session.query(Customer.name, subq_max.c.max_amount).join(subq_max, Customer.id==subq_max.c.customer_id).all():
    print(name, max_amt)

# ---------------------------
# QUERIES: Library System
# ---------------------------

print("\nAuthors who wrote more than 5 books:")
for auth in session.query(Author).join(Book).group_by(Author.id).having(func.count(Book.id) > 5).all():
    print(auth.name)

print("\nBooks written by authors who have won an award:")
for book in session.query(Book).join(Author).join(Award).all():
    print(book.title, "-", book.author.name)

print("\nAuthors whose oldest book was written before 2000:")
subq_oldest = session.query(Book.author_id, func.min(Book.year).label("oldest_year"))\
                     .group_by(Book.author_id).subquery()
for auth in session.query(Author).join(subq_oldest, Author.id==subq_oldest.c.author_id)\
                               .filter(subq_oldest.c.oldest_year < 2000).all():
    print(auth.name)