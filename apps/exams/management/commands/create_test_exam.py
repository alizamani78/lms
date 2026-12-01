"""ساخت یک آزمون تستی و یک دانش‌آموز تستی برای یک کلاس و یک درس مشخص.
  python manage.py create_test_exam --school "امام خمینی" --classroom 251 --subject "زمین شناسی"
دانش‌آموز تستی نقش student دارد، به کلاس اضافه می‌شود و رمزش تصادفی و غیرقابل استفاده است.
آزمون منتشرشده و در بازه‌ی زمانی فعال ساخته می‌شود. این دستور داده‌ی واقعی دانش‌آموزان را تغییر نمی‌دهد."""
import secrets
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.academics.models import ClassRoom
from apps.accounts.models import OrgUnit, User
from apps.courses.models import Course
from apps.exams.models import Exam


class Command(BaseCommand):
    help = "ساخت آزمون و دانش‌آموز تستی برای یک کلاس و درس مشخص."

    def add_arguments(self, parser):
        parser.add_argument("--school", required=True, help="بخشی از نام مدرسه")
        parser.add_argument("--classroom", required=True, help="نام کلاس، مثلاً 251")
        parser.add_argument("--subject", required=True, help="نام درس، مثلاً زمین شناسی")
        parser.add_argument("--minutes", type=int, default=30)

    def handle(self, *args, **o):
        schools = list(OrgUnit.objects.filter(kind="school", name__icontains=o["school"]))
        if len(schools) != 1:
            raise CommandError(f"مدرسه‌ی یکتا پیدا نشد ({len(schools)} مورد). نام کامل‌تری بدهید.")
        school = schools[0]
        cls = ClassRoom.objects.filter(school=school, name=o["classroom"], academic_year__is_current=True).first()
        if cls is None:
            raise CommandError("کلاس در سال تحصیلی جاری پیدا نشد.")
        course = Course.objects.filter(classroom=cls, subject__name=o["subject"]).select_related("subject").first()
        if course is None:
            raise CommandError("این درس برای این کلاس تعریف نشده است.")

        now = timezone.now()
        stamp = now.strftime("%Y%m%d%H%M")
        username = f"test_{cls.pk}_{stamp}"
        student = User.objects.create(username=username, first_name="تستی", last_name=f"کلاس {cls.name}",
                                      role=User.Role.STUDENT, org=school, is_active=True, email="",
                                      father_name="-", mobile="00000000000", gender="M", expert_kind="",
                                      personnel_code="", session_key="")
        student.set_unusable_password()
        student.save()
        cls.students.add(student)

        exam = Exam.objects.create(course=course, title=f"آزمون تستی {course.subject.name} — {cls.name}",
                                   starts_at=now - timedelta(minutes=5), ends_at=now + timedelta(days=2),
                                   duration_minutes=o["minutes"], is_published=True,
                                   instructions="این آزمون تستی است و نمره‌ی آن واقعی نیست.")
        self.stdout.write(f"مدرسه: {school.name} (شماره {school.pk})")
        self.stdout.write(f"کلاس: {cls.name} (شماره {cls.pk}) — درس: {course.subject.name} (درس کلاس {course.pk})")
        self.stdout.write(f"آزمون تستی: exam_id={exam.pk}  عنوان: {exam.title}")
        self.stdout.write(f"دانش‌آموز تستی: user_id={student.pk}  نام کاربری: {username}  (رمز ورود ندارد؛ فقط برای نمره‌ی تستی)")
