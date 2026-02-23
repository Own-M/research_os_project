from django.contrib import admin
from .models import Payment, Scholarship, ComplianceAgreement, Invoice, TransactionHistory

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    # 'currency' এখন মডেল এ আছে
    list_display = ('student', 'amount', 'currency', 'status', 'trx_id', 'created_at')
    # 'payment_method' এখন মডেল এ আছে
    list_filter = ('status', 'payment_method')
    search_fields = ('trx_id', 'student__user__email')

@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    # 'discount_percentage' এবং 'granted_by' এখন মডেল এ আছে
    list_display = ('student', 'title', 'discount_percentage', 'granted_by', 'is_active')

@admin.register(ComplianceAgreement)
class ComplianceAgreementAdmin(admin.ModelAdmin):
    # 'version' এখন মডেল এ আছে
    list_display = ('student', 'document_type', 'version', 'signed_at', 'ip_signature')

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'payment', 'issued_at')

@admin.register(TransactionHistory)
class TransactionHistoryAdmin(admin.ModelAdmin):
    # 'status_code' এবং 'created_at' মডেল অনুযায়ী ফিক্সড
    list_display = ('payment', 'status_code', 'created_at')
    readonly_fields = ('raw_log', 'created_at')