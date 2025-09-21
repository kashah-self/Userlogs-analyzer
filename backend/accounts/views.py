import io
import datetime
import openpyxl
from django.http import JsonResponse, HttpResponse
from openpyxl import Workbook
from .models import User, UserLog
from django.views.decorators.csrf import csrf_exempt
from rest_framework import generics
from .models import User
from .serializers import UserSerializer

# -------------------------------
# Helper function to parse Excel dates
# -------------------------------
def parse_excel_date(cell_value):
    if isinstance(cell_value, datetime.datetime):
        return cell_value
    if isinstance(cell_value, str):
        for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y"):
            try:
                return datetime.datetime.strptime(cell_value, fmt)
            except ValueError:
                continue
        return None
    return None

# -------------------------------
# Import Excel → DB
# -------------------------------
@csrf_exempt
def import_excel(request):
    if request.method == "POST" and request.FILES.get("file"):
        try:
            excel_file = request.FILES["file"]
            wb = openpyxl.load_workbook(excel_file, data_only=True)

            # --------- Sheet 1: Users ----------
            if "Users" in wb.sheetnames:
                ws1 = wb["Users"]

                for idx, row in enumerate(ws1.iter_rows(values_only=True), start=1):
                    if idx == 1:  # Skip header
                        continue
                    if not row or row[0] is None:
                        continue

                    user_id   = int(row[0]) if row[0] else None
                    name      = row[1] if len(row) > 1 else None
                    email     = row[2] if len(row) > 2 else None
                    password  = row[3] if len(row) > 3 else None
                    status    = row[4] if len(row) > 4 else None
                    created   = parse_excel_date(row[5]) if len(row) > 5 else None
                    updated   = parse_excel_date(row[6]) if len(row) > 6 else None

                    if user_id and email:
                        User.objects.update_or_create(
                            user_id=user_id,
                            defaults={
                                "name": name,
                                "email": email,
                                "password": password,
                                "status": status,
                                "created_at": created,
                                "updated_at": updated,
                            },
                        )

            # --------- Sheet 2: Logs ----------
            if "logs" in wb.sheetnames:
                ws2 = wb["logs"]

                for idx, row in enumerate(ws2.iter_rows(values_only=True), start=1):
                    if idx == 1:  # Skip header
                        continue
                    if not row or row[0] is None:
                        continue

                    user_id   = int(row[0]) if row[0] else None
                    action    = row[1] if len(row) > 1 else None
                    logstatus = row[2] if len(row) > 2 else None
                    created   = parse_excel_date(row[3]) if len(row) > 3 else None
                    updated   = parse_excel_date(row[4]) if len(row) > 4 else None

                    try:
                        user = User.objects.get(user_id=user_id)
                        UserLog.objects.create(
                            user=user,
                            action_performed=action,
                            status=logstatus,
                            created_at=created,
                            updated_at=updated,
                        )
                    except User.DoesNotExist:
                        continue  # skip logs if user not found

            return JsonResponse({"message": "Excel imported successfully"})

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request"}, status=400)


# -------------------------------
# Export DB → Excel
# -------------------------------
def export_excel(request):
    try:
        wb = Workbook()

        # ---- Sheet 1: Users ----
        ws1 = wb.active
        ws1.title = "Users"
        ws1.append(["user_id", "name", "email", "password", "status", "created_at", "updated_at"])

        for u in User.objects.all():
            ws1.append([
                u.user_id,
                u.name,
                u.email,
                u.password,
                u.status,
                u.created_at.strftime("%d-%m-%Y") if u.created_at else "",
                u.updated_at.strftime("%d-%m-%Y") if u.updated_at else "",
            ])

        # ---- Sheet 2: User Summary ----
        ws2 = wb.create_sheet(title="User Summary")
        ws2.append(["User ID","User Email", "Successful Logins", "Failed Logins", "Successful Logouts", "Failed Logouts"])

        users = User.objects.all()
        for u in users:
            logs = UserLog.objects.filter(user=u)

            success_login = logs.filter(action_performed="login", status="successful").count()
            failed_login = logs.filter(action_performed="login", status="failed").count()
            success_logout = logs.filter(action_performed="logout", status="successful").count()
            failed_logout = logs.filter(action_performed="logout", status="failed").count()

            ws2.append([u.user_id,u.email, success_login, failed_login, success_logout, failed_logout])

        # Save to memory
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        # Return file
        response = HttpResponse(
            output,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="users_export.xlsx"'
        return response

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


class UserListView(generics.ListAPIView):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer