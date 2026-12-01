"""وارد کردن فهرست تأییدشده‌ی آزمون‌ها برای حساب سرویس از فایل CSV.
ستون‌ها: lms_exam_id, نام مدرسه, نام درس, یادداشت تأیید, azmoon_exam_id (اختیاری)
فقط ردیف‌هایی که «یادداشت تأیید» دارند وارد می‌شوند؛ بقیه گزارش و رد می‌شوند.
اجرا (پیش‌نمایش):  python manage.py import_service_exam_grants --username azmoon --csv approved.csv
اجرا (ثبت):         python manage.py import_service_exam_grants --username azmoon --csv approved.csv --apply
این دستور فهرست را «جایگزین» نمی‌کند؛ فقط موارد تأییدشده را اضافه می‌کند."""
import csv

from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import User
from apps.exams.models import Exam, ServiceExamGrant


class Command(BaseCommand):
    help = "افزودن آزمون‌های تأییدشده (از CSV) به فهرست مجاز حساب سرویس."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--csv", required=True)
        parser.add_argument("--apply", action="store_true")

    def handle(self, *args, **o):
        user = User.objects.filter(username=o["username"], role=User.Role.SERVICE).first()
        if user is None:
            raise CommandError("حساب سرویس پیدا نشد.")
        try:
            with open(o["csv"], encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
        except OSError as e:
            raise CommandError(f"فایل خوانده نشد: {e}")
        ok_ids, rejected = [], []
        for i, r in enumerate(rows, start=2):
            raw = (r.get("lms_exam_id") or "").strip()
            note = (r.get("یادداشت تأیید") or r.get("یادداشت تأیید (بله / تاریخ هماهنگی)") or "").strip()
            if not raw.isdigit():
                rejected.append(f"سطر {i}: lms_exam_id نامعتبر ({raw!r})")
                continue
            if not note:
                rejected.append(f"سطر {i}: یادداشت تأیید خالی است (آزمون {raw} وارد نشد)")
                continue
            if not Exam.objects.filter(pk=int(raw)).exists():
                rejected.append(f"سطر {i}: آزمون {raw} در LMS پیدا نشد")
                continue
            ok_ids.append(int(raw))
        mode = "ثبت" if o["apply"] else "پیش‌نمایش (چیزی ثبت نشد)"
        self.stdout.write(f"{mode}: {len(ok_ids)} آزمون تأییدشده: {sorted(set(ok_ids))}")
        for msg in rejected:
            self.stdout.write("رد شد — " + msg)
        if o["apply"]:
            for pk in set(ok_ids):
                ServiceExamGrant.objects.get_or_create(user=user, exam_id=pk)
            self.stdout.write("فهرست مجاز به‌روز شد. با --list بررسی کنید.")
