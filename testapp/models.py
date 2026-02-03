from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=100)
    author = models.CharField(max_length=50)
    published_date = models.DateField()

    def __str__(self):
        return self.title


class Student(models.Model):
    username = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    birth_year = models.IntegerField()
    school = models.CharField(max_length=200)
    grade = models.CharField(max_length=20)
    phone = models.CharField(max_length=20)
    oblast = models.CharField(max_length=50)  # область
    rayon = models.CharField(max_length=50)  # район
    ayyl = models.CharField(max_length=50)  # айыл
    paid = models.BooleanField(default=False)
    score = models.IntegerField(default=0)
    email = models.EmailField(max_length=100, blank=True, null=True)  # кошумча талаа
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=12500)  # виртуалдуу валюта (сом)

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Subject(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class Question(models.Model):
    subject = models.ForeignKey('Subject', on_delete=models.CASCADE)

    text = models.CharField(max_length=500)
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=1)

    def __str__(self):
        return f"{self.subject.name}: {self.text[:50]}..."



class AnswerOption(models.Model):
    question = models.ForeignKey(Question, related_name='options', on_delete=models.CASCADE)
    label = models.CharField(max_length=1)  # A, B, C, D
    text = models.CharField(max_length=255)

    def _str_(self):
        return f"{self.label}: {self.text}"


class Payment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)  # студентке шилтеме
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    school_name = models.CharField(max_length=255)
    payer_name = models.CharField(max_length=255)
    transferred_at = models.DateTimeField(auto_now_add=True)

    def student_name(self):
        return f"{self.student.first_name} {self.student.last_name}"

    def __str__(self):
        return f"Payment {self.id} - {self.student_name()} - {self.amount}"


