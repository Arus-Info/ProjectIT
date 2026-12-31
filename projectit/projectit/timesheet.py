import frappe


def on_submit_of_timesheet(doc, event):
    attendance_exists = frappe.db.exists(
        "Attendance",
        {"employee": doc.employee, "attendance_date": doc.start_date},
    )
    if not attendance_exists:
        attendance = frappe.new_doc("Attendance")
        attendance.employee = doc.employee
        attendance.attendance_date = doc.start_date
        # Employees can submit their timesheet but cannot create Attendance
        attendance.insert(ignore_permissions=True)
