from django.contrib import admin
from .models import Student, Subject, Question, Payment, Book

# -----------------
# STUDENT ADMIN
# -----------------
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('username', 'first_name', 'last_name', 'school', 'grade', 'paid', 'score')
    list_filter = ('paid', 'school', 'grade')
    search_fields = ('username', 'first_name', 'last_name', 'school')
    ordering = ('school', 'last_name')
    list_editable = ('paid',)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'student_name', 'amount', 'school_name', 'payer_name', 'transferred_at')
    list_filter = ('school_name', 'transferred_at')
    search_fields = ('student_name', 'payer_name', 'school_name')
    ordering = ('-transferred_at',)


# -----------------
# SUBJECT ADMIN
# -----------------
@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

# -----------------
# QUESTION ADMIN
# -----------------
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'subject', 'text', 'correct_answer',
        'option_a', 'option_b', 'option_c', 'option_d'
    )
    list_filter = ('subject',)
    search_fields = ('text',)

    def short_text(self, obj):
        return obj.text[:50] + "..."
    short_text.short_description = "Суроо"

# -----------------
# BOOK ADMIN
# -----------------
@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'title')
    search_fields = ('title',)