"""
ACCOUNTS MODELS (accounts/models.py)

WHAT THIS FILE DOES:
  Defines the User (Account) and Profile (UserProfile) stored in the database.
  Django uses these to know what columns the "users" table has.

CONCEPTS:
  - Model: A Python class that maps to a database table. Each attribute (e.g. email,
    first_name) is a column. We use Account.objects.create_user(...) instead of raw SQL.
  - return in a method: Sends a value back to the caller. e.g. full_name() returns
    a string so templates can show "John Doe". __str__() returns what to show when
    the object is printed or shown in admin.
  - AbstractBaseUser: Django base that provides password hashing, last_login, etc.;
    we add our own fields (email, role, etc.).
"""
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager


class MyAccountManager(BaseUserManager):
    def create_user(self, first_name, last_name, username, email, password=None):
        """Create a normal (non-admin) user. Used by registration and by create_superuser."""
        if not email:
            raise ValueError('User must have an email address')
        if not username:
            raise ValueError('User must have an username')
        user = self.model(
            email=self.normalize_email(email),
            username=username,
            first_name=first_name,
            last_name=last_name,
        )
        user.set_password(password)  # Hashes the password; we never store plain text
        user.save(using=self._db)
        return user  # Return the created user so the caller can use it

    def create_superuser(self, first_name, last_name, email, username, password):
        user = self.create_user(
            email=self.normalize_email(email),
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
        user.is_admin = True
        user.is_active = True
        user.is_staff = True
        user.is_superadmin = True
        user.role = Account.Role.ADMIN  # Set role to ADMIN for superusers
        user.save(using=self._db)
        return user


class Account(AbstractBaseUser):
    class Role(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        SELLER = "seller", "Seller"
        WAREHOUSE = "warehouse", "Warehouse Staff"
        ADMIN = "admin", "Admin"

    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(max_length=100, unique=True)
    phone_number = models.CharField(max_length=50)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER, db_index=True)

    # required
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now_add=True)
    is_admin = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    is_superadmin = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    objects = MyAccountManager()

    def full_name(self):
        """Return display name for templates and emails. e.g. 'John Doe'."""
        return f'{self.first_name} {self.last_name}'

    def __str__(self):
        """Return what to show when this object is printed or listed (e.g. in admin)."""
        return self.email

    def has_perm(self, perm, obj=None):
        return self.is_admin

    def has_module_perms(self, add_label):
        return True

    @property
    def is_customer(self) -> bool:
        return self.role == self.Role.CUSTOMER

    @property
    def is_seller(self) -> bool:
        return self.role == self.Role.SELLER

    @property
    def is_dashboard_admin(self) -> bool:
        # User is dashboard admin if they have ADMIN role OR are superadmin
        return self.role == self.Role.ADMIN or self.is_superadmin or self.is_admin

    @property
    def is_warehouse_staff(self) -> bool:
        return self.role == self.Role.WAREHOUSE


class UserProfile(models.Model):
    user = models.OneToOneField(Account, on_delete=models.CASCADE)
    address_line_1 = models.CharField(blank=True, max_length=100)
    address_line_2 = models.CharField(blank=True, max_length=100)
    profile_picture = models.ImageField(blank=True, upload_to='userprofile')
    city = models.CharField(blank=True, max_length=20)
    state = models.CharField(blank=True, max_length=20)
    country = models.CharField(blank=True, max_length=20)

    def __str__(self):
        return self.user.first_name

    def full_address(self):
        return f'{self.address_line_1} {self.address_line_2}'