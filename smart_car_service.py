import tkinter as tk
from tkinter import ttk, messagebox


class User:
    def __init__(self, name, username, password, role):
        self.name = name
        self.username = username
        self.password = password
        self.role = role


class Admin(User):
    def __init__(self, name, username, password, role="Admin"):
        super().__init__(name, username, password, role)

    def add_employee(self, employee, data):
        if not isinstance(employee, User):
            raise ValueError("Invalid employee")

        for emp in data.employees:
            if emp.username == employee.username:
                raise ValueError("Username already exists")

        data.employees.append(employee)
        return employee

    def remove_employee(self, username, data):
        for employee in data.employees:
            if employee.username == username:
                if employee is self:
                    raise ValueError("You cannot remove the logged-in admin")

                data.employees.remove(employee)
                return True

        raise ValueError("Employee not found")

    def view_employees(self, data):
        return data.employees

    def add_service(self, service, data):
        if not isinstance(service, Service):
            raise ValueError("Invalid service")

        for item in data.services:
            if item.service_name.lower() == service.service_name.lower():
                raise ValueError("Service already exists")

        data.services.append(service)
        return service

    def remove_service(self, service, data):
        if service not in data.services:
            raise ValueError("Service not found")

        for order in data.orders:
            for order_service, saved_price in order.services:
                if order_service is service:
                    raise ValueError("This service is already used in an order")

        data.services.remove(service)
        return True


class Receptionist(User):
    def __init__(self, name, username, password, role="Receptionist"):
        super().__init__(name, username, password, role)

    def register_customer(self, name, phone, data):
        name = name.strip()
        phone = phone.strip()

        if not name or not phone:
            raise ValueError("Name and phone are required")

        for customer in data.customers:
            if customer.phone == phone:
                raise ValueError("Customer phone already exists")

        customer = Customer(name, phone)
        data.customers.append(customer)
        return customer

    def register_car(self, customer, car_type, plate_number, data):
        if customer not in data.customers:
            raise ValueError("Customer not found")

        car_type = car_type.strip()
        plate_number = plate_number.strip()

        if not car_type or not plate_number:
            raise ValueError("Car type and plate number are required")

        for car in data.cars:
            if car.customer is customer:
                raise ValueError("This customer already has a car")

            if car.plate_number.lower() == plate_number.lower():
                raise ValueError("Plate number already exists")

        car = Car(car_type, plate_number, customer)
        data.cars.append(car)
        return car

    def create_order(self, car, problem, data):
        if car not in data.cars:
            raise ValueError("Car not found")

        problem = problem.strip()
        if not problem:
            raise ValueError("Problem description is required")

        order = MaintenanceOrder(car, problem)
        data.orders.append(order)
        return order

    def assign_mechanic(self, order, mechanic, data):
        if order not in data.orders:
            raise ValueError("Order not found")

        if mechanic not in data.employees or not isinstance(mechanic, Mechanic):
            raise ValueError("Please select a valid mechanic")

        order.mechanic = mechanic
        return True

    def add_service_to_order(self, order, service):
        order.add_service(service)

    def create_invoice(self, order, data):
        if order not in data.orders:
            raise ValueError("Order not found")

        for invoice in data.invoices:
            if invoice.order is order:
                raise ValueError("Invoice already exists for this order")

        invoice = Invoice(order)
        data.invoices.append(invoice)
        return invoice

    def receive_payment(self, invoice):
        return invoice.receive_payment()


class Mechanic(User):
    def __init__(self, name, username, password, role, specialization):
        super().__init__(name, username, password, role)
        self.specialization = specialization

    def view_orders(self, all_orders):
        return [order for order in all_orders if order.mechanic is self]

    def update_status(self, order, new_status):
        if order.mechanic is not self:
            raise ValueError("This order is not assigned to you")

        transitions = {
            "Pending": ["In Progress", "Cancelled"],
            "In Progress": ["Completed", "Cancelled"],
            "Completed": [],
            "Cancelled": []
        }

        if new_status not in transitions.get(order.status, []):
            raise ValueError("This status change is not allowed")

        order.status = new_status
        return True

    def add_repair_notes(self, order, note):
        if order.mechanic is not self:
            raise ValueError("This order is not assigned to you")

        note = note.strip()
        if not note:
            raise ValueError("Note cannot be empty")

        order.repair_notes.append(note)


class Customer:
    def __init__(self, name, phone):
        self.name = name
        self.phone = phone

    def display_info(self):
        return f"{self.name} - {self.phone}"


class Car:
    def __init__(self, car_type, plate_number, customer):
        self.car_type = car_type
        self.plate_number = plate_number
        self.customer = customer

    def car_info(self):
        return f"{self.customer.name} - {self.car_type} - {self.plate_number}"


class Service:
    def __init__(self, service_name, price):
        service_name = service_name.strip()
        if not service_name:
            raise ValueError("Service name is required")

        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValueError("Price must be a number")

        if price <= 0:
            raise ValueError("Price must be greater than zero")

        self.service_name = service_name
        self.price = price

    def display_service(self):
        return f"{self.service_name}: {self.price:.2f} EGP"


