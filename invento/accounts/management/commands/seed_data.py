import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import CustomUser
from categories.models import Category
from suppliers.models import Supplier
from products.models import Product
from purchases.models import Purchase
from sales.models import Sale

class Command(BaseCommand):
    help = 'Seeds mock data for categories, suppliers, products, purchases, sales, and accounts'

    def handle(self, *args, **options):
        self.stdout.write("Deleting existing data...")
        Sale.objects.all().delete()
        Purchase.objects.all().delete()
        Product.objects.all().delete()
        Supplier.objects.all().delete()
        Category.objects.all().delete()
        CustomUser.objects.all().delete()

        self.stdout.write("Creating users...")
        # Create Admin
        admin = CustomUser.objects.create_superuser(
            username='admin',
            email='admin@invento.com',
            password='adminpassword123',
            role='Admin'
        )
        # Create Manager
        manager = CustomUser.objects.create_user(
            username='manager',
            email='manager@invento.com',
            password='managerpassword123',
            role='Manager'
        )
        # Create Staff
        staff = CustomUser.objects.create_user(
            username='staff',
            email='staff@invento.com',
            password='staffpassword123',
            role='Staff'
        )
        self.stdout.write(self.style.SUCCESS("Users created! \nAdmin: admin / adminpassword123 \nManager: manager / managerpassword123 \nStaff: staff / staffpassword123"))

        self.stdout.write("Creating categories...")
        cat_electronics = Category.objects.create(name="Electronics", description="Smartphones, Laptops, Accessories")
        cat_office = Category.objects.create(name="Office Supplies", description="Furniture, Paper, Desk Organizers")
        cat_network = Category.objects.create(name="Networking", description="Routers, Switches, LAN cables")

        self.stdout.write("Creating suppliers...")
        sup_apex = Supplier.objects.create(name="Apex Tech Distro", contact_person="Sarah Connor", phone="555-0199", email="sarah@apex.com", address="Los Angeles, CA")
        sup_corp = Supplier.objects.create(name="Corporate Outfitters", contact_person="Michael Scott", phone="555-0242", email="michael@co.com", address="Scranton, PA")
        sup_link = Supplier.objects.create(name="LinkNet Solutions", contact_person="Bruce Wayne", phone="555-0300", email="bruce@wayne.com", address="Gotham City")

        self.stdout.write("Creating products...")
        laptop = Product.objects.create(name="Pro Laptop 15\"", category=cat_electronics, supplier=sup_apex, quantity=24, purchase_price=800.00, selling_price=1200.00, minimum_stock_level=8)
        monitor = Product.objects.create(name="4K Monitor 27\"", category=cat_electronics, supplier=sup_apex, quantity=4, purchase_price=250.00, selling_price=400.00, minimum_stock_level=6) # low stock
        chair = Product.objects.create(name="Ergonomic Desk Chair", category=cat_office, supplier=sup_corp, quantity=15, purchase_price=120.00, selling_price=220.00, minimum_stock_level=5)
        notebook = Product.objects.create(name="A5 Notebook Pack of 5", category=cat_office, supplier=sup_corp, quantity=50, purchase_price=5.00, selling_price=12.00, minimum_stock_level=10)
        router = Product.objects.create(name="Wi-Fi 6 Router", category=cat_network, supplier=sup_link, quantity=18, purchase_price=70.00, selling_price=130.00, minimum_stock_level=4)
        cables = Product.objects.create(name="Cat6 Ethernet Cable 10m", category=cat_network, supplier=sup_link, quantity=0, purchase_price=3.00, selling_price=8.00, minimum_stock_level=10) # out of stock

        # Seed historical transactions (Purchases & Sales over past 6 months)
        self.stdout.write("Seeding transactional history...")
        now = timezone.now()
        
        products = [laptop, monitor, chair, notebook, router]
        suppliers = [sup_apex, sup_corp, sup_link]

        # Generate mock purchases and sales for the past 6 months
        for month_offset in range(5, -1, -1):
            # Month target date
            target_date = now - timedelta(days=month_offset * 30)
            
            # Record 2-4 purchases per month
            for _ in range(random.randint(2, 4)):
                p = random.choice(products)
                s = p.supplier
                qty = random.randint(5, 15)
                # Randomize date within that month
                p_date = target_date - timedelta(days=random.randint(1, 25))
                Purchase.objects.create(
                    product=p,
                    supplier=s,
                    quantity=qty,
                    price=p.purchase_price,
                    date=p_date
                )
            
            # Record 3-6 sales per month
            for _ in range(random.randint(3, 6)):
                p = random.choice(products)
                qty = random.randint(1, 5)
                s_date = target_date - timedelta(days=random.randint(1, 25))
                Sale.objects.create(
                    product=p,
                    quantity=qty,
                    price=p.selling_price,
                    date=s_date
                )

        self.stdout.write(self.style.SUCCESS("Mock data seeded successfully!"))
