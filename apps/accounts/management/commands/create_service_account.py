"""ساخت حساب سرویس (مثلاً AZMOON) با کمترین دسترسی.
رمز از متغیر محیطی AZMOON_SERVICE_SECRET خوانده می‌شود و هرگز چاپ نمی‌شود.
اجرا: python manage.py create_service_account --username azmoon --schools 12,15
متغیر .env روی سرور: AZMOON_SERVICE_SECRET=<رمز قوی>"""
import os

from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import OrgUnit, SchoolMembership, User


class Command(BaseCommand):
    help = "ساخت یا به‌روزرسانی حساب سرویس با نقش service و عضویت در مدرسه‌های مشخص."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--schools", default="", help="اختیاری: شماره‌ی مدرسه‌ها با کاما (در صورت نبود، دسترسی به همه‌ی مدرسه‌ها)")

    def handle(self, *args, **o):
        secret = os.environ.get("AZMOON_SERVICE_SECRET", "")
        if len(secret) < 16:
            raise CommandError("متغیر AZMOON_SERVICE_SECRET در .env تعیین نشده یا کوتاه است (حداقل ۱۶ نویسه).")
        ids = [int(x) for x in o["schools"].split(",") if x.strip().isdigit()]
        schools = list(OrgUnit.objects.filter(pk__in=ids, kind="school")) if ids else []
        if ids and len(schools) != len(set(ids)):
            raise CommandError("برخی شماره‌ی مدرسه‌ها پیدا نشد.")
        user, created = User.objects.get_or_create(username=o["username"], defaults={"role": User.Role.SERVICE})
        user.role = User.Role.SERVICE
        user.is_active = True
        user.set_password(secret)
        user.save()
        for s in schools:
            SchoolMembership.objects.get_or_create(user=user, school=s)
        if schools:
            scope = f"عضو {len(schools)} مدرسه"
        else:
            scope = "دسترسی به همه‌ی مدرسه‌ها (شامل مدرسه‌های جدید)"
        self.stdout.write(f"{'ساخته شد' if created else 'به‌روزرسانی شد'}: حساب سرویس «{user.username}» با نقش سرویس؛ "
                          f"{scope}. رمز نمایش داده نشد.")
