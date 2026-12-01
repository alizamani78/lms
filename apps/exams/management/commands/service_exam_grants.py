"""مدیریت فهرست مجاز نمره‌گیری حساب سرویس (AZMOON).
  python manage.py service_exam_grants --username azmoon --add 101,102
  python manage.py service_exam_grants --username azmoon --remove 102
  python manage.py service_exam_grants --username azmoon --list"""
from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import User
from apps.exams.models import Exam, ServiceExamGrant


class Command(BaseCommand):
    help = "افزودن، حذف و نمایش فهرست آزمون‌های مجاز حساب سرویس."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--add", default="")
        parser.add_argument("--remove", default="")
        parser.add_argument("--list", action="store_true")

    def handle(self, *args, **o):
        user = User.objects.filter(username=o["username"], role=User.Role.SERVICE).first()
        if user is None:
            raise CommandError("حساب سرویس با این نام پیدا نشد.")
        ids = lambda s: [int(x) for x in s.split(",") if x.strip().isdigit()]
        if o["add"]:
            found = set(Exam.objects.filter(pk__in=ids(o["add"])).values_list("pk", flat=True))
            missing = set(ids(o["add"])) - found
            if missing:
                raise CommandError(f"آزمون‌های زیر پیدا نشدند: {sorted(missing)}")
            for pk in found:
                ServiceExamGrant.objects.get_or_create(user=user, exam_id=pk)
            self.stdout.write(f"به فهرست اضافه شد: {sorted(found)}")
        if o["remove"]:
            n, _ = ServiceExamGrant.objects.filter(user=user, exam_id__in=ids(o["remove"])).delete()
            self.stdout.write(f"از فهرست حذف شد: {n} مورد")
        if o["list"] or not (o["add"] or o["remove"]):
            rows = ServiceExamGrant.objects.filter(user=user).values_list("exam_id", flat=True).order_by("exam_id")
            self.stdout.write("فهرست مجاز: " + (", ".join(str(x) for x in rows) or "خالی"))
