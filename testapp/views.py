from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.urls import reverse
from .models import Student, Subject, Book, Question, Payment
from .serializers import BookSerializer, StudentSerializer, SubjectSerializer, PaymentSerializer, QuestionSerializer
from rest_framework import viewsets, serializers
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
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
    return Response({
        "message": "Катталды",
        "student_id": student.id,
        "virtual_currency": {
            "code": "KGS",
            "balance": float(student.balance)
        }
    })


@api_view(['POST'])
def api_payment(request):
    """
    Төлөм API: студент төлөгөндө баланс азайтылат.
    Request: { "student_id": int, "amount": decimal }
    Response: виртуалдуу валюта жана жаңы баланс
    """
    student_id = request.data.get('student_id')
    amount = request.data.get('amount')

    if not student_id:
        return Response({"error": "student_id жиберилген жок"}, status=400)

    try:
        amount = float(amount) if amount is not None else 5000
    except (TypeError, ValueError):
        amount = 5000

    if amount <= 0:
        return Response({"error": "Сумма оң сан болушу керек"}, status=400)

    student = get_object_or_404(Student, id=student_id)

    # Баланс жетишсиздигин текшерүү
    old_balance = float(student.balance)
    if old_balance < amount:
        return Response({
            "status": "insufficient_balance",
            "message": "Баланс жетишсиз",
            "virtual_currency": {
                "code": "KGS",
                "name": "Кыргыз сому",
                "balance_before": old_balance,
                "amount_requested": amount,
                "balance_after": old_balance
            },
            "options": {
                "can_pay": False,
                "suggested_action": "Балансты толуктаңыз"
            }
        }, status=400)

    # Төлөмдү ишке ашыруу
    new_balance = old_balance - amount
    student.balance = new_balance
    student.paid = True
    student.save()

    # Payment жазуу
    Payment.objects.create(
        student=student,
        amount=amount,
        school_name=student.school_name,
        payer_name=f"{student.first_name} {student.last_name}"
    )

    return Response({
        "status": "ok",
        "message": "Төлөм ийгиликтүү өттү",
        "virtual_currency": {
            "code": "KGS",
            "name": "Кыргыз сому",
            "balance_before": old_balance,
            "amount_paid": amount,
            "balance_after": new_balance
        },
        "options": {
            "can_pay": True,
            "payment_confirmed": True
        }
    })


@api_view(['GET'])
def api_subjects(request):
    subjects = Subject.objects.values('id', 'name')
    return Response(subjects)




@api_view(['GET'])
def api_questions(request, subject_id):
    """
    Суроолорду кайтарат. Эски формат сакталган (option_a, option_b, ...) +
    жаңы options блогу менен.
    """
    questions = Question.objects.filter(subject_id=subject_id)
    result = []
    for q in questions:
        result.append({
            "id": q.id,
            "text": q.text,
            # Эски формат — мурункудай иштеши үчүн
            "option_a": q.option_a,
            "option_b": q.option_b,
            "option_c": q.option_c,
            "option_d": q.option_d,
            # Жаңы options блогу
            "options": [
                {"label": "A", "text": q.option_a},
                {"label": "B", "text": q.option_b},
                {"label": "C", "text": q.option_c},
                {"label": "D", "text": q.option_d},
            ]
        })
    return Response(result)


