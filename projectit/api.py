from datetime import date

import frappe


@frappe.whitelist()
def get_employee_id():
    employee_id = frappe.get_list(
        "Employee", filters={"user_id": frappe.session.user}, fields=["name"]
    )
    if employee_id:
        return employee_id[0].name


@frappe.whitelist()
def get_project_allocation():
    employee_id = get_employee_id()
    if frappe.has_permission("Project", ptype="read"):
        project_list = frappe.db.sql(
            """
            select pai.project_name
            from `tabProject Allocation and Instrucions` as  pai
            left join `tabEmployee Allocation Instruction` as  eai on eai.parent = pai.name
            left join tabProject as p on p.name = pai.project
            where eai.employee = %(employee_id)s and p.status = 'Open'
            """,
            {"employee_id": employee_id},
            as_dict=True,
        )
        return project_list
    else:
        return []


@frappe.whitelist()
def upload_base64_file(
    content: str,
    filename: str,
    dt: str | None = None,
    dn: str | None = None,
    fieldname: str | None = None,
):
    import base64
    import io
    from mimetypes import guess_type

    from frappe.handler import ALLOWED_MIMETYPES
    from PIL import Image, ImageOps

    decoded_content = base64.b64decode(content)
    content_type = guess_type(filename)[0]
    if content_type not in ALLOWED_MIMETYPES:
        frappe.throw(
            frappe._("You can only upload JPG, PNG, PDF, TXT or Microsoft documents.")
        )

    if content_type.startswith("image/jpeg"):
        # transpose the image according to the orientation tag, and remove the orientation data
        with Image.open(io.BytesIO(decoded_content)) as image:
            transpose_img = ImageOps.exif_transpose(image)
            # convert the image back to bytes
            file_content = io.BytesIO()
            transpose_img.save(file_content, format="JPEG")
            file_content = file_content.getvalue()
    else:
        file_content = decoded_content

    return frappe.get_doc(
        {
            "doctype": "File",
            "attached_to_doctype": dt,
            "attached_to_name": dn,
            "attached_to_field": fieldname,
            "folder": "Home",
            "file_name": filename,
            "content": file_content,
            "is_private": 1,
        }
    ).insert()


@frappe.whitelist()
def get_work_time_settings():
    return frappe.get_single("Work Time Settings")


@frappe.whitelist(allow_guest=True)  # nosemgrep: frappe-semgrep-rules.rules.security.guest-whitelisted-method # fmt: skip
def get_header_info():
    app_logo = frappe.get_single("Navbar Settings").app_logo
    company = frappe.get_single("Global Defaults").default_company
    return app_logo, company


@frappe.whitelist()
def get_instructions(project_name: str):
    employee_id = get_employee_id()
    if frappe.has_permission("Project", ptype="read"):
        data = frappe.db.sql(
            """
            SELECT pai.work_instruction, eai.instructions
            FROM `tabProject Allocation and Instrucions` as pai
            LEFT JOIN `tabEmployee Allocation Instruction` as eai
                ON eai.employee =  %(employee)s and eai.parent = pai.name
            WHERE pai.project_name = %(project_name)s
            ORDER BY  eai.modified DESC
            LIMIT 1
            """,
            {"employee": employee_id, "project_name": project_name},
            as_dict=True,
        )
        return data
    else:
        return []


@frappe.whitelist()
def get_team_members(project_name: str):
    if frappe.has_permission("Project", ptype="read"):
        data = frappe.db.sql(
            """
            select project_name,
            CONCAT('[',GROUP_CONCAT(JSON_OBJECT("employee_name",employee_name,"activity" , activity)),']') as members
            from(
                select eai.employee_name, pai.project_name, case when t.start_date then 'active' else 'inactive' end as activity
                from `tabProject Allocation and Instrucions` as pai
                left join `tabEmployee Allocation Instruction` as eai on eai.parent = pai.name
                left join `tabTimesheet` as t
                    on
                        t.employee = eai.employee
                        and t.parent_project = pai.project
                        and t.start_date = %(today)s
                        and t.docstatus = 0
                where pai.project_name = %(project_name)s
                ) as ts

            """,
            {"today": date.today(), "project_name": project_name},
            as_dict=True,
        )

        return data
    else:
        return []


@frappe.whitelist()
def get_employee_schedule():
    employee_id = get_employee_id()
    if frappe.has_permission("Project", ptype="read"):
        project_list = frappe.db.sql(
            """
            select pai.project_name
            from `tabEmployee Allocation Instruction` as  eai
            left join `tabProject Allocation and Instrucions` as  pai on eai.parent = pai.name
            where eai.employee = %(employee_id)s
            """,
            {"employee_id": employee_id},
            as_dict=True,
        )

        return project_list

    frappe.throw(msg="You Don't have enough Permission", exc=PermissionError)


@frappe.whitelist()
def project_with_members(employee_id: str):
    employee_id = get_employee_id()
    if employee_id:
        modules = frappe.get_list(
            "Mobile Module",
            parent_doctype="Employee",
            fields=["module_name"],
            filters={"parent": employee_id},
            pluck="module_name",
        )

        if "ManageIT" in modules:
            data = frappe.db.sql(
                """
                select p.project_name,
                CONCAT('[',GROUP_CONCAT(JSON_OBJECT("employee_name",employee_name,"activity" , activity)),']') as members
                from(
                    select eai.employee_name, pai.project_name, case when t.start_date then 'active' else 'inactive' end as activity
                    from `tabProject Allocation and Instrucions` as pai
                    right join `tabEmployee Allocation Instruction` as eai on eai.parent = pai.name
                    left join `tabTimesheet` as t
                        on
                            t.employee = eai.employee
                            and t.parent_project = pai.project
                            and t.start_date = %(today)s
                            and t.docstatus = 0
                    ) as ts
                RIGHT JOIN tabProject as p ON p.project_name = ts.project_name
                WHERE p.status = 'Open'
                GROUP BY project_name

                """,
                {"today": date.today()},
                as_dict=True,
            )

            return data

    frappe.throw(msg="You Don't have enough Permission", exc=PermissionError)


@frappe.whitelist()
def get_project_list():
    project_list = frappe.get_list(
        "Project", filters={"status": "Open"}, fields=["project_name"]
    )
    return project_list


@frappe.whitelist()
def get_modules_for_router():
    employee_id = get_employee_id()
    modules = frappe.get_list(
        "Mobile Module",
        parent_doctype="Employee",
        fields=["module_name"],
        filters={"parent": employee_id},
        pluck="module_name",
    )
    modules.append("home")
    modules = [m.lower() for m in modules]
    return modules


@frappe.whitelist()
def get_employee_with_workit(project_name: str):
    if frappe.has_permission("Employee", ptype="read"):
        employee = frappe.db.sql(
            """

            select mm.parent as name, e.employee_name
            from `tabMobile Module` as mm
            left join tabEmployee as e
                on mm.parent = e.name
            where module_name = "WorkIT"
            except
            select eai.employee as name, eai.employee_name
            from`tabProject Allocation and Instrucions` as pai
            left join `tabEmployee Allocation Instruction` as eai
                on eai.parent = pai.name
            where  pai.project_name = %(project_name)s
            """,
            {"project_name": project_name},
            as_dict=True,
        )
        return employee
    else:
        return []