class MaintenanceOrder:
    def __init__(self, car, problem):
        self.car = car
        self.mechanic = None
        self.problem = problem
        self.status = "Pending"
        self.services = []
        self.repair_notes = []

    def display_order(self):
        mechanic_name = self.mechanic.name if self.mechanic else "Not assigned"
        return (
            f"Customer: {self.car.customer.name}\n"
            f"Car: {self.car.car_type}\n"
            f"Plate: {self.car.plate_number}\n"
            f"Mechanic: {mechanic_name}\n"
            f"Problem: {self.problem}\n"
            f"Status: {self.status}"
        )

    def add_service(self, service):
        if not isinstance(service, Service):
            raise ValueError("Invalid service")

        for item in self.services:
            if item[0] is service:
                raise ValueError("Service already added to this order")

        self.services.append((service, service.price))

    def remove_service(self, service):
        for item in self.services:
            if item[0] is service:
                self.services.remove(item)
                return True

        raise ValueError("Service not found in this order")

    def calc_total(self):
        return sum(saved_price for service, saved_price in self.services)


class Invoice:
    def __init__(self, order):
        if order.status != "Completed":
            raise ValueError("Cannot create invoice before maintenance is completed")

        if order.mechanic is None:
            raise ValueError("No mechanic assigned to this order")

        if not order.services:
            raise ValueError("Add at least one service before creating an invoice")

        self.order = order
        self.total = order.calc_total()
        self.payment_status = "Unpaid"
        self.payment_method = "Cash"

    def display_invoice(self):
        return (
            "===== INVOICE =====\n"
            f"Customer: {self.order.car.customer.name}\n"
            f"Car: {self.order.car.car_type}\n"
            f"Plate: {self.order.car.plate_number}\n"
            f"Total: {self.total:.2f} EGP\n"
            f"Payment Status: {self.payment_status}\n"
            f"Payment Method: {self.payment_method}"
        )

    def receive_payment(self):
        if self.payment_status == "Unpaid":
            self.payment_status = "Paid"
            return "Payment received successfully"

        return "Invoice already paid"


class DataStore:
    def __init__(self):
        self.employees = []
        self.customers = []
        self.cars = []
        self.orders = []
        self.services = []
        self.invoices = []


def login(username, password, employees):
    for employee in employees:
        if employee.username == username and employee.password == password:
            return employee
    return None


class SmartCarServiceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Car Service Management System")
        self.root.geometry("1050x680")
        self.root.minsize(900, 600)
        self.root.configure(bg="#F3F5F9")

        self.data = DataStore()
        self.current_user = None
        self.content = None

        self.setup_style()
        self.add_demo_data()
        self.show_login()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            rowheight=29,
            font=("Arial", 10),
            background="white",
            fieldbackground="white"
        )
        style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold"),
            background="#E7ECF4"
        )
        style.map("Treeview", background=[("selected", "#D8E7F7")])

    def add_demo_data(self):
        self.data.employees.extend([
            Admin("Ahmed", "ahmed", "1234"),
            Receptionist("Sara", "sara", "5678"),
            Mechanic("Mohamed", "mohamed", "9999", "Mechanic", "Brakes")
        ])

        self.data.services.extend([
            Service("Brake Repair", 800),
            Service("Oil Change", 500),
            Service("Tire Replacement", 1200),
            Service("Engine Check", 650)
        ])

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def make_button(self, parent, text, command, color="#E76F51", width=18):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 10, "bold"),
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            width=width,
            padx=8,
            pady=9
        )


    def show_login(self):
        self.current_user = None
        self.clear_window()

        outer = tk.Frame(self.root, bg="#1B263B")
        outer.pack(fill="both", expand=True)

        card = tk.Frame(outer, bg="white", padx=45, pady=35)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            card,
            text="SMART CAR SERVICE",
            font=("Arial", 21, "bold"),
            bg="white",
            fg="#1B263B"
        ).pack(pady=(0, 8))

        tk.Label(
            card,
            text="Management System",
            font=("Arial", 11),
            bg="white",
            fg="#687386"
        ).pack(pady=(0, 25))

        tk.Label(
            card, text="Username", bg="white",
            fg="#1B263B", font=("Arial", 10, "bold")
        ).pack(anchor="w")

        self.username_entry = tk.Entry(
            card, font=("Arial", 12), width=30, relief="solid", bd=1
        )
        self.username_entry.pack(pady=(6, 15), ipady=7)

        tk.Label(
            card, text="Password", bg="white",
            fg="#1B263B", font=("Arial", 10, "bold")
        ).pack(anchor="w")

        self.password_entry = tk.Entry(
            card, font=("Arial", 12), width=30,
            relief="solid", bd=1, show="*"
        )
        self.password_entry.pack(pady=(6, 20), ipady=7)

        self.make_button(
            card, "LOGIN", self.check_login, color="#E76F51", width=27
        ).pack(fill="x")

        tk.Label(
            card,
            text="Demo: ahmed/1234 | sara/5678 | mohamed/9999",
            bg="white", fg="#687386", font=("Arial", 8)
        ).pack(pady=(18, 0))

        self.username_entry.focus()
        self.root.bind("<Return>", lambda event: self.check_login())

    def check_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning("Missing Data", "Enter username and password.")
            return

        employee = login(username, password, self.data.employees)

        if employee is None:
            messagebox.showerror("Login Failed", "Invalid username or password.")
            self.password_entry.delete(0, tk.END)
            return

        self.root.unbind("<Return>")
        self.current_user = employee
        self.show_dashboard()


    def show_dashboard(self):
        self.clear_window()

        header = tk.Frame(self.root, bg="#1B263B", height=75)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="SMART CAR SERVICE",
            font=("Arial", 17, "bold"),
            bg="#1B263B", fg="white"
        ).pack(side="left", padx=25)

        tk.Label(
            header,
            text=f"{self.current_user.name}  |  {self.current_user.role}",
            font=("Arial", 10, "bold"),
            bg="#1B263B", fg="#F4F6FA"
        ).pack(side="right", padx=25)

        body = tk.Frame(self.root, bg="#F3F5F9")
        body.pack(fill="both", expand=True)

        sidebar = tk.Frame(body, bg="#26364F", width=215)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        self.content = tk.Frame(body, bg="#F3F5F9", padx=25, pady=22)
        self.content.pack(side="right", fill="both", expand=True)

        tk.Label(
            sidebar, text="MAIN MENU",
            bg="#26364F", fg="#AEBBD0",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=18, pady=(25, 12))

        role = self.current_user.role

        if role == "Admin":
            menu = [
                ("Dashboard", self.show_admin_home),
                ("Employees", self.show_employees),
                ("Services", self.show_services),
                ("Customers & Cars", self.show_customers),
                ("Maintenance Orders", self.show_all_orders),
                ("Invoices", self.show_invoices),
                ("Reports", self.show_reports)
            ]
        elif role == "Receptionist":
            menu = [
                ("Dashboard", self.show_reception_home),
                ("Register Customer", self.show_register_customer),
                ("Register Car", self.show_register_car),
                ("Create Order", self.show_create_order),
                ("Maintenance Orders", self.show_reception_orders),
                ("Invoices & Payments", self.show_invoices)
            ]
        else:
            menu = [
                ("Dashboard", self.show_mechanic_home),
                ("My Orders", self.show_mechanic_orders)
            ]

        for label, command in menu:
            tk.Button(
                sidebar,
                text=label,
                command=command,
                bg="#26364F",
                fg="white",
                activebackground="#3A5275",
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=20,
                pady=11,
                font=("Arial", 10),
                cursor="hand2"
            ).pack(fill="x", padx=7, pady=2)

        tk.Frame(sidebar, bg="#26364F").pack(fill="both", expand=True)

        tk.Button(
            sidebar,
            text="LOGOUT",
            command=self.show_login,
            bg="#B94A48",
            fg="white",
            activebackground="#963B39",
            relief="flat",
            font=("Arial", 10, "bold"),
            cursor="hand2",
            pady=10
        ).pack(fill="x", padx=12, pady=18)

        if role == "Admin":
            self.show_admin_home()
        elif role == "Receptionist":
            self.show_reception_home()
        else:
            self.show_mechanic_home()

    def page_title(self, title, subtitle=""):
        for widget in self.content.winfo_children():
            widget.destroy()

        tk.Label(
            self.content, text=title,
            font=("Arial", 21, "bold"),
            bg="#F3F5F9", fg="#1B263B"
        ).pack(anchor="w")

        if subtitle:
            tk.Label(
                self.content, text=subtitle,
                font=("Arial", 10),
                bg="#F3F5F9", fg="#687386"
            ).pack(anchor="w", pady=(5, 18))
        else:
            tk.Frame(self.content, bg="#F3F5F9", height=15).pack()

    def create_table(self, parent, columns, headings, height=12):
        wrapper = tk.Frame(parent, bg="#F3F5F9")
        wrapper.pack(fill="both", expand=True, pady=10)

        tree = ttk.Treeview(
            wrapper, columns=columns, show="headings", height=height
        )

        for column, heading in zip(columns, headings):
            tree.heading(column, text=heading)
            tree.column(column, width=130, anchor="center")

        scrollbar = ttk.Scrollbar(
            wrapper, orient="vertical", command=tree.yview
        )
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return tree


    def show_admin_home(self):
        self.page_title("Admin Dashboard", "Manage employees, services and system records.")

        cards = [
            ("Employees", len(self.data.employees)),
            ("Customers", len(self.data.customers)),
            ("Cars", len(self.data.cars)),
            ("Orders", len(self.data.orders)),
            ("Invoices", len(self.data.invoices))
        ]

        row = tk.Frame(self.content, bg="#F3F5F9")
        row.pack(fill="x", pady=15)

        for title, value in cards:
            card = tk.Frame(row, bg="white", padx=15, pady=22)
            card.pack(side="left", fill="both", expand=True, padx=5)
            tk.Label(
                card, text=str(value),
                font=("Arial", 23, "bold"),
                bg="white", fg="#E76F51"
            ).pack()
            tk.Label(
                card, text=title,
                font=("Arial", 10, "bold"),
                bg="white", fg="#26364F"
            ).pack(pady=(5, 0))

        tk.Label(
            self.content,
            text="Choose a section from the left menu to manage the system.",
            bg="#F3F5F9", fg="#687386",
            font=("Arial", 11)
        ).pack(anchor="w", pady=25)

    def show_employees(self):
        self.page_title("Employee Management", "Add, view and remove system employees.")

        buttons = tk.Frame(self.content, bg="#F3F5F9")
        buttons.pack(fill="x")

        self.make_button(
            buttons, "Add Employee", self.add_employee_dialog
        ).pack(side="left", padx=(0, 8))

        self.make_button(
            buttons, "Remove Selected", self.remove_selected_employee,
            color="#B94A48"
        ).pack(side="left")

        tree = self.create_table(
            self.content,
            ("name", "username", "role", "specialization"),
            ("Name", "Username", "Role", "Specialization")
        )
        self.employee_tree = tree

        for employee in self.data.employees:
            specialization = getattr(employee, "specialization", "-")
            tree.insert(
                "", "end", iid=str(id(employee)),
                values=(employee.name, employee.username, employee.role, specialization)
            )

    def add_employee_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Employee")
        dialog.geometry("390x430")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()

        fields = {}
        form = tk.Frame(dialog, bg="white", padx=25, pady=20)
        form.pack(fill="both", expand=True)

        tk.Label(
            form, text="Add New Employee",
            font=("Arial", 16, "bold"), bg="white", fg="#1B263B"
        ).pack(pady=(0, 15))

        for label in ("Name", "Username", "Password"):
            tk.Label(form, text=label, bg="white", anchor="w").pack(fill="x")
            entry = tk.Entry(form, font=("Arial", 11), show="*" if label == "Password" else "")
            entry.pack(fill="x", pady=(4, 10), ipady=5)
            fields[label] = entry

        tk.Label(form, text="Role", bg="white", anchor="w").pack(fill="x")
        role_box = ttk.Combobox(
            form, values=("Admin", "Receptionist", "Mechanic"),
            state="readonly"
        )
        role_box.set("Receptionist")
        role_box.pack(fill="x", pady=(4, 10), ipady=3)

        tk.Label(form, text="Specialization (Mechanic only)", bg="white").pack(anchor="w")
        specialization_entry = tk.Entry(form, font=("Arial", 11))
        specialization_entry.pack(fill="x", pady=(4, 12), ipady=5)

        def save_employee():
            name = fields["Name"].get().strip()
            username = fields["Username"].get().strip()
            password = fields["Password"].get()
            role = role_box.get()

            if not name or not username or not password:
                messagebox.showwarning("Missing Data", "Complete all required fields.", parent=dialog)
                return

            try:
                if role == "Admin":
                    employee = Admin(name, username, password)
                elif role == "Receptionist":
                    employee = Receptionist(name, username, password)
                else:
                    specialization = specialization_entry.get().strip()
                    if not specialization:
                        raise ValueError("Enter mechanic specialization")
                    employee = Mechanic(
                        name, username, password, "Mechanic", specialization
                    )

                self.current_user.add_employee(employee, self.data)
                messagebox.showinfo("Success", "Employee added successfully.", parent=dialog)
                dialog.destroy()
                self.show_employees()
            except ValueError as error:
                messagebox.showerror("Error", str(error), parent=dialog)

        self.make_button(form, "SAVE EMPLOYEE", save_employee).pack(fill="x")

    def remove_selected_employee(self):
        selected = self.employee_tree.selection()
        if not selected:
            messagebox.showwarning("Select Employee", "Select an employee first.")
            return

        employee = next(
            (item for item in self.data.employees if str(id(item)) == selected[0]),
            None
        )
        if employee is None:
            return

        if not messagebox.askyesno(
            "Confirm Delete", f"Remove {employee.name}?"
        ):
            return

        try:
            self.current_user.remove_employee(employee.username, self.data)
            self.show_employees()
            messagebox.showinfo("Success", "Employee removed.")
        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def show_services(self):
        self.page_title("Services Management", "Manage maintenance services and their prices.")

        buttons = tk.Frame(self.content, bg="#F3F5F9")
        buttons.pack(fill="x")

        self.make_button(
            buttons, "Add Service", self.add_service_dialog
        ).pack(side="left", padx=(0, 8))

        self.make_button(
            buttons, "Remove Selected", self.remove_selected_service,
            color="#B94A48"
        ).pack(side="left")

        tree = self.create_table(
            self.content, ("service", "price"),
            ("Service Name", "Price (EGP)")
        )
        self.service_tree = tree

        for service in self.data.services:
            tree.insert(
                "", "end", iid=str(id(service)),
                values=(service.service_name, f"{service.price:.2f}")
            )

    def add_service_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Service")
        dialog.geometry("350x260")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(
            dialog, text="Service Name", bg="white"
        ).pack(anchor="w", padx=25, pady=(25, 5))
        name_entry = tk.Entry(dialog, font=("Arial", 11))
        name_entry.pack(fill="x", padx=25, ipady=5)

        tk.Label(
            dialog, text="Price (EGP)", bg="white"
        ).pack(anchor="w", padx=25, pady=(12, 5))
        price_entry = tk.Entry(dialog, font=("Arial", 11))
        price_entry.pack(fill="x", padx=25, ipady=5)

        def save():
            try:
                service = Service(name_entry.get(), price_entry.get())
                self.current_user.add_service(service, self.data)
                dialog.destroy()
                self.show_services()
                messagebox.showinfo("Success", "Service added.")
            except ValueError as error:
                messagebox.showerror("Error", str(error), parent=dialog)

        self.make_button(
            dialog, "SAVE SERVICE", save
        ).pack(fill="x", padx=25, pady=20)

    def remove_selected_service(self):
        selected = self.service_tree.selection()
        if not selected:
            messagebox.showwarning("Select Service", "Select a service first.")
            return

        service = next(
            (item for item in self.data.services if str(id(item)) == selected[0]),
            None
        )
        if service is None:
            return

        if not messagebox.askyesno("Confirm Delete", f"Remove {service.service_name}?"):
            return

        try:
            self.current_user.remove_service(service, self.data)
            self.show_services()
            messagebox.showinfo("Success", "Service removed.")
        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def show_customers(self):
        self.page_title("Customers & Cars", "View registered customers and their cars.")

        tree = self.create_table(
            self.content,
            ("customer", "phone", "car", "plate"),
            ("Customer", "Phone", "Car Type", "Plate Number")
        )

        for customer in self.data.customers:
            car = next(
                (item for item in self.data.cars if item.customer is customer),
                None
            )
            tree.insert(
                "", "end",
                values=(
                    customer.name,
                    customer.phone,
                    car.car_type if car else "-",
                    car.plate_number if car else "-"
                )
            )

    def show_all_orders(self):
        self.page_title("Maintenance Orders", "Overview of all maintenance orders.")

        tree = self.create_table(
            self.content,
            ("customer", "car", "plate", "mechanic", "problem", "status"),
            ("Customer", "Car", "Plate", "Mechanic", "Problem", "Status")
        )

        for order in self.data.orders:
            tree.insert(
                "", "end",
                values=(
                    order.car.customer.name,
                    order.car.car_type,
                    order.car.plate_number,
                    order.mechanic.name if order.mechanic else "Not assigned",
                    order.problem,
                    order.status
                )
            )

    def show_invoices(self):
        self.page_title("Invoices & Payments", "View invoices and record cash payments.")

        tree = self.create_table(
            self.content,
            ("customer", "car", "total", "payment", "method"),
            ("Customer", "Car", "Total (EGP)", "Payment Status", "Method")
        )
        self.invoice_tree = tree

        for invoice in self.data.invoices:
            tree.insert(
                "", "end", iid=str(id(invoice)),
                values=(
                    invoice.order.car.customer.name,
                    invoice.order.car.car_type,
                    f"{invoice.total:.2f}",
                    invoice.payment_status,
                    invoice.payment_method
                )
            )

        actions = tk.Frame(self.content, bg="#F3F5F9")
        actions.pack(fill="x", pady=8)

        self.make_button(
            actions, "View Selected Invoice", self.view_selected_invoice,
            color="#425B7A"
        ).pack(side="left", padx=(0, 8))

        if self.current_user.role == "Receptionist":
            self.make_button(
                actions, "Receive Cash Payment", self.pay_selected_invoice,
                color="#2D8A61"
            ).pack(side="left")

    def view_selected_invoice(self):
        selected = self.invoice_tree.selection()
        if not selected:
            messagebox.showwarning("Select Invoice", "Select an invoice first.")
            return

        invoice = next(
            (item for item in self.data.invoices if str(id(item)) == selected[0]),
            None
        )
        if invoice:
            messagebox.showinfo("Invoice Details", invoice.display_invoice())

    def pay_selected_invoice(self):
        selected = self.invoice_tree.selection()
        if not selected:
            messagebox.showwarning("Select Invoice", "Select an invoice first.")
            return

        invoice = next(
            (item for item in self.data.invoices if str(id(item)) == selected[0]),
            None
        )
        if invoice is None:
            return

        result = self.current_user.receive_payment(invoice)
        messagebox.showinfo("Payment", result)
        self.show_invoices()

    def show_reports(self):
        self.page_title("Reports", "A quick summary of the service center.")

        paid_total = sum(
            invoice.total for invoice in self.data.invoices
            if invoice.payment_status == "Paid"
        )
        unpaid_total = sum(
            invoice.total for invoice in self.data.invoices
            if invoice.payment_status == "Unpaid"
        )
        completed = sum(1 for order in self.data.orders if order.status == "Completed")
        pending = sum(1 for order in self.data.orders if order.status == "Pending")
        in_progress = sum(1 for order in self.data.orders if order.status == "In Progress")

        report = (
            f"Total Employees: {len(self.data.employees)}\n\n"
            f"Total Customers: {len(self.data.customers)}\n\n"
            f"Total Cars: {len(self.data.cars)}\n\n"
            f"Total Orders: {len(self.data.orders)}\n"
            f"Pending Orders: {pending}\n"
            f"In Progress Orders: {in_progress}\n"
            f"Completed Orders: {completed}\n\n"
            f"Paid Amount: {paid_total:.2f} EGP\n"
            f"Unpaid Amount: {unpaid_total:.2f} EGP"
        )

        tk.Label(
            self.content, text=report,
            justify="left", anchor="w",
            font=("Arial", 12),
            bg="white", fg="#1B263B",
            padx=25, pady=25
        ).pack(fill="x", pady=10)


    def show_reception_home(self):
        self.page_title("Receptionist Dashboard", "Register customers, create orders and handle invoices.")

        info = (
            f"Registered Customers: {len(self.data.customers)}\n\n"
            f"Registered Cars: {len(self.data.cars)}\n\n"
            f"Maintenance Orders: {len(self.data.orders)}\n\n"
            f"Invoices: {len(self.data.invoices)}"
        )
        tk.Label(
            self.content, text=info,
            justify="left", anchor="w",
            font=("Arial", 13),
            bg="white", fg="#1B263B",
            padx=25, pady=25
        ).pack(fill="x", pady=15)

    def show_register_customer(self):
        self.page_title("Register Customer", "Enter the customer's name and phone number.")

        form = tk.Frame(self.content, bg="white", padx=25, pady=25)
        form.pack(fill="x", pady=10)

        tk.Label(form, text="Customer Name", bg="white").pack(anchor="w")
        name_entry = tk.Entry(form, font=("Arial", 11))
        name_entry.pack(fill="x", pady=(5, 15), ipady=6)

        tk.Label(form, text="Phone Number", bg="white").pack(anchor="w")
        phone_entry = tk.Entry(form, font=("Arial", 11))
        phone_entry.pack(fill="x", pady=(5, 15), ipady=6)

        def save_customer():
            try:
                customer = self.current_user.register_customer(
                    name_entry.get(), phone_entry.get(), self.data
                )
                messagebox.showinfo(
                    "Success", f"Customer {customer.name} registered."
                )
                name_entry.delete(0, tk.END)
                phone_entry.delete(0, tk.END)
            except ValueError as error:
                messagebox.showerror("Error", str(error))

        self.make_button(form, "REGISTER CUSTOMER", save_customer).pack(anchor="w")

    def show_register_car(self):
        self.page_title("Register Car", "Select a customer and enter the car details.")

        if not self.data.customers:
            messagebox.showinfo("No Customers", "Register a customer first.")
            return

        form = tk.Frame(self.content, bg="white", padx=25, pady=25)
        form.pack(fill="x", pady=10)

        tk.Label(form, text="Customer", bg="white").pack(anchor="w")
        customer_values = [
            f"{customer.name} | {customer.phone}" for customer in self.data.customers
        ]
        customer_box = ttk.Combobox(
            form, values=customer_values, state="readonly", font=("Arial", 10)
        )
        customer_box.pack(fill="x", pady=(5, 15), ipady=4)
        customer_box.current(0)

        tk.Label(form, text="Car Type", bg="white").pack(anchor="w")
        type_entry = tk.Entry(form, font=("Arial", 11))
        type_entry.pack(fill="x", pady=(5, 15), ipady=6)

        tk.Label(form, text="Plate Number", bg="white").pack(anchor="w")
        plate_entry = tk.Entry(form, font=("Arial", 11))
        plate_entry.pack(fill="x", pady=(5, 15), ipady=6)

        def save_car():
            try:
                customer = self.data.customers[customer_box.current()]
                car = self.current_user.register_car(
                    customer, type_entry.get(), plate_entry.get(), self.data
                )
                messagebox.showinfo("Success", f"Car registered: {car.car_type}")
                self.show_register_car()
            except ValueError as error:
                messagebox.showerror("Error", str(error))

        self.make_button(form, "REGISTER CAR", save_car).pack(anchor="w")

    def show_create_order(self):
        self.page_title("Create Maintenance Order", "Select a car, describe the problem and assign a mechanic.")

        if not self.data.cars:
            messagebox.showinfo("No Cars", "Register a customer and car first.")
            return

        mechanics = [
            employee for employee in self.data.employees
            if isinstance(employee, Mechanic)
        ]
        if not mechanics:
            messagebox.showinfo("No Mechanics", "Ask the admin to add a mechanic first.")
            return

        form = tk.Frame(self.content, bg="white", padx=25, pady=22)
        form.pack(fill="x", pady=10)

        tk.Label(form, text="Car", bg="white").pack(anchor="w")
        car_values = [
            f"{car.customer.name} | {car.car_type} | {car.plate_number}"
            for car in self.data.cars
        ]
        car_box = ttk.Combobox(
            form, values=car_values, state="readonly", font=("Arial", 10)
        )
        car_box.pack(fill="x", pady=(5, 12), ipady=4)
        car_box.current(0)

        tk.Label(form, text="Problem Description", bg="white").pack(anchor="w")
        problem_entry = tk.Entry(form, font=("Arial", 11))
        problem_entry.pack(fill="x", pady=(5, 12), ipady=6)

        tk.Label(form, text="Assign Mechanic", bg="white").pack(anchor="w")
        mechanic_values = [
            f"{mechanic.name} | {mechanic.specialization}"
            for mechanic in mechanics
        ]
        mechanic_box = ttk.Combobox(
            form, values=mechanic_values, state="readonly", font=("Arial", 10)
        )
        mechanic_box.pack(fill="x", pady=(5, 15), ipady=4)
        mechanic_box.current(0)

        def save_order():
            try:
                car = self.data.cars[car_box.current()]
                mechanic = mechanics[mechanic_box.current()]
                order = self.current_user.create_order(
                    car, problem_entry.get(), self.data
                )
                self.current_user.assign_mechanic(order, mechanic, self.data)
                messagebox.showinfo(
                    "Success", "Maintenance order created and mechanic assigned."
                )
                problem_entry.delete(0, tk.END)
            except (ValueError, IndexError) as error:
                messagebox.showerror("Error", str(error))

        self.make_button(form, "CREATE ORDER", save_order).pack(anchor="w")

    def show_reception_orders(self):
        self.page_title("Maintenance Orders", "Select an order to add services or create an invoice.")

        tree = self.create_table(
            self.content,
            ("customer", "car", "plate", "mechanic", "problem", "status", "total"),
            ("Customer", "Car", "Plate", "Mechanic", "Problem", "Status", "Total")
        )
        self.reception_order_tree = tree

        for order in self.data.orders:
            tree.insert(
                "", "end", iid=str(id(order)),
                values=(
                    order.car.customer.name,
                    order.car.car_type,
                    order.car.plate_number,
                    order.mechanic.name if order.mechanic else "Not assigned",
                    order.problem,
                    order.status,
                    f"{order.calc_total():.2f}"
                )
            )

        actions = tk.Frame(self.content, bg="#F3F5F9")
        actions.pack(fill="x", pady=8)

        self.make_button(
            actions, "Add Service", self.add_service_to_selected_order
        ).pack(side="left", padx=(0, 8))

        self.make_button(
            actions, "Create Invoice", self.create_invoice_for_selected_order,
            color="#2D8A61"
        ).pack(side="left")

    def get_selected_reception_order(self):
        selected = self.reception_order_tree.selection()
        if not selected:
            messagebox.showwarning("Select Order", "Select an order first.")
            return None

        return next(
            (order for order in self.data.orders if str(id(order)) == selected[0]),
            None
        )

    def add_service_to_selected_order(self):
        order = self.get_selected_reception_order()
        if order is None:
            return

        if not self.data.services:
            messagebox.showinfo("No Services", "Ask the admin to add services first.")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Add Service to Order")
        dialog.geometry("370x220")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(
            dialog, text="Choose Service", bg="white",
            font=("Arial", 11, "bold")
        ).pack(pady=(25, 10))

        service_values = [
            f"{service.service_name} - {service.price:.2f} EGP"
            for service in self.data.services
        ]
        service_box = ttk.Combobox(
            dialog, values=service_values, state="readonly", width=35
        )
        service_box.pack(pady=5)
        service_box.current(0)

        def add():
            try:
                service = self.data.services[service_box.current()]
                self.current_user.add_service_to_order(order, service)
                dialog.destroy()
                self.show_reception_orders()
                messagebox.showinfo("Success", "Service added to order.")
            except (ValueError, IndexError) as error:
                messagebox.showerror("Error", str(error), parent=dialog)

        self.make_button(dialog, "ADD SERVICE", add).pack(pady=20)

    def create_invoice_for_selected_order(self):
        order = self.get_selected_reception_order()
        if order is None:
            return

        try:
            invoice = self.current_user.create_invoice(order, self.data)
            messagebox.showinfo("Invoice Created", invoice.display_invoice())
            self.show_reception_orders()
        except ValueError as error:
            messagebox.showerror("Cannot Create Invoice", str(error))


    def show_mechanic_home(self):
        self.page_title("Mechanic Dashboard", "View and update the maintenance orders assigned to you.")

        my_orders = self.current_user.view_orders(self.data.orders)
        pending = sum(1 for order in my_orders if order.status == "Pending")
        in_progress = sum(1 for order in my_orders if order.status == "In Progress")
        completed = sum(1 for order in my_orders if order.status == "Completed")

        summary = (
            f"My Assigned Orders: {len(my_orders)}\n\n"
            f"Pending: {pending}\n\n"
            f"In Progress: {in_progress}\n\n"
            f"Completed: {completed}"
        )

        tk.Label(
            self.content, text=summary,
            justify="left", anchor="w",
            font=("Arial", 13),
            bg="white", fg="#1B263B",
            padx=25, pady=25
        ).pack(fill="x", pady=15)

    def show_mechanic_orders(self):
        self.page_title("My Maintenance Orders", "Only orders assigned to your account are displayed.")

        tree = self.create_table(
            self.content,
            ("customer", "car", "plate", "problem", "status", "services"),
            ("Customer", "Car", "Plate", "Problem", "Status", "Total")
        )
        self.mechanic_order_tree = tree

        my_orders = self.current_user.view_orders(self.data.orders)

        for order in my_orders:
            tree.insert(
                "", "end", iid=str(id(order)),
                values=(
                    order.car.customer.name,
                    order.car.car_type,
                    order.car.plate_number,
                    order.problem,
                    order.status,
                    f"{order.calc_total():.2f}"
                )
            )

        actions = tk.Frame(self.content, bg="#F3F5F9")
        actions.pack(fill="x", pady=8)

        self.make_button(
            actions, "Update Status", self.update_selected_order_status
        ).pack(side="left", padx=(0, 8))

        self.make_button(
            actions, "Add Repair Note", self.add_note_to_selected_order,
            color="#425B7A"
        ).pack(side="left", padx=(0, 8))

        self.make_button(
            actions, "View Order Details", self.view_selected_order_details,
            color="#687386"
        ).pack(side="left")

    def get_selected_mechanic_order(self):
        selected = self.mechanic_order_tree.selection()
        if not selected:
            messagebox.showwarning("Select Order", "Select an order first.")
            return None

        return next(
            (order for order in self.data.orders if str(id(order)) == selected[0]),
            None
        )

    def update_selected_order_status(self):
        order = self.get_selected_mechanic_order()
        if order is None:
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Update Order Status")
        dialog.geometry("350x210")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(
            dialog, text=f"Current Status: {order.status}",
            bg="white", font=("Arial", 11, "bold")
        ).pack(pady=(25, 12))

        transitions = {
            "Pending": ["In Progress", "Cancelled"],
            "In Progress": ["Completed", "Cancelled"],
            "Completed": [],
            "Cancelled": []
        }
        choices = transitions.get(order.status, [])

        if not choices:
            tk.Label(
                dialog, text="This order is already closed.",
                bg="white", fg="#B94A48"
            ).pack(pady=8)
            self.make_button(dialog, "CLOSE", dialog.destroy, color="#687386").pack(pady=12)
            return

        status_box = ttk.Combobox(
            dialog, values=choices, state="readonly", width=25
        )
        status_box.pack(pady=5)
        status_box.current(0)

        def update():
            try:
                self.current_user.update_status(order, status_box.get())
                dialog.destroy()
                self.show_mechanic_orders()
                messagebox.showinfo("Success", "Order status updated.")
            except ValueError as error:
                messagebox.showerror("Error", str(error), parent=dialog)

        self.make_button(dialog, "UPDATE STATUS", update).pack(pady=15)

    def add_note_to_selected_order(self):
        order = self.get_selected_mechanic_order()
        if order is None:
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Add Repair Note")
        dialog.geometry("420x260")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(
            dialog, text="Write repair note",
            bg="white", font=("Arial", 11, "bold")
        ).pack(pady=(20, 8))

        note_text = tk.Text(dialog, height=5, width=42, font=("Arial", 10))
        note_text.pack(padx=15, pady=5)

        def save_note():
            try:
                self.current_user.add_repair_notes(
                    order, note_text.get("1.0", "end").strip()
                )
                dialog.destroy()
                messagebox.showinfo("Success", "Repair note added.")
            except ValueError as error:
                messagebox.showerror("Error", str(error), parent=dialog)

        self.make_button(dialog, "SAVE NOTE", save_note).pack(pady=12)

    def view_selected_order_details(self):
        order = self.get_selected_mechanic_order()
        if order is None:
            return

        details = order.display_order()
        notes = "\n".join(order.repair_notes) if order.repair_notes else "No notes yet."
        services = "\n".join(
            f"- {service.service_name}: {price:.2f} EGP"
            for service, price in order.services
        ) or "No services added."

        messagebox.showinfo(
            "Order Details",
            f"{details}\n\nServices:\n{services}\n\nRepair Notes:\n{notes}"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = SmartCarServiceApp(root)
    root.mainloop()