@api_view(['POST'])
def api_add_questions(request):
    """
    Суроолорду кошуу. Текст талаага мындай формат:
    {
      "subject_id": 1,
      "questions": [
        {
          "text": "Суроо метни?",
          "options": [
            {"label": "A", "text": "А вариант"},
            {"label": "B", "text": "Б вариант"},
            {"label": "C", "text": "В вариант"},
            {"label": "D", "text": "Г вариант"}
          ],
          "correct_answer": "A"
        }
      ]
    }
    Максимум 4 вариант.
    """
    subject_id = request.data.get('subject_id')
    questions_data = request.data.get('questions', [])

    if not subject_id:
        return Response({"error": "subject_id керек"}, status=400)

    subject = get_object_or_404(Subject, id=subject_id)
    created = []

    for q_data in questions_data:
        text = q_data.get('text', '')
        options = q_data.get('options', [])[:4]  # максимум 4 вариант
        correct = str(q_data.get('correct_answer', 'A')).upper()[:1]

        opt_a = opt_b = opt_c = opt_d = ''
        for i, o in enumerate(options[:4]):
            val = o.get('text', '') if isinstance(o, dict) else str(o)
            if i == 0:
                opt_a = val
            elif i == 1:
                opt_b = val
            elif i == 2:
                opt_c = val
            elif i == 3:
                opt_d = val

        q = Question.objects.create(
            subject=subject,
            text=text,
            option_a=opt_a or '-',
            option_b=opt_b or '-',
            option_c=opt_c or '-',
            option_d=opt_d or '-',
            correct_answer=correct if correct in 'ABCD' else 'A'
        )
        created.append(q.id)

    return Response({"status": "ok", "created_ids": created})


@api_view(['GET'])
def api_result(request, student_id):
    student = Student.objects.get(id=student_id)
    return Response({
        "name": f"{student.last_name} {student.first_name}",
        "school": student.school,
        "grade": student.grade,
        "score": student.score,
        "virtual_currency": {
            "code": "KGS",
            "balance": float(student.balance)
        }
    })


