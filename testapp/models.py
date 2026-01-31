from django.db import models


class Book(models.Model):
    title = models.CharField(max_length=100)
    author = models.CharField(max_length=50)
    published_date = models.DateField()

    def __str__(self):
        return self.title


class Student(models.Model):
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    birth_year = models.IntegerField()
    school = models.CharField(max_length=200)
    grade = models.CharField(max_length=20)
    phone = models.CharField(max_length=20)
    oblast = models.CharField(max_length=50)
    rayon = models.CharField(max_length=50)
    ayyl = models.CharField(max_length=50)
    paid = models.BooleanField(default=False)
    score = models.IntegerField(default=0)
    email = models.EmailField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Subject(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class Question(models.Model):
    text = models.CharField(max_length=255)
    subject = models.CharField(max_length=100)
    correct_answer = models.CharField(max_length=255)
    option1 = models.CharField(max_length=255)
    option2 = models.CharField(max_length=255)
    option3 = models.CharField(max_length=255)
    option4 = models.CharField(max_length=255)


    def __str__(self):
        return self.text


class AnswerOption(models.Model):
    question = models.ForeignKey(Question, related_name='options', on_delete=models.CASCADE)
    label = models.CharField(max_length=1)  # A, B, C, D
    text = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.label}: {self.text}"


class Payment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student} - {self.amount}"
