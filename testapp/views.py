from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Student, Subject, Book, Question, Payment
from .serializers import BookSerializer, StudentSerializer, SubjectSerializer, PaymentSerializer, QuestionSerializer
from rest_framework import viewsets, serializers
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
import random


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer

    @action(detail=True, methods=['post'])
    def choose_subjects(self, request, pk=None):
        student = self.get_object()
        subject_ids = request.data.get('subjects', [])
        student.subjects.set(subject_ids)
        return Response({'status': 'subjects selected'})


class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer

    @action(detail=True, methods=['post'])
    def submit_answer(self, request, pk=None):
        question = self.get_object()
        answer = request.data.get('answer')

        if answer == question.correct_answer:
            return Response({
                'correct': True,
                'score': question.score
            })

        return Response({
            'correct': False,
            'score': 0
        })


@api_view(['POST'])
def api_register(request):
    student = Student.objects.create(
        username=request.data['username'],
        first_name=request.data['first_name'],
        last_name=request.data['last_name'],
        school=request.data['school'],
        grade=request.data['grade'],
        password=request.data['password'],
    )
    return Response({"message": "Катталды", "student_id": student.id})

@api_view(['POST'])
def api_payment(request):
    student = Student.objects.get(id=request.data['student_id'])
    student.paid = True
    student.save()
    return Response({"message": "Оплата ийгиликтүү"})

@api_view(['GET'])
def api_subjects(request):
    subjects = Subject.objects.values('id', 'name')
    return Response(subjects)




@api_view(['GET'])
def api_questions(request, subject_id):
    questions = Question.objects.filter(subject_id=subject_id).values(
        'id', 'text', 'option_a', 'option_b', 'option_c', 'option_d'
    )
    return Response(questions)

@api_view(['GET'])
def api_result(request, student_id):
    student = Student.objects.get(id=student_id)
    return Response({
        "name": f"{student.last_name} {student.first_name}",
        "school": student.school,
        "grade": student.grade,
        "score": student.score
    })

class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer


# -------------------------------
# 0.5️⃣ API: Student
# -------------------------------
class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = '__all__'


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer

# -------------------------------
# 1️⃣ REGISTER
# -------------------------------
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')
        birth_year = request.POST.get('birth_year')
        school = request.POST.get('school')
        grade = request.POST.get('grade')
        password = request.POST.get('password')

        student_id = request.session.get('student_id')
        if student_id:
            return redirect('payment')

        if Student.objects.filter(username=username).exists():
            return HttpResponse("Ката: мындай колдонуучу буга чейин бар!")

        student = Student.objects.create(
            username=username,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            birth_year=birth_year,
            school=school,
            grade=grade,
            password=password,
            paid=False,
            score=0
        )

        request.session['student_id'] = student.id
        return redirect('payment')

    return render(request, 'testapp/register.html')