@api_view(['GET'])
def api_balance(request, student_id):
    """
    Студенттин виртуалдуу валюта балансын алуу.
    """
    student = get_object_or_404(Student, id=student_id)
    return Response({
        "student_id": student.id,
        "virtual_currency": {
            "code": "KGS",
            "name": "Кыргыз сому",
            "balance": float(student.balance)
        }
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
# API INDEX (список эндпойнттер + Управление вопросами)
# -------------------------------
def api_index(request):
    """API бет — questions, управление вопросами ж.б."""
    base = request.build_absolute_uri('/').rstrip('/')
    return render(request, 'testapp/api_index.html', {'base_url': base})


# -------------------------------
# 1️⃣ REGISTER
# -------------------------------
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        middle_name = request.POST.get('middle_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        birth_year = request.POST.get('birth_year')
        school = request.POST.get('school', '').strip()
        grade = request.POST.get('grade', '').strip()
        password = request.POST.get('password', '')
        oblast = request.POST.get('oblast', '').strip()
        rayon = request.POST.get('rayon', '').strip()
        ayyl = request.POST.get('ayyl', '').strip()

        student_id = request.session.get('student_id')
        if student_id:
            return redirect('payment')

        if not username or not first_name or not last_name or not phone or not school or not grade or not password:
            return render(request, 'testapp/register.html', {'error': 'Бардык талааларды толтуруңуз'})

        if Student.objects.filter(username=username).exists():
            return render(request, 'testapp/register.html', {'error': 'Ката: мындай колдонуучу буга чейин бар!'})

        try:
            birth_year = int(birth_year) if birth_year else 2000
        except (TypeError, ValueError):
            birth_year = 2000

        student = Student.objects.create(
            username=username,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            birth_year=birth_year,
            school=school,
            grade=grade,
            password=password,
            oblast=oblast or '-',
            rayon=rayon or '-',
            ayyl=ayyl or '-',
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

    error = None
    if request.method == 'POST':
        amount = request.POST.get('amount')
        try:
            amount = float(amount) if amount else 5000
        except (TypeError, ValueError):
            amount = 5000
        if amount > 0 and float(student.balance) >= amount:
            student.balance = float(student.balance) - amount
            student.paid = True
            student.save()
            Payment.objects.create(student=student, amount=amount)
            return redirect('subjects')
        else:
            error = "Баланс жетишсиз" if amount > 0 else "Сумманы туура киргизиңиз"

    return render(request, 'testapp/payment.html', {
        'student': student,
        'balance': student.balance,
        'amount': 5000,
        'error': error
    })


def topup_balance(request):
    """Пополнить баланс — AJAX"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    student_id = request.session.get('student_id')
    if not student_id:
        return JsonResponse({'error': 'Сессия истекла'}, status=401)
    student = Student.objects.filter(id=student_id).first()
    if not student:
        return JsonResponse({'error': 'Студент не найден'}, status=404)
    try:
        amount = float(request.POST.get('amount', 0))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Введите число'}, status=400)
    if amount <= 0:
        return JsonResponse({'error': 'Сумма должна быть больше 0'}, status=400)
    student.balance = float(student.balance) + amount
    student.save()
    return JsonResponse({'balance': float(student.balance), 'status': 'ok'})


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
# ORT СУРООЛОРДУ БАШКАРУУ
# -------------------------------
def manage_questions(request):
    """ОРТ тест суроолорун түзүү, өзгөртүү, өчүрүү"""
    subject_names = [
        "Кыргыз тили", "Кыргыз адабияты", "Алгебра", "Геометрия",
        "Орус тили", "Орус адабияты", "История", "Англис тили",
    ]
    for name in subject_names:
        Subject.objects.get_or_create(name=name)
    subjects = Subject.objects.all().order_by('name')
    subject_id = request.GET.get('subject')
    questions = []
    current_subject = None
    if subject_id:
        current_subject = Subject.objects.filter(id=subject_id).first()
        if current_subject:
            questions = Question.objects.filter(subject=current_subject).order_by('id')
    return render(request, 'testapp/manage_questions.html', {
        'subjects': subjects,
        'questions': questions,
        'current_subject': current_subject,
    })


def question_add(request):
    """Жаңы суроо кошуу"""
    if request.method != 'POST':
        return redirect('manage_questions')
    subject_id = request.POST.get('subject_id')
    text = request.POST.get('text', '').strip()
    option_a = request.POST.get('option_a', '').strip()
    option_b = request.POST.get('option_b', '').strip()
    option_c = request.POST.get('option_c', '').strip()
    option_d = request.POST.get('option_d', '').strip()
    correct = (request.POST.get('correct_answer', 'A') or 'A').upper()[:1]
    if correct not in 'ABCD':
        correct = 'A'
    if not subject_id or not text:
        return redirect('manage_questions')
    subject = get_object_or_404(Subject, id=subject_id)
    Question.objects.create(
        subject=subject,
        text=text,
        option_a=option_a or '-',
        option_b=option_b or '-',
        option_c=option_c or '-',
        option_d=option_d or '-',
        correct_answer=correct,
    )
    return redirect(reverse('manage_questions') + f'?subject={subject_id}')


def question_edit(request, pk):
    """Суроону өзгөртүү"""
    q = get_object_or_404(Question, pk=pk)
    if request.method == 'POST':
        q.text = request.POST.get('text', q.text).strip()
        q.option_a = request.POST.get('option_a', q.option_a).strip() or '-'
        q.option_b = request.POST.get('option_b', q.option_b).strip() or '-'
        q.option_c = request.POST.get('option_c', q.option_c).strip() or '-'
        q.option_d = request.POST.get('option_d', q.option_d).strip() or '-'
        correct = (request.POST.get('correct_answer', q.correct_answer) or 'A').upper()[:1]
        q.correct_answer = correct if correct in 'ABCD' else 'A'
        q.save()
        return redirect(reverse('manage_questions') + f'?subject={q.subject_id}')
    return render(request, 'testapp/question_edit.html', {'question': q})


def question_delete(request, pk):
    """Суроону өчүрүү"""
    q = get_object_or_404(Question, pk=pk)
    subject_id = q.subject_id
    q.delete()
    return redirect(reverse('manage_questions') + f'?subject={subject_id}')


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