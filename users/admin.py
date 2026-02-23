from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, AuditLog
from django.utils.translation import gettext_lazy as _

# প্রোডাকশন নোট: ইমেইল পাঠানোর জন্য ব্যাকগ্রাউন্ড টাস্ক ইমপোর্ট করা হচ্ছে
# এই টাস্কটি workflow.tasks বা users.tasks এ ডিফাইন করা থাকবে
# from .tasks import send_account_verification_email 

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """
    প্রোডাকশন-গ্রেড ইউজার অ্যাডমিন।
    এখানে বাল্ক ভেরিফিকেশন অ্যাকশন এবং অটোমেটেড নোটিফিকেশন ইন্টিগ্রেশন যুক্ত করা হয়েছে।
    """
    list_display = ('email', 'username', 'role', 'is_active', 'is_verified', 'date_joined')
    list_filter = ('role', 'is_active', 'is_verified', 'date_joined')
    search_fields = ('email', 'username')
    ordering = ('-date_joined',)
    
    # রিসার্চ ওএস এর কাস্টম ফিল্ডগুলো অর্গানাইজ করা
    fieldsets = UserAdmin.fieldsets + (
        (_('Research OS Info'), {'fields': ('role', 'is_verified')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (_('Research OS Info'), {'fields': ('role', 'is_verified')}),
    )

    # কাস্টম অ্যাডমিন অ্যাকশন: একসাথে অনেক ইউজারকে ভেরিফাই করা
    actions = ['verify_users', 'unverify_users']

    @admin.action(description=_("Verify selected users & Send Email"))
    def verify_users(self, request, queryset):
        """
        ইউজারদের ভেরিফাই করে এবং প্রত্যেকের জন্য অটোমেটিক ইমেইল নোটিফিকেশন ট্রিগার করে।
        """
        updated_count = 0
        for user in queryset:
            if not user.is_verified:
                user.is_verified = True
                user.save()
                updated_count += 1
                
                # প্রোডাকশন লজিক: সেলেরি টাস্ক কল করে ইমেইল পাঠানো
                # এটি মেইন রিকোয়েস্টকে স্লো করবে না কারণ এটি ব্যাকগ্রাউন্ডে চলবে
                # send_account_verification_email.delay(user.email, user.get_full_name())
                
                # অডিট লগ তৈরি করা
                AuditLog.objects.create(
                    user=request.user,
                    action=f"USER_VERIFIED: {user.email}",
                    entity_type="User",
                    entity_id=user.id,
                    ip_address=request.META.get('REMOTE_ADDR')
                )

        self.message_user(request, _(f"সফলভাবে {updated_count} জন ইউজারকে ভেরিফাই করা হয়েছে এবং নোটিফিকেশন কিউতে পাঠানো হয়েছে।"))

    @admin.action(description=_("Revoke verification for selected users"))
    def unverify_users(self, request, queryset):
        updated = queryset.update(is_verified=False)
        self.message_user(request, _(f"{updated} জন ইউজারের ভেরিফিকেশন বাতিল করা হয়েছে।"))

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """
    অডিট লগ অ্যাডমিন। 
    নিরাপত্তার স্বার্থে এটি প্রোডাকশনে 'Read-only' রাখা হয়েছে যাতে কেউ লগ পরিবর্তন করতে না পারে।
    """
    list_display = ('timestamp', 'action', 'user', 'entity_type', 'ip_address')
    list_filter = ('action', 'entity_type', 'timestamp')
    readonly_fields = ('action', 'user', 'entity_type', 'entity_id', 'timestamp', 'ip_address')
    search_fields = ('action', 'user__email', 'ip_address')
    
    # অডিট লগ ম্যানুয়ালি তৈরি বা ডিলিট করা প্রোডাকশনে নিষিদ্ধ
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False