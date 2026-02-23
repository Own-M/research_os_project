from django.db import models
from django.utils.translation import gettext_lazy as _
from academics.models import StudentProfile

# ==========================================
# BILLING & COMPLIANCE MODELS
# ==========================================

class PaymentStatus(models.TextChoices):
    PENDING = 'PENDING', _('Pending')
    PAID = 'PAID', _('Paid')
    FAILED = 'FAILED', _('Failed')

class Payment(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    # এরর ফিক্স: অ্যাডমিন 'currency' খুঁজছিল, তাই এটি যোগ করা হলো (অপশনাল হলে ডিফল্ট দিন)
    currency = models.CharField(max_length=10, default='BDT')
    status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    # এরর ফিক্স: অ্যাডমিন 'payment_method' ফিল্টার খুঁজছিল
    payment_method = models.CharField(max_length=50, default='BKASH')
    trx_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.user.email} - {self.amount}"

class Scholarship(models.Model):
    """স্টুডেন্টের জন্য স্কলারশিপ ট্র্যাকিং"""
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    # এরর ফিক্স: অ্যাডমিন 'discount_percentage' খুঁজছিল
    discount_percentage = models.IntegerField(default=0)
    # এরর ফিক্স: অ্যাডমিন 'granted_by' খুঁজছিল
    granted_by = models.CharField(max_length=100, default='Admin')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.title}"

class ComplianceAgreement(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    document_type = models.CharField(max_length=100)
    content_snapshot = models.TextField(default='', help_text="Signed agreement text")
    # এরর ফিক্স: অ্যাডমিন 'version' খুঁজছিল
    version = models.CharField(max_length=10, default='1.0')
    signed_at = models.DateTimeField(auto_now_add=True)
    ip_signature = models.GenericIPAddressField()

    def __str__(self):
        return f"{self.student.user.email} - {self.document_type}"

class Invoice(models.Model):
    payment = models.OneToOneField(Payment, on_delete=models.CASCADE)
    invoice_number = models.CharField(max_length=50, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.invoice_number

class TransactionHistory(models.Model):
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE)
    # এরর ফিক্স: অ্যাডমিন 'status_code' এবং 'raw_log' খুঁজছিল
    status_code = models.CharField(max_length=10, blank=True)
    raw_log = models.TextField(blank=True)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)