# -------------------------------
# 2️⃣ PAYMENT
# -------------------------------
def payment(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('register')

    student = Student.objects.filter(id=student_id).first()
    if not student:
        return redirect('register')

    if request.method == 'POST':
        student.paid = True
        student.save()
        return redirect('subjects')

    return render(request, 'testapp/payment.html', {
        'student': student,
        'balance': 12500,
        'amount': 5000
    })

# -------------------------------
# 3️⃣ SUBJECTS
# -------------------------------
def subjects(request):
    # 1️⃣ Студент сессиядан
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('register')

    student = Student.objects.filter(id=student_id).first()
    if not student:
        return redirect('register')

    # 2️⃣ Предметтерди автоматтык түзүү
    subject_names = [
        "Кыргыз тили",
        "Кыргыз адабияты",
        "Алгебра",
        "Геометрия",
        "Орус тили",
        "Орус адабияты",
        "История",
        "Англис тили",
    ]

    for name in subject_names:
        Subject.objects.get_or_create(name=name)

    subjects_list = Subject.objects.all()

    # 3️⃣ Ар бир предметке автоматтык 30 суроо кошуу
    for subject in subjects_list:
        existing_questions = Question.objects.filter(subject=subject).count()
        if existing_questions < 30:
            for i in range(30 - existing_questions):
                # Тест шаблондон генерейт
                q_text = f"Суроо {i+1} ({subject.name})"
                options = [f"Вариант {j}" for j in ['A','B','C','D']]
                correct = random.choice(['A','B','C','D'])
                Question.objects.create(
                    subject=subject,
                    text=q_text,
                    option_a=options[0],
                    option_b=options[1],
                    option_c=options[2],
                    option_d=options[3],
                    correct_answer=correct
                )

    # 4️⃣ POST: тандалган 4 предмет
    if request.method == 'POST':
        selected = request.POST.getlist('selected_subjects')
        if len(selected) != 4:
            return render(request, 'testapp/subjects.html', {
                'student': student,
                'subjects': subjects_list,
                'error': 'Так 4 предмет тандашыңыз керек!'
            })

        request.session['selected_subjects'] = selected
        # ✅ redirect urls.pyга ылайык subject_name менен
        return redirect('test', subject_name=selected[0])

    return render(request, 'testapp/subjects.html', {
        'student': student,
        'subjects': subjects_list
    })

# -------------------------------
# 4️⃣ TEST
# -------------------------------
def generate_questions_for_subject(subject_name):
    subject, created = Subject.objects.get_or_create(name=subject_name)

    if Question.objects.filter(subject=subject).count() < 30:
        Question.objects.filter(subject=subject).delete()
        for i in range(30):
            q = Question(
                subject=subject,
                text=f"Суроо {i+1} ({subject_name})",
                option_a=f"A вариант {i+1}",
                option_b=f"B вариант {i+1}",
                option_c=f"C вариант {i+1}",
                option_d=f"D вариант {i+1}",
                correct_answer=random.choice(['A','B','C','D'])
            )
            q.save()
    return subject

from django.shortcuts import render, redirect
from .models import Student, Subject, Question

def test_view(request, subject_name):
    selected_subjects = request.session.get('selected_subjects', [])

    if subject_name not in selected_subjects:
        return redirect('subjects')

    subject = Subject.objects.filter(name=subject_name).first()
    if not subject:
        return redirect('subjects')

    questions = Question.objects.filter(subject=subject)[:30]

    if request.method == 'POST':
        answers = request.session.get('answers', {})

        for q in questions:
            answers[str(q.id)] = request.POST.get(f'question_{q.id}')

        request.session['answers'] = answers

        current_index = selected_subjects.index(subject_name)
        next_index = current_index + 1

        # 👉 ЭҢ МААНИЛҮҮ ЖЕР
        if next_index < len(selected_subjects):
            next_subject = selected_subjects[next_index]
            return redirect('test', subject_name=next_subject)
        else:
            return redirect('results')  # акыркы предметтен кийин

    return render(request, 'testapp/test.html', {
        'subject': subject,
        'questions': questions
    })


def test_all_view(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('register')

    student = Student.objects.filter(id=student_id).first()
    if not student:
        return redirect('register')

    selected_subjects = request.session.get('selected_subjects', [])
    subjects_with_questions = []

    for name in selected_subjects:
        subject = Subject.objects.filter(name=name).first()
        if not subject:
            continue
        questions = Question.objects.filter(subject=subject)[:30]  # ар бир предметтен 30 суроо
        subjects_with_questions.append({
            'subject': subject,
            'questions': questions
        })

    if request.method == 'POST':
        all_answers = {}
        for s in subjects_with_questions:
            for q in s['questions']:
                all_answers[str(q.id)] = request.POST.get(f'question_{q.id}', '')
        request.session['all_answers'] = all_answers
        return redirect('results')  # натыйжа баракчасына

    return render(request, 'testapp/test_all.html', {
        'student': student,
        'subjects_with_questions': subjects_with_questions,
    })

# -------------------------------
# 5️⃣ RESULT
# -------------------------------
def results_view(request):
    student_id = request.session.get('student_id')
    student = Student.objects.get(id=student_id)

    return render(request, 'testapp/results.html', {'student': student})


# -------------------------------
# 6️⃣ API: Subject
# -------------------------------
class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = '__all__'

class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer

    # 8 предмет үчүн өзүнчө эндпойнттор
    @action(detail=False, methods=['get'], url_path='kyrgyz_tili')
    def kyrgyz_tili(self, request):
        subject = Subject.objects.filter(name="Кыргыз тили").first()
        if not subject:
            return Response({"error": "Not found"}, status=404)
        serializer = self.get_serializer(subject)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='kyrgyz_adabiyaty')
    def kyrgyz_adabiyaty(self, request):
        subject = Subject.objects.filter(name="Кыргыз адабияты").first()
        if not subject:
            return Response({"error": "Not found"}, status=404)
        serializer = self.get_serializer(subject)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='algebra')
    def algebra(self, request):
        subject = Subject.objects.filter(name="Алгебра").first()
        if not subject:
            return Response({"error": "Not found"}, status=404)
        serializer = self.get_serializer(subject)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='geometriya')
    def geometriya(self, request):
        subject = Subject.objects.filter(name="Геометрия").first()
        if not subject:
            return Response({"error": "Not found"}, status=404)
        serializer = self.get_serializer(subject)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='orus_tili')
    def orus_tili(self, request):
        subject = Subject.objects.filter(name="Орус тили").first()
        if not subject:
            return Response({"error": "Not found"}, status=404)
        serializer = self.get_serializer(subject)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='orus_adabiyaty')
    def orus_adabiyaty(self, request):
        subject = Subject.objects.filter(name="Орус адабияты").first()
        if not subject:
            return Response({"error": "Not found"}, status=404)
        serializer = self.get_serializer(subject)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='istoriya')
    def istoriya(self, request):
        subject = Subject.objects.filter(name="История").first()
        if not subject:
            return Response({"error": "Not found"}, status=404)
        serializer = self.get_serializer(subject)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='anglis_tili')
    def anglis_tili(self, request):
        subject = Subject.objects.filter(name="Англис тили").first()
        if not subject:
            return Response({"error": "Not found"}, status=404)
        serializer = self.get_serializer(subject)
        return Response(serializer.data)