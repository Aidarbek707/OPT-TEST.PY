from rest_framework import serializers
from .models import *


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = '__all__'


class StudentSerializer(serializers.ModelSerializer):
    subjects = SubjectSerializer(many=True, read_only=True)

    class Meta:
        model = Student
        fields = '__all__'


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'


class AnswerOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnswerOption
        fields = ['label', 'text']


class QuestionSerializer(serializers.ModelSerializer):
    score = serializers.SerializerMethodField()  # эсептелген талаа

    class Meta:
        model = Question
        fields = [
            'id', 'text', 'subject', 'correct_answer',
            'option1', 'option2', 'option3', 'option4',
            'score'
        ]

    def get_score(self, obj):
        return 42
