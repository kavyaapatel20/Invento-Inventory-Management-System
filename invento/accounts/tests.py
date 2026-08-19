from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import CustomUser
from categories.models import Category
from suppliers.models import Supplier
from products.models import Product
from purchases.models import Purchase
from sales.models import Sale

class InventoTestCase(TestCase):
    def setUp(self):
        # Create test users
        self.admin_user = CustomUser.objects.create_user(
            username='admin', 
            password='adminpassword', 
            role='Admin'
        )
        self.staff_user = CustomUser.objects.create_user(
            username='staff', 
            password='staffpassword', 
            role='Staff'
        )
        
        # Create test category and supplier
        self.category = Category.objects.create(name='Electronics', description='Gadgets and devices')
        self.supplier = Supplier.objects.create(
            name='TechDistro', 
            contact_person='John Doe', 
            phone='1234567890', 
            email='john@tech.com', 
            address='123 Tech Lane'
        )
        
        # Create test product with initial stock 10
        self.product = Product.objects.create(
            name='Smartphone',
            category=self.category,
            supplier=self.supplier,
            quantity=10,
            purchase_price=200.00,
            selling_price=350.00,
            minimum_stock_level=5
        )

    def test_custom_user_roles(self):
        """Test CustomUser model fields and methods."""
        self.assertEqual(self.admin_user.role, 'Admin')
        self.assertTrue(self.admin_user.is_admin())
        self.assertFalse(self.admin_user.is_staff_user())
        
        self.assertEqual(self.staff_user.role, 'Staff')
        self.assertTrue(self.staff_user.is_staff_user())
        self.assertFalse(self.staff_user.is_admin())

    def test_admin_access(self):
        """Test Admin role access restrictions on products list."""
        client = Client()
        
        # Unauthorized client
        response = client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 302) # Redirect to login
        
        # Login as Staff
        client.login(username='staff', password='staffpassword')
        response = client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 302) # Redirect to dashboard due to Admin restriction
        client.logout()

        # Login as Admin
        client.login(username='admin', password='adminpassword')
        response = client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 200) # Access granted

    def test_staff_access(self):
        """Test Staff role access to purchases and inventory."""
        client = Client()
        client.login(username='staff', password='staffpassword')
        
        # Staff can view purchases history
        response = client.get(reverse('purchase_list'))
        self.assertEqual(response.status_code, 200)
        
        # Staff can view inventory status
        response = client.get(reverse('inventory_status'))
        self.assertEqual(response.status_code, 200)

    def test_purchase_stock_increment(self):
        """Test that recording a purchase increments stock quantity."""
        client = Client()
        client.login(username='admin', password='adminpassword')
        
        response = client.post(reverse('purchase_create'), {
            'product': self.product.id,
            'supplier': self.supplier.id,
            'quantity': 5,
            'price': 200.00
        })
        self.assertEqual(response.status_code, 302) # Redirects to history on success
        
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 15) # 10 + 5 = 15

    def test_sales_stock_decrement(self):
        """Test that recording a sale decrements stock quantity."""
        client = Client()
        client.login(username='admin', password='adminpassword')
        
        response = client.post(reverse('sale_create'), {
            'product': self.product.id,
            'quantity': 4,
            'price': 350.00
        })
        self.assertEqual(response.status_code, 302) # Redirects to history on success
        
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 6) # 10 - 4 = 6

    def test_sale_validation_insufficient_stock(self):
        """Test that recording a sale with insufficient stock is blocked and validation fails."""
        client = Client()
        client.login(username='admin', password='adminpassword')
        
        # Attempt to sell 15 Smartphone when only 10 available
        response = client.post(reverse('sale_create'), {
            'product': self.product.id,
            'quantity': 15,
            'price': 350.00
        })
        # Validation fails, stays on form page (status 200)
        self.assertEqual(response.status_code, 200)
        
        # Check that quantity is unchanged
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)